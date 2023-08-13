#!/usr/bin/python3

# Copyright (c) 2020-2021 Fpemud <fpemud@sina.com>
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in
# all copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
# THE SOFTWARE.


import os
import abc
import json
import pathlib
from .util import Util, MachineId
from .const import MachineType, OfflineReason
from .errors import ConfigError
from .handy import Handy, SysSnapshot, MachineInfo, SeatUdevRule


class Machine:

    @staticmethod
    def get():
        mObj = Machine(SysSnapshot())

        # get machine object
        machineInfoDict = MachineInfo.readFromMachineInfo()
        vendorPluginObj = None
        if True:
            # use vendor and model in /etc/machine-info (which is a part of systemd-hostnamed)
            vendor = machineInfoDict.get("HARDWARE_VENDOR", None)
            model = machineInfoDict.get("HARDWARE_MODEL", None)
            if vendor is not None:
                if model is not None:
                    mObj.set_manufacture_info(vendor, model, None, pre_ready_call=True)
                    vendorPluginObj = Handy.getVendorModule(vendor)
                else:
                    raise ConfigError("HARDWARE_VENDOR property is present but HARDWARE_MODEL property is missing in /etc/machine-info")
            else:
                if model is not None:
                    raise ConfigError("HARDWARE_MODEL property is present but HARDWARE_VENDOR property is missing in /etc/machine-info")
                else:
                    # use machine_detect() to get vendor and model
                    for vendorName in Handy.getVendorNames():
                        tVendorPluginObj = Handy.getVendorModule(vendorName)
                        ret = tVendorPluginObj.machine_detect()
                        if ret is not None:
                            mObj.set_manufacture_info(ret[0], ret[1], None, via_config_file=False, pre_ready_call=True)
                            mObj.set_serial(ret[2], pre_ready_call=True)
                            vendorPluginObj = tVendorPluginObj
                            break

            if vendorPluginObj is not None:
                vendorPluginObj.fill_machine(mObj, model, None)

        # supplement components and devices
        for vendorName in Handy.getVendorNames():
            vendorPluginObj = Handy.getVendorModule(vendorName)
            vendorPluginObj.supplement_components_and_devices(mObj)

        # supplement by component and device config file
        ComponentDeviceFile.supplement_components_and_devices(mObj)

        # supplement machine_type
        machineType = MachineInfo.getChassisTypeFromMachineInfoDict(machineInfoDict)
        if machineType is None:
            mObj.set_machine_type(machineType, pre_ready_call=True)

        # supplement name
        mObj.set_name(machineInfoDict.get("PRETTY_HOSTNAME", None), pre_ready_call=True)

        # finish initialization
        mObj.set_ready()
        return mObj

    def __init__(self, sysSnapshot):
        assert isinstance(sysSnapshot, SysSnapshot)

        # hardware snapshot
        self._sysSnapshot = sysSnapshot

        # read:  self.get_vendor(), self.get_model(), self.get_block()
        # write: self.set_manufacture_info()
        self._vendorObj = None
        self._model = None
        self._block = None
        self._usingModifiedManufacureInfo = False

        # read:  self.get_machine_type()
        # write: self.set_machine_type()
        self._machineType = None
        self._usingModifiedMachineType = False

        # read:  self.get_id()
        # write: self.set_id(), self.generate_id()
        self._id = None

        # read:  self.get_serial()
        # write: self.set_serial()
        self._serial = None

        # read:  self.get_seats()
        # write: self.add_seat(), self.remove_seat()
        self._seats = []

        # read:  self.get_name()
        # write: self.set_name()
        self._name = None

        # read:  self.get_system_components(), self.get_system_devices(), self.get_connectors(), self.get_peripherals()
        # write: self.add_component(), self.remove_component(), self.add_device(), self.remove_device()
        self._components = []
        self._devices = []

        # this variable ensures that Machine object can only be created by Machine.get()
        self._ready = False

    def get_vendor(self):
        return self._vendorObj.get_id()

    def get_model(self):
        return self._model

    def get_block(self):
        # block are sub-model that are not known to ordinal customers, it's optional
        return self._block

    def get_machine_type(self):
        return self._machineType

    def get_id(self):
        return self._id

    def get_serial(self):
        return self._serial

    def get_name(self):
        return self._name

    def get_system_components(self, include_disabled=False):
        assert self._ready

        ret = []
        for c in self._components:
            assert not c.is_removed()
            if c.is_peripheral():
                continue
            if not include_disabled and c.is_disabled():
                continue
            ret.append(c)
        return ret

    def get_system_devices(self, include_disabled=False):
        assert self._ready

        ret = []
        for d in self._devices:
            if not include_disabled and d.is_disabled():
                continue
            ret.append(d)
        return ret

    def get_connectors(self, include_disabled=False):
        assert self._ready

        # FIXME: should be only peripheral connectors
        ret = []
        for c in self._components:
            assert not c.is_removed()
            if not include_disabled and c.is_disabled():
                continue
            for d in c._getDevices():
                if not d.device_type.is_connector():
                    continue
                ret.append(d)
        for d in self._devices:
            if not include_disabled and c.is_disabled():
                continue
            if not d.device_type.is_connector():
                continue
            ret.append(d)
        return ret

    def get_peripherals(self, include_disabled=False, include_removed=False):
        assert self._ready

        ret = []
        for c in self._components:
            if not c.is_peripheral():
                continue
            if not include_disabled and c.is_disabled():
                continue
            if not include_removed and c.is_removed():
                continue
            ret.append(c)
        return ret

    def set_ready(self):
        assert not self._ready

        if self._usingModifiedManufacureInfo:
            MachineInfo.saveToMachineInfo({
                "HARDWARE_VENDOR": self._vendor,
                "HARDWARE_MODEL": self._model,
            })

        if self._usingModifiedMachineType:
            MachineInfo.saveChassisTypeToConfig(self._machineType)

        MachineId.saveMachineId(self._id)

        if self._name is not None:
            MachineInfo.saveToMachineInfo({
                "PRETTY_HOSTNAME", self._name
            })

        self._ready = True

    def set_manufacture_info(self, vendor, model, block, via_config_file=True, pre_ready_call=False):
        assert self.__readyCheck(pre_ready_call)
        if not via_config_file:
            assert pre_ready_call

        # pre-set check
        assert vendor is not None and model is not None
        if self._usingModifiedManufacureInfo:               # we only support self._usingModifiedManufacureInfo False -> True
            assert via_config_file

        # do set
        if not via_config_file:
            if vendor == self._vendor and model == self._model and block == self._block:
                return
        self._vendor = vendor
        self._model = model
        self._block = block
        self._usingModifiedManufacureInfo = via_config_file

        # post-set check
        if self._vendor is not None:
            assert self._vendor in Handy.getVendorNames()
            assert self._model is not None
        else:
            assert self._model is None
            assert self._block is None

        # write config file
        if via_config_file and not pre_ready_call:
            MachineInfo.saveToMachineInfo({
                "HARDWARE_VENDOR": self._vendor,
                "HARDWARE_MODEL": self._model,
            })

    def set_machine_type(self, machine_type, via_config_file=True, pre_ready_call=False):
        assert self.__readyCheck(pre_ready_call)
        if not via_config_file:
            assert pre_ready_call

        # pre-set check
        assert isinstance(machine_type, MachineType)
        if self._usingModifiedMachineType:                  # we only support self._usingModifiedManufacureInfo False -> True
            assert via_config_file

        # do set
        if not via_config_file:
            if machine_type == self._machineType:
                return
        self._machineType = machine_type

        # write config file
        if via_config_file and not pre_ready_call:
            MachineInfo.saveChassisTypeToConfig(machine_type)

    def set_id(self, machine_id, pre_ready_call=False):
        assert self.__readyCheck(pre_ready_call)
        assert MachineId.checkMachineId(machine_id)

        if machine_id == self._id:
            return
        self._id = machine_id

        # write config file
        if not pre_ready_call:
            MachineId.saveMachineId(self._id)

    def generate_id(self, pre_ready_call=False):
        assert self.__readyCheck(pre_ready_call)

        for i in range(0, 3):
            machine_id = MachineId.generateMachineId()
            if machine_id != self._id:
                break
        assert machine_id != self._id
        self._id = machine_id

        # write config file
        if not pre_ready_call:
            MachineId.saveMachineId(self._id)

    def set_serial(self, serial, pre_ready_call=False):
        assert self.__readyCheck(pre_ready_call)

        # do set
        if serial == self._serial:
            return
        self._serial = serial

        if not pre_ready_call:
            # FIXME: record to file
            pass

    def set_name(self, name, pre_ready_call=False):
        assert self.__readyCheck(pre_ready_call)

        # pre-set check
        assert MachineInfo.checkMachineName(name)

        # do set
        if name == self._name:
            return
        self._name = name

        # post-set check
        assert not MachineUtil.hasDuplicateNames(self)

        # write config file
        if not pre_ready_call:
            MachineInfo.saveToMachineInfo({
                "PRETTY_HOSTNAME", name
            })

    def add_component(self, component, pre_ready_call=False):
        assert self.__readyCheck(pre_ready_call)

        # pre-add check
        assert isinstance(component, Component)
        assert component._parent is None
        # assert component.get_seat() is None or component.get_seat() in self._seats

        # do add
        self._components.append(component)
        component._parent = self
        component._callEvaluate()
        for d in component._getDevices():
            d._callEvaluate()

        # post-add check
        assert component.is_dumb() or not component.is_online()                         # components that are not dumb nor offline should be auto detected, not added
        assert not MachineUtil.hasDuplicateIds(self)
        assert not MachineUtil.hasDuplicateNames(self)

        # write config file
        if not pre_ready_call:
            ComponentDeviceFile.write(self)

    def add_components(self, components, pre_ready_call=False):
        assert self.__readyCheck(pre_ready_call)
        assert len(components) > 0

        # pre-add check
        for component in components:
            assert isinstance(component, Component)
            assert component._parent is None
            # assert component.get_seat() is None or component.get_seat() in self._seats

        # do add
        for component in components:
            self._components.append(component)
            component._parent = self
            component._callEvaluate()
            for d in component._getDevices():
                d._callEvaluate()

        # post-add check
        for component in components:
            assert component.is_dumb() or not component.is_online()                         # components that are not dumb nor offline should be auto detected, not added
        assert not MachineUtil.hasDuplicateIds(self)
        assert not MachineUtil.hasDuplicateNames(self)

        # write config file
        if not pre_ready_call:
            ComponentDeviceFile.write(self._components, self._devices)

    def remove_component(self, component, pre_ready_call=False):
        assert self.__readyCheck(pre_ready_call)

        # pre-remove check
        assert component.is_dumb() or not component.is_online()               # only dumb or offline component can be removed

        # do remove
        component._parent = None
        self._components.remove(component)

        # FIXME: how to identify which file should be write
        if not pre_ready_call:
            ComponentDeviceFile.write(self._components, self._devices)

    def add_device(self, device, pre_ready_call=False):
        assert self.__readyCheck(pre_ready_call)

        # pre-add check
        assert isinstance(device, Device)
        assert device._parent is None

        # do add
        self._device.append(device)
        device._parent = self
        device._callEvaluate()

        # post-add check
        assert device.is_dumb() or not device.is_online()                     # devices that are not dumb nor offline should be auto detected, not added
        assert not MachineUtil.hasDuplicateIds(self)
        assert not MachineUtil.hasDuplicateNames(self)

        # write config file
        if not pre_ready_call:
            ComponentDeviceFile.write(self._components, self._devices)

    def add_devices(self, devices, pre_ready_call=False):
        assert self.__readyCheck(pre_ready_call)
        assert len(devices) > 0

        # pre-add check
        for device in devices:
            assert isinstance(device, Device)
            assert device._parent is None

        # do add
        for device in devices:
            self._device.append(device)
            device._parent = self
            device._callEvaluate()

        # post-add check
        for device in devices:
            assert device.is_dumb() or not device.is_online()                     # devices that are not dumb nor offline should be auto detected, not added
        assert not MachineUtil.hasDuplicateIds(self)
        assert not MachineUtil.hasDuplicateNames(self)

        # write config file
        if not pre_ready_call:
            ComponentDeviceFile.write(self._components, self._devices)

    def remove_device(self, device, pre_ready_call=False):
        assert self.__readyCheck(pre_ready_call)

        # pre-remove check
        assert device.is_dumb() or not device.is_online()                     # only dumb or offline device can be removed

        # do remove
        device._parent = None
        self._devices.remove(device)

        # FIXME: how to identify which file should be write
        if not pre_ready_call:
            ComponentDeviceFile.write(self._components, self._devices)

    def check(self, auto_fix=False, error_callback=None):
        assert self._ready

        errCb = error_callback if error_callback is not None else Util.doNothing

        if self._id is None:
            if auto_fix:
                self.generate_id()
            else:
                errCb("No machine id configured.")

        if self._name is None:
            errCb("No machine name configured.")

        machineInfoDict = MachineInfo.readFromMachineInfo()
        if "HARDWARE_VENDOR" in machineInfoDict:
            if self._vendorObj is None or self._vendorObj.get_id() != machineInfoDict["HARDWARE_VENDOR"]:
                errCb("invalid HARDWARE_VENDOR property in /etc/machine-info.")
        if "HARDWARE_MODEL" in machineInfoDict:
            if self._model != machineInfoDict["HARDWARE_MODEL"]:
                errCb("invalid HARDWARE_MODEL property in /etc/machine-info.")

        if self._machineType is None:
            errCb("No CHASSIS_TYPE property configured in /etc/machine-info.")

        # FIXME
        # fpemud-os: kill CONFIG_VT, use seat-main instead of seat0
        # should be removed after logind can use seat0
        if True:
            fullfn, buf = SeatUdevRule.generate()
            if not os.path.exists(fullfn) or pathlib.Path(fullfn).read_text() != buf:
                if auto_fix:
                    with open(fullfn, "w") as f:
                        f.write(buf)
                else:
                    errCb("Invalid content for %s." % (fullfn))

    def __readyCheck(self, pre_ready_call):
        return bool(pre_ready_call) == self._ready


class Component(abc.ABC):

    def __init__(self, vendorPluginObj, model, block, componentType):
        # parent machine
        self._parent = None

        # read:  self.get_vendor(), self.get_model(), self.get_block()
        # write: No way to change "manufacture of this component"
        self._vendorObj = vendorPluginObj
        self._model = model
        self._block = block
        if self._vendorObj is not None:
            assert self._model is not None
        else:
            assert self._model is None
            assert self._block is None

        # read:  self.get_component_type()
        # write: No way to change "type of this component"
        self._componentType = componentType
        assert self._componentType is not None

        # read:  self.has_set_id(), self.has_set_dumb(), self.get_default_offline_reason()
        # write: self.set_id(), self.set_dumb(), self.set_default_offline_reason()
        #        Can do the above operation only when this component is NOT attached to machine
        self._id = None
        self._bDumb = False
        self._defaultOfflineReason = OfflineReason.REMOVED

        # read:  self.get_serial()
        # write: self.set_serial()
        self._serial = None

        # read:  self.get_seat()
        # write: self.set_seat()
        self._seat = None

        # read:  get_key_fields()
        # write: set_key_fields()
        self._keyFields = []

        # read:  self.get_name()
        # write: self.set_name()
        self._name = None

        # read:  self.is_peripheral()
        # write: self.set_peripheral()
        self._bPeripheral = False

        # read:  self.is_dumb(), self.get_devices(), self.get_id(), self.is_online(), self.is_disabled(), self.is_removed(), self.get_offline_reason()
        #        Can do the above operation only when this component is attached to machine
        # write: self._realDumb, self._realDevices, self._realId, self._realOfflineReason are set by self._evaluate() when attached to machine
        self._realDumb = None
        self._realDevices = None
        self._realId = None
        self._realOfflineReason = None

    @property
    def parent(self):
        assert self._parent is not None
        return self._parent

    def get_vendor(self):
        return self._vendorObj.get_id()

    def get_model(self):
        return self._model

    def get_block(self):
        # block are sub-model that are not known to ordinal customers, it's optional
        return self._block

    def get_component_type(self):
        return self._componentType

    def has_set_id(self):
        return self._id is not None

    def has_set_dumb(self):
        return self._bDumb

    def get_default_offline_reason(self):
        return self._defaultOfflineReason

    def get_serial(self):
        return self._serial

    def get_key_fields(self):
        return self._keyFields

    def get_name(self):
        return self._name

    def is_peripheral(self):
        return self._bPeripheral

    def is_dumb(self):
        assert self._getMachine() is not None

        return self._realDumb

    def get_devices(self, include_disabled=False):
        assert self._getMachine() is not None

        return [d for d in self._getDevices() if include_disabled or not d.is_disabled()]

    def get_id(self):
        assert self._getMachine() is not None

        if self._realDumb:
            return None
        else:
            return self._realId

    def is_online(self):
        assert self._getMachine() is not None

        if self._realDumb:
            return True
        else:
            return (self._realOfflineReason is None)

    def is_disabled(self):
        assert self._getMachine() is not None

        if self._realDumb:
            return False
        else:
            if self._realOfflineReason is None:
                return False
            else:
                return self._realOfflineReason in [
                    OfflineReason.DISABLED_BY_HARDWARE,
                    OfflineReason.DISABLED_BY_BIOS,
                    OfflineReason.DISABLED_BY_KERNEL_CONFIG,
                    OfflineReason.DISABLED_BY_KERNEL_CMDLINE_PARAMETER,
                    OfflineReason.DISABLED_BY_USERSPACE_CONFIG
                ]

    def is_removed(self):
        assert self._getMachine() is not None

        if self._realDumb:
            return False
        else:
            if self._realOfflineReason is None:
                return False
            else:
                return self._realOfflineReason == OfflineReason.REMOVED

    def get_offline_reason(self):
        assert self._getMachine() is not None

        if self._realDumb:
            assert False
        else:
            if self._realOfflineReason is None:
                assert False
            else:
                return self._realOfflineReason

    def set_id(self, component_id, pre_ready_call=False):
        assert pre_ready_call
        assert self._getMachine() is None

        # do set
        assert self._id is None
        self._id = component_id

    def set_dumb(self, pre_ready_call=False):
        assert pre_ready_call
        assert self._getMachine() is None

        # do set
        assert not self._bDumb
        self._bDumb = True

    def set_default_offline_reason(self, offline_reason, pre_ready_call=False):
        assert pre_ready_call
        assert self._getMachine() is None

        # do set
        assert isinstance(offline_reason, OfflineReason)
        self._defaultOfflineReason = offline_reason

    def set_serial(self, serial, pre_ready_call=False):
        assert self._readyCheck(pre_ready_call)
        assert self._vendorObj is not None

        # do set
        if serial == self._serial:
            return
        self._serial = serial

        if not pre_ready_call:
            # FIXME: record to file
            pass

    def set_key_fields(self, key_fields, pre_ready_call=False):
        assert self._readyCheck(pre_ready_call)

        # pre-set check
        assert Util.isSublistWithOrder(key_fields, ["vendor", "model", "block", "comonent_type", "id", "serial", "seat"])

        # do set
        if key_fields == self._keyFields:
            return
        self._keyFields = key_fields

        # post-set check
        if self._vendorObj is not None:
            if "vendor" in self._keyFields:
                assert "model" in self._keyFields
                assert "component_type" not in self._keyFields
            else:
                assert "model" not in self._keyFields
                assert "block" not in self._keyFields
                assert "serial" not in self._keyFields
                assert "component_type" in self._keyFields
        else:
            assert "vendor" not in self._keyFields
            assert "model" not in self._keyFields
            assert "block" not in self._keyFields
            assert "serial" not in self._keyFields
            assert "component_type" in self._keyFields
        if self._id is None:
            assert "id" not in self._keyFields
        if self._serial is None:
            assert "serial" not in self._keyFields
        if self._seat is None:
            assert "seat" not in self._keyFields             # FIXME: maybe seat is None can be a match
        # FIXME: how about connectors?

        if not pre_ready_call:
            # FIXME: record to file
            pass

    def set_name(self, name, pre_ready_call=False):
        assert self._readyCheck(pre_ready_call)

        # do set
        if name == self._name:
            return
        self._name = name

        # post-set check
        assert not MachineUtil.hasDuplicateNames(self)

        if not pre_ready_call:
            # FIXME: record to file
            pass

    def set_peripheral(self, value, pre_ready_call=False):
        assert self._readyCheck(pre_ready_call)

        # do set
        if value == self._bPeripheral:
            return
        self._bPeripheral = value

        if not pre_ready_call:
            # FIXME: record to file
            pass

    @abc.abstractmethod
    def _evaluate(self, componentId, defaultOfflineReason):
        pass

    def _callEvaluate(self):
        assert self._getMachine() is not None

        self._readId = self._id

        if self._bDumb:
            self._realDumb = True
            self._realDevices = None
            self._realOfflineReason = None
        else:
            realId, self._realDumb, self._realDevices, self._realOfflineReason = self._evaluate(self._id, self._defaultOfflineReason)
            if self._readId is not None:
                assert realId == self._readId
            else:
                self._realId = realId
            if self._realDumb:
                assert self._realDevices is None
                assert self._realOfflineReason is None
            else:
                for d in self._realDevices:
                    assert d._parent is None
                    d._parent = self
                assert isinstance(self._realOfflineReason, OfflineReason)

    def _getMachine(self):
        if self._parent is None:
            return None
        elif isinstance(self._parent, Machine):
            return self._parent
        else:
            assert False

    def _getDevices(self):
        if self._realDumb:
            return []
        else:
            return self._realDevices

    def _readyCheck(self, pre_ready_call):
        m = self._getMachine()
        return bool(pre_ready_call) == (m is not None and m._ready)


class Device(abc.ABC):

    def __init__(self, vendorPluginObj, model, block, deviceType):
        # parent machine or parent component
        self._parent = None

        # read:  self.get_vendor(), self.get_model(), self.get_block()
        # write: No way to change "manufacture of this device"
        self._vendorObj = vendorPluginObj
        self._model = model
        self._block = block
        if self._vendorObj is not None:
            assert self._model is not None
        else:
            assert self._model is None
            assert self._block is None

        # read:  self.get_device_type()
        # write: No way to change "type of this device"
        self._deviceType = deviceType
        assert self._deviceType is not None

        # read:  self.has_set_id(), self.has_set_dumb(), self.get_default_offline_reason()
        # write: self.set_id(), self.set_dumb(), self.set_default_offline_reason()
        #        Can do the above operation only when this device is NOT attached to machine
        self._id = None
        self._bDumb = False
        self._defaultOfflineReason = OfflineReason.UNKNOWN

        # read:  get_key_fields()
        # write: set_key_fields()
        self._keyFields = []

        # read:  self.get_name()
        # write: self.set_name()
        self._name = None

        # read:  self.is_dumb(), self.is_online(), self.is_disabled(), self.get_offline_reason()
        #        Can do the above operation only when this device is attached to machine
        # write: self._realDumb, self._realId, self._realOfflineReason are set by self._evaluate() when attached to machine
        self._realDumb = None
        self._realId = None
        self._realOfflineReason = None

    @property
    def parent(self):
        assert self._parent is not None
        return self._parent

    def get_vendor(self):
        return self._vendorObj.get_id()

    def get_model(self):
        return self._model

    def get_block(self):
        # block are sub-model that are not known to ordinal customers, it's optional
        return self._block

    def get_device_type(self):
        return self._deviceType

    def has_set_id(self):
        return self._id is not None

    def has_set_dumb(self):
        return self._bDumb

    def get_default_offline_reason(self):
        return self._defaultOfflineReason

    def get_key_fields(self):
        return self._keyFields

    def get_name(self):
        return self._name

    def is_dumb(self):
        assert self._getMachine() is not None

        return self._realDumb

    def get_id(self):
        assert self._getMachine() is not None

        if self._realDumb:
            return None
        else:
            return self._realId

    def is_online(self):
        assert self._getMachine() is not None
        if isinstance(self._parent, Component):
            assert self._parent.is_online()

        if self._realDumb:
            return True
        else:
            return (self._realOfflineReason is None)

    def is_disabled(self):
        assert self._getMachine() is not None
        if isinstance(self._parent, Component):
            assert self._parent.is_online()

        if self._realDumb:
            return False
        else:
            if self._realOfflineReason is None:
                return False
            else:
                return self._realOfflineReason in [
                    OfflineReason.DISABLED_BY_HARDWARE,
                    OfflineReason.DISABLED_BY_BIOS,
                    OfflineReason.DISABLED_BY_KERNEL_CONFIG,
                    OfflineReason.DISABLED_BY_KERNEL_CMDLINE_PARAMETER,
                    OfflineReason.DISABLED_BY_USERSPACE_CONFIG
                ]

    def get_offline_reason(self):
        assert self._getMachine() is not None
        if isinstance(self._parent, Component):
            assert self._parent.is_online()

        if self._realDumb:
            assert False
        else:
            if self._realOfflineReason is None:
                assert False
            else:
                return self._realOfflineReason

    def set_id(self, device_id, pre_ready_call=False):
        assert pre_ready_call
        assert self._getMachine() is None

        # do set
        assert self._id is None
        self._id = device_id

    def set_dumb(self, pre_ready_call=False):
        assert pre_ready_call
        assert self._getMachine() is None

        # do set
        assert not self._bDumb
        self._bDumb = True

    def set_default_offline_reason(self, offline_reason, pre_ready_call=False):
        assert pre_ready_call
        assert self._getMachine() is None

        # do set
        if offline_reason is not None:
            assert isinstance(offline_reason, OfflineReason) and offline_reason != OfflineReason.REMOVED
        self._defaultOfflineReason = offline_reason

    def set_key_fields(self, key_fields, pre_ready_call=False):
        assert self._readyCheck(pre_ready_call)

        # pre-set check
        assert Util.isSublistWithOrder(key_fields, ["vendor", "model", "block", "device_type", "id"])

        # do set
        if key_fields == self._keyFields:
            return
        self._keyFields = key_fields

        # post-set check
        if self._vendorObj is not None:
            if "vendor" in self._keyFields:
                assert "model" in self._keyFields
                assert "device_type" not in self._keyFields
            else:
                assert "model" not in self._keyFields
                assert "block" not in self._keyFields
                assert "device_type" in self._keyFields
        else:
            assert "vendor" not in self._keyFields
            assert "model" not in self._keyFields
            assert "block" not in self._keyFields
            assert "device_type" in self._keyFields
        if self._id is None:
            assert "id" not in self._keyFields
        # FIXME: how about connectors?

        if not pre_ready_call:
            # FIXME: record to file
            pass

    def set_name(self, name, pre_ready_call=False):
        assert self._readyCheck(pre_ready_call)

        # do set
        if name == self._name:
            return
        self._name = name

        # post set check
        assert not MachineUtil.hasDuplicateNames(self)

        if not pre_ready_call:
            # FIXME: record to file
            pass

    @abc.abstractmethod
    def _evaluate(self, deviceId, defaultOfflineReason):
        pass

    def _callEvaluate(self):
        assert self._getMachine() is not None

        self._readId = self._id

        if self._bDumb:
            self._realDumb = True
            self._realOfflineReason = None
        else:
            realId, self._realDumb, self._realOfflineReason = self._evaluate(self._id, self._defaultOfflineReason)
            if self._readId is not None:
                assert realId == self._readId
            else:
                self._realId = realId
            if self._realDumb:
                assert self._realOfflineReason is None
            else:
                assert isinstance(self._realOfflineReason, OfflineReason) and self._realOfflineReason not in [OfflineReason.REMOVED]

    def _getMachine(self):
        if self._parent is None:
            return None
        if isinstance(self._parent, Machine):
            return self._parent
        elif isinstance(self._parent, Component):
            if self._parent._parent is None:
                return None
            else:
                return self._parent._parent
        else:
            assert False

    def _readyCheck(self, pre_ready_call):
        m = self._getMachine()
        return bool(pre_ready_call) == (m is not None and m._ready)


class DumbComponent(Component):

    def _evaluate(self, component_id, default_offline_reason):
        return (
            None,   # realId
            True,   # realDumb
            None,   # realDevices
            None    # realOfflineReason
        )


class DumbDevice(Device):

    def _evaluate(self, device_id, default_offline_reason):
        return (
            None,   # realId
            True,   # realDumb
            None    # realOfflineReason
        )


class ParentManagedDevice(Device):

    def __init__(self, *kargs, real_device_id=None, real_offline_reason=OfflineReason.UNKNOWN):
        super().__init__(*kargs)
        self._idFromParent = real_device_id
        self._offlineReasonFromParent = real_offline_reason

    def set_real_id(self, device_id):
        self._idFromParent = device_id

    def set_real_offline_reason(self, offline_reason):
        self._offlineReasonFromParent = offline_reason

    def _evaluate(self, deviceId, defaultOfflineReason):
        assert deviceId is None
        assert defaultOfflineReason == OfflineReason.UNKNOWN
        if self._offlineReasonFromParent is not None:
            assert self._idFromParent is None
        return (self._idFromParent, False, self._offlineReasonFromParent)


class ComponentDeviceFile:

    """
    Example:
        [component]
        {
            "key_fields": ["vendor", "model"]
            "vendor": "xxx",
            "model": "yyy",
            "block": "zzz",
            "is_peripheral": true,
            "seat": "seat1",
            "name": "The big fan on desk",
            "is_dumb": true,
        }
        {
            "key_fields": ["component_type"]
            "component_type": "printer",
            "name": "Old printer",
        }

        [device]
        {
            "key_fields": ["device_type", "id"]
            "device_type": "pump",
            "id": "1",
            "name": "Main pump",
            "is_dumb": true,
        }
        {
            "key_fields": ["device_type", "id"]
            "device_type": "pump",
            "id": "2",
            "name": "Secondary pump",
            "is_dumb": true,
        }

        [component.device]
        vendor=="sony", model=="wh-1000xm3" : device_type="input" : is_dumb=true
        vendor=="amd", model=="radeon7" : device_type="male_connector_hdmi_1_4" : name="Main Display Port"

    """

    _FULLFN = "/etc/udev/component-device.json"

    @classmethod
    def supplement_components_and_devices(cls, machine):
        if not os.path.exists(cls._FULLFN):
            return

        components = []
        devices = []
        componentDeviceExprList = []

        lines = pathlib.Path(cls._FULLFN).read_text().split("\n")
        section = None
        objStr = None
        for i in range(0, len(lines)):
            line = lines[i]
            if line in ["[component]", "[device]", "[component.device]"]:
                section = line
                continue
            if line == "":
                section = None
                continue

            if section == "[component]":
                if line == "{":
                    if objStr is not None:
                        raise ConfigError("invalid line %d in file %s" % (i, cls._FULLFN))
                    objStr = line + "\n"
                    continue
                if line == "}":
                    if objStr is None:
                        raise ConfigError("invalid line %d in file %s" % (i, cls._FULLFN))
                    objStr += line + "\n"
                    ret = cls._processComponent(machine, json.loads(objStr))
                    if ret is not None:
                        components.append(ret)
                    continue
                if objStr is not None:
                    objStr += line + "\n"
                continue

            if section == "[device]":
                if line == "{":
                    if objStr is not None:
                        raise ConfigError("invalid line %d in file %s" % (i, cls._FULLFN))
                    objStr = line + "\n"
                    continue
                if line == "}":
                    if objStr is None:
                        raise ConfigError("invalid line %d in file %s" % (i, cls._FULLFN))
                    objStr += line + "\n"
                    ret = cls._processDevice(machine, json.loads(objStr))
                    if ret is not None:
                        devices.append(ret)
                    continue
                if objStr is not None:
                    objStr += line + "\n"
                continue

            if section == "[component.device]":
                componentDeviceExprList.append(line)
                continue

        machine.add_components(components)
        machine.add_devices(devices)

    @classmethod
    def _processComponent(cls, machine, item):
        c2 = None
        isNew = True
        if True:
            keyFields = item.pop("key_fields")
            for c in machine._components:
                if Handy.compareComponentOrDeviceByKeyFields(keyFields, c, item):
                    c2 = c
                    isNew = False
                    break
            if c2 is None:
                vendor = item.pop("vendor", None)
                model = item.pop("model", None)
                componentType = item.pop("component_type", None)
                if vendor is not None:
                    if model is not None:
                        if componentType is not None:
                            raise ConfigError("invalid component found in file %s" % (cls._FULLFN))
                        vendorPluginObj = Handy.getVendorModule(vendor)
                        c2 = vendorPluginObj.component_get(model, None)
                    else:
                        raise ConfigError("invalid component found in file %s" % (cls._FULLFN))
                else:
                    if model is not None:
                        raise ConfigError("invalid component found in file %s" % (cls._FULLFN))
                    else:
                        if componentType is None:
                            raise ConfigError("invalid component found in file %s" % (cls._FULLFN))
                        c2 = Component(None, None, None, componentType, None)

        if "serial" in item:
            c2.set_serial(item.pop("serial"))

        if "seat" in item:
            c2.set_seat(item.pop("seat"))

        if "is_peripheral" in item:
            c2.set_peripheral(item.pop("is_peripheral"))

        if "name" in item:
            c2.set_name(item.pop("name"))

        if "is_dumb" in item:
            c2.set_dumb(item.pop("is_dumb"))

        if "default_offline_reason" in item:
            c2.set_default_offline_reason(item.pop("default_offline_reason"))

        if isNew:
            return c2
        else:
            return None

    @classmethod
    def _processDevice(cls, machine, item):
        d2 = None
        isNew = True
        if True:
            keyFields = item.pop("key_fields")
            for d in machine._devices:
                if Handy.compareComponentOrDeviceByKeyFields(keyFields, d, item):
                    d2 = d
                    isNew = False
                    break
            if d2 is None:
                vendor = item.pop("vendor", None)
                model = item.pop("model", None)
                deviceType = item.pop("device_type", None)
                if vendor is not None:
                    if model is not None:
                        if deviceType is not None:
                            raise ConfigError("invalid device found in file %s" % (cls._FULLFN))
                        vendorPluginObj = Handy.getVendorModule(vendor)
                        d2 = vendorPluginObj.device_get(model, None)
                    else:
                        raise ConfigError("invalid device found in file %s" % (cls._FULLFN))
                else:
                    if model is not None:
                        raise ConfigError("invalid device found in file %s" % (cls._FULLFN))
                    else:
                        if deviceType is None:
                            raise ConfigError("invalid device found in file %s" % (cls._FULLFN))
                        d2 = Device(None, None, None, deviceType, None)

        if "name" in item:
            d2.set_name(item.pop("name"))

        if "has_set_dumb" in item:
            d2.set_dumb(item.pop("has_set_dumb"))

        if "default_offline_reason" in item:
            d2.set_default_offline_reason(item.pop("default_offline_reason"))

        if isNew:
            return d2
        else:
            return None

    @classmethod
    def generate(cls, machine):
        buf = ""

        buf += "[component]\n"
        for c in machine._components:
            item = dict()
            item["key_fields"] = c.get_key_fields()
            for kf in item["key_fields"]:
                item[kf] = eval("c.get_%s()" % (kf))
            if c.get_name() is not None:
                item["name"] = c._get_name()
            if c.is_peripheral():
                item["is_peripheral"] = True
            if c.has_set_dumb():
                item["is_dumb"] = True
            buf += json.dumps(item, indent=4)
            buf += "\n"

        buf += "\n"

        buf += "[device]\n"
        for c in machine._devices:
            item = dict()
            item["key_fields"] = c.get_key_fields()
            for kf in item["key_fields"]:
                item[kf] = eval("c.get_%s()" % (kf))
            if c.get_name() is not None:
                item["name"] = c._get_name()
            if c.has_set_dumb():
                item["is_dumb"] = True
            buf += json.dumps(item, indent=4)
            buf += "\n"

        buf += "\n"

        return (cls._FULLFN, buf)

    @classmethod
    def write(cls, machine):
        fullfn, buf = cls.generate(machine)
        os.makedirs(os.path.dirname(fullfn), exist_ok=True)
        with open(fullfn, "w") as f:
            f.write(buf)


class MachineUtil:

    @classmethod
    def hasDuplicateIds(cls, obj):
        return False
        # return cls._hasDuplicateX(obj,
        #                           lambda m: (None, None),
        #                           lambda c: (c.get_component_type(), c.get_id()),
        #                           lambda d: (d._parent, d.get_device_type(), d.get_id()),
        #                           lambda x: x[1] is not None)

    @classmethod
    def hasDuplicateNames(cls, obj):
        return False
        # return cls._hasDuplicateX(obj,
        #                           lambda m: m.get_name(),
        #                           lambda c: c.get_name(),
        #                           lambda d: d.get_name(),
        #                           lambda x: x is not None)

    @staticmethod
    def _hasDuplicateX(obj, machineFunc, componentFunc, deviceFunc, validTestFunc):

        def _getForMachine(obj):
            tlist = [machineFunc(obj)]
            for c in obj._components:
                tlist.append(componentFunc(c))
                for d in c._getDevices():
                    tlist.append(deviceFunc(d))
            for d in obj._devices:
                tlist.append(deviceFunc(d))
            return tlist

        def _getForComponent(obj):
            tlist = []
            tlist.append(componentFunc(obj))
            for d in obj._devices:
                tlist.append(deviceFunc(obj))
            return tlist

        if isinstance(obj, Machine):
            tlist = _getForMachine(obj)
        elif isinstance(obj, Component):
            if obj._parent is not None:
                tlist = _getForMachine(obj._parent)
            else:
                tlist = _getForComponent(obj)
        elif isinstance(obj, Device):
            if obj._parent is not None:
                if obj._parent._parent is not None:
                    tlist = _getForMachine(obj._parent._parent)
                else:
                    tlist = _getForComponent(obj._parent)
            else:
                return False
        else:
            assert False

        tlist = [x for x in tlist if validTestFunc(x)]
        return len(set(tlist)) == len(tlist)
