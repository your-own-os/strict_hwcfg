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
import pathlib
from .util import Util, MachineId
from .const import MachineType, OfflineReason
from .errors import ConfigError
from .handy import Handy, SysSnapshot, MachineInfo, SeatUdevRule, ComponentsFile, ComponentDeviceConnectorPropertiesFile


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
            vendorPluginObj.supplement_components(mObj)

        # supplement by component and device config file
        ComponentsFile.supplement_components(mObj)

        # supplement by properties file for components, devices and connectors
        ComponentDeviceConnectorPropertiesFile.add_properties_to_components_devices_connectors(mObj)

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

        # read:  self.get_all_devices(), self.get_devices(), self.get_all_connectors(), self.get_connectors()
        # write: self.set_devices_and_connectors()
        self._devices = []
        self._connectors = []

        # read:  self.get_serial()
        # write: self.set_serial()
        self._serial = None

        # read:  self.get_seats()
        # write: self.add_seat(), self.remove_seat()
        self._seats = []

        # read:  self.get_name()
        # write: self.set_name()
        self._name = None

        # read:  self.get_all_system_components(), self.get_system_components(), self.get_all_peripherals(), self.get_peripherals()
        # write: self.add_component(), self.remove_component()
        self._components = []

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

    def get_all_devices(self):
        assert self._ready

        return self._devices

    def get_devices(self):
        return [c for c in self.get_all_devices() if not c.is_disabled()]

    def get_all_connectors(self):
        assert self._ready

        ret = []
        for c in self._components:
            if c.is_peripheral():
                continue
            for x in c._getConnectors():
                if not x.is_peripheral_connector():
                    continue
                ret.append(x)
        for x in self._connectors:
            if not x.is_peripheral_connector():
                continue
            ret.append(x)
        return ret

    def get_connectors(self):
        return [x for x in self.get_all_connectors() if not x.is_disabled()]

    def get_serial(self):
        return self._serial

    def get_name(self):
        return self._name

    def get_all_system_components(self):
        assert self._ready

        ret = []
        for c in self._components:
            if c.is_peripheral():
                continue
            ret.append(c)
        return ret

    def get_system_components(self):
        return [c for c in self.get_all_system_components() if not c.is_disabled()]

    def get_all_peripherals(self):
        assert self._ready

        ret = []
        for c in self._components:
            if not c.is_peripheral():
                continue
            ret.append(c)
        return ret

    def get_peripherals(self):
        return [x for x in self.get_all_peripherals() if not x.is_disabled() and not c.is_removed()]

    def set_ready(self):
        assert not self._ready

        # pre check
        pass

        # do go ready
        if True:
            # calculate connectors
            pass

            # set flag
            self._ready = True

        # post check
        if True:
            for c in self._components:
                if not c.is_peripheral():
                    assert not c.is_removed()

        # save to file
        if True:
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

        # pre-set check
        if machine_id is not None:
            assert MachineId.checkMachineId(machine_id)

        # do set
        if machine_id == self._id:
            return
        self._id = machine_id

        # write config file
        if not pre_ready_call:
            MachineId.saveMachineId(self._id)

    def generate_id(self, pre_ready_call=False):
        assert self.__readyCheck(pre_ready_call)

        # do set
        for i in range(0, 3):
            machine_id = MachineId.generateMachineId()
            if machine_id != self._id:
                break
        assert machine_id != self._id
        self._id = machine_id

        # write config file
        if not pre_ready_call:
            MachineId.saveMachineId(self._id)

    # FIXME: we can't change it at any moment for machine
    def set_devices_and_connectors(self, devices, connectors, pre_ready_call=False):
        assert self.__readyCheck(pre_ready_call)

        # do set
        assert devices is not None and connectors is not None
        self._devices = devices
        self._connectors = connectors

        # FIXME: write config file
        if not pre_ready_call:
            pass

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
        if name is not None:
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

        # post-add check
        assert component.is_dumb() or not component.is_online()                         # components that are not dumb nor offline should be auto detected, not added
        assert not MachineUtil.hasDuplicateIds(self)
        assert not MachineUtil.hasDuplicateNames(self)

        # write config file
        if not pre_ready_call:
            ComponentsFile.write(self)

    def remove_component(self, component, pre_ready_call=False):
        assert self.__readyCheck(pre_ready_call)

        # pre-remove check
        assert component.is_dumb() or not component.is_online()               # only dumb or offline component can be removed

        # do remove
        component._parent = None
        self._components.remove(component)

        # FIXME: how to identify which file should be write
        if not pre_ready_call:
            ComponentsFile.write(self._components, self._devices)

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
        return (not pre_ready_call) == self._ready


class Component(abc.ABC):

    def __init__(self, vendorPluginObj, model, block, componentType, deivices, connectors):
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

        # read:  self.get_all_devices(), self.get_devices(), self.get_all_connectors(), self.get_connectors()
        # write: No way to change "devices and connectors of this component"
        self._devices = deivices
        self._connectors = connectors
        assert all([isinstance(x, Device) and x._parent is None for x in self._devices])
        assert all([isinstance(x, Connector) and x._parent is None for x in self._connectors])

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

        # read:  self.get_name()
        # write: self.set_name()
        self._name = None

        # read:  self.has_set_peripheral()
        # write: self.set_peripheral()
        self._bPeripheral = False

        # read:  self.get_id(), self.is_dumb(), self.is_online(), self.is_disabled(), self.is_removed(), self.get_offline_reason()
        #        Can do the above operation only when this component is attached to machine
        # write: self._real* are set by self._evaluate() when attached to machine
        self._realId = None
        self._realDumb = None
        self._realOfflineReason = None

        # read:  self.get_peer_machine_connector(), self.is_peripheral()
        #        Can do the above operation only when machine is ready
        # write: calculated when machine goes ready
        pass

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

    def get_all_devices(self):
        return self._devices

    def get_devices(self):
        return [d for d in self.get_all_devices() if not d.is_disabled()]

    def get_all_connectors(self):
        return self._connectors

    def get_connectors(self):
        return [x for x in self.get_all_connectors() if not x.is_disabled()]

    def has_set_id(self):
        return self._id is not None

    def has_set_dumb(self):
        return self._bDumb

    def get_default_offline_reason(self):
        return self._defaultOfflineReason

    def get_serial(self):
        return self._serial

    def get_name(self):
        return self._name

    def has_set_peripheral(self):
        return self._bPeripheral

    def get_id(self):
        assert self._getMachine() is not None

        return self._realId

    def is_dumb(self):
        assert self._getMachine() is not None

        return self._realDumb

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

    def get_peer_machine_connector(self):
        assert self._readyCheck(False)

        if self._realDumb:
            assert False
        else:
            if self._realOfflineReason is None:
                # FIXME
                return None
            else:
                assert False

    def is_peripheral(self):
        assert self._readyCheck(False)

        if self._bPeripheral:
            return True

        # FIXME
        if not self._realDumb and self._realOfflineReason is None:
            if self.get_peer_machine_connector() is not None:
                if self.get_peer_machine_connector().is_peripheral_connector():
                    return True

        return False

    def set_id(self, component_id, pre_ready_call=False):
        assert pre_ready_call
        assert self._getMachine() is None

        # do set
        assert self._id is None
        self._id = component_id

    def set_dumb(self, value, pre_ready_call=False):
        assert pre_ready_call
        assert self._getMachine() is None

        # do set
        assert value
        assert not self._bDumb
        self._bDumb = value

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
    def _evaluate(self, component_id, is_dumb, default_offline_reason):
        pass

    def _callEvaluate(self):
        assert self._getMachine() is not None

        for d in self._devices:
            ComponentDeviceConnectorPropertiesFile.modify_device(d)
        for x in self._connectors:
            ComponentDeviceConnectorPropertiesFile.modify_connector(x)

        self._realId, self._realDumb, self._realOfflineReason = self._evaluate(self._id, self._bDumb, self._defaultOfflineReason)

        if self._id is not None:
            assert self._realId == self._id

        if self._bDumb:
            assert self._realDumb

        if self._realDumb:
            assert self._realOfflineReason is None
        else:
            assert isinstance(self._realOfflineReason, OfflineReason)

        for d in self._devices:
            deviceId = d.get_id()
            if deviceId is not None and "%CID" in deviceId:
                assert self._realId is not None
                d.set_id(deviceId.replace("%CID", self._realId), pre_ready_call=True)
            d._parent = self
            d._callEvaluate()

        for x in self._connectors:
            connectorId = x.get_id()
            if connectorId is not None and "%CID" in connectorId:
                assert self._realId is not None
                x.set_id(connectorId.replace("%CID", self._realId), pre_ready_call=True)
            x._parent = self
            x._callEvaluate()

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

    def _getConnectors(self):
        if self._realDumb:
            return []
        else:
            return self._realConnectors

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

        # read:  self.has_set_id()
        # write: self.set_id()
        #        Can do the above operation only when this device is NOT attached to machine
        self._id = None

        # read:  self.get_name()
        # write: self.set_name()
        self._name = None

        # read:  self.get_id(), self.is_dumb(), self.is_online(), self.is_disabled(), self.get_offline_reason()
        #        Can do the above operation only when this device is attached to machine
        # write: self._real* are set by self._evaluate() when attached to machine
        self._realId = None
        self._realDumb = None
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

    def get_name(self):
        return self._name

    def get_id(self):
        assert self._getMachine() is not None

        return self._realId

    def is_dumb(self):
        assert self._getMachine() is not None

        return self._realDumb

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
    def _evaluate(self, device_id):
        pass

    def _callEvaluate(self):
        assert self._getMachine() is not None

        self._realId, self._realDumb, self._realOfflineReason = self._evaluate(self._id)

        if self._id is not None:
            assert self._realId == self._id

        if self._parent.is_dumb():
            assert self._realDumb

        if self._realDumb:
            assert self._realOfflineReason is None
        else:
            assert isinstance(self._realOfflineReason, OfflineReason)
            assert self._realOfflineReason not in [OfflineReason.POWER_OFF, OfflineReason.REMOVED]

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


class Connector:

    def __init__(self, connectorType):
        # parent machine or parent component
        self._parent = None

        # read:  self.get_connector_type()
        # write: No way to change "type of this connector"
        self._connectorType = connectorType
        assert self._connectorType is not None

        # read:  self.has_set_id()
        # write: self.set_id(), self.set_peer_connector_matcher()
        #        Can do the above operation only when this connector is NOT attached to machine
        self._id = None
        self._peerConnectorMatcher = None

        # read:  self.get_name()
        # write: self.set_name()
        self._name = None

        # read:  self.is_peripheral_connector()
        # write: self.set_peripheral_connector()
        self._bPeripheral = False

        # read:  self.get_id(), self.get_peer_connector_matcher(), self.is_dumb(), self.is_online(), self.is_disabled(), self.get_offline_reason(), self.get_peer_connector()
        #        Can do the above operation only when this connector is attached to machine
        # write: self._real* are set by self._evaluate() when attached to machine
        self._realId = None
        self._realDumb = None
        self._realOfflineReason = None
        self._realPeerConnectorMatcher = None

        # read:  self.get_peer_connector()
        #        Can do the above operation only when machine is ready
        # write: calculated when machine goes ready
        pass

    @property
    def parent(self):
        assert self._parent is not None
        return self._parent

    def get_connector_type(self):
        return self._connectorType

    def has_set_id(self):
        return self._id is not None

    def get_name(self):
        return self._name

    def get_id(self):
        assert self._getMachine() is not None

        return self._realId

    def get_peer_connector_matcher(self):
        assert self._getMachine() is not None

        return self._realPeerConnectorMatcher

    def is_dumb(self):
        assert self._getMachine() is not None

        return self._realDumb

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

    def get_peer_connector(self):
        assert self._readyCheck(False)

        # FIXME
        assert False

    def set_id(self, device_id, pre_ready_call=False):
        assert pre_ready_call
        assert self._getMachine() is None

        # do set
        assert self._id is None
        self._id = device_id

    def set_peer_connector_matcher(self, peer_connector_matcher, pre_ready_call=False):
        assert pre_ready_call
        assert self._getMachine() is None

        # do set
        if peer_connector_matcher == self._peerConnectorMatcher:
            return
        self._peerConnectorMatcher = peer_connector_matcher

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
    def _evaluate(self, device_id):
        pass

    def _callEvaluate(self):
        assert self._getMachine() is not None

        self._realId, self._realPeerConnectorMatcher, self._realDumb, self._realOfflineReason = self._evaluate(self._id, self._peerConnectorMatcher)

        if self._id is not None:
            assert self._realId == self._id

        if self._peerConnectorMatcher is not None:
            assert self._realPeerConnectorMatcher == self._peerConnectorMatcher

        if self._parent.is_dumb():
            assert self._realDumb

        if self._realDumb:
            assert self._realOfflineReason is None
        else:
            assert isinstance(self._realOfflineReason, OfflineReason)
            assert self._realOfflineReason not in [OfflineReason.POWER_OFF, OfflineReason.REMOVED]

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

    def _evaluate(self, component_id, is_dumb, default_offline_reason):
        return (
            None,   # realId
            [],     # realDevices
            [],     # realConnectors
            True,   # realDumb
            None    # realOfflineReason
        )


class DumbDevice(Device):

    def _evaluate(self, device_id):
        return (
            None,   # realId
            True,   # realDumb
            None    # realOfflineReason
        )


class DumbConnector(Connector):

    def _evaluate(self, device_id):
        return (
            None,   # realId
            True,   # realDumb
            None    # realOfflineReason
        )


class ParentManagedDevice(Device):

    def __init__(self, *kargs, real_device_id=None, real_dumb=False, real_offline_reason=OfflineReason.UNKNOWN):
        super().__init__(*kargs)
        self._idFromParent = real_device_id
        self._dumbFromparent = real_dumb
        self._offlineReasonFromParent = real_offline_reason

    def set_real_id(self, device_id):
        assert self._idFromParent is None
        self._idFromParent = device_id

    def set_real_dumb(self):
        assert self._dumbFromParent is None
        self._dumbFromParent = True
        self._offlineReasonFromParent = None

    def set_real_offline_reason(self, offline_reason):
        assert self._offlineReasonFromParent == OfflineReason.UNKNOWN
        self._offlineReasonFromParent = offline_reason

    def _evaluate(self, device_id, is_dumb, default_offline_reason):
        assert device_id is None
        assert not is_dumb
        assert default_offline_reason == OfflineReason.UNKNOWN
        return (self._idFromParent, self._dumbFromparent, self._offlineReasonFromParent)


class MachineUtil:

    # FIXME
    def check_peer_connector_matcher():
        pass

    # FIXME
    def checkPeripheralConnector():
        pass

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
