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
import pyudev
import pathlib
from .util import Util
from .const import MachineType, ComponentType, DeviceType, DisableType, KernelConfigType, KernelCmdlineParameterType
from .errors import ConfigError
from .handy import Handy, MachineInfo, SeatUdevRule, DumbComponentDevice


class Machine:

    @staticmethod
    def get():
        udevContext = pyudev.Context()
        machineInfoDict = MachineInfo.readFromMachineInfo()
        ret = None

        # get machine object
        vendor = None
        vendorPluginObj = None
        model = None
        block = None
        if True:
            # use vendor and model in /etc/machine-info (which is a part of systemd-hostnamed)
            vendor = machineInfoDict.get("HARDWARE_VENDOR", None)
            model = machineInfoDict.get("HARDWARE_MODEL", None)
            if vendor is not None and model is None:
                raise ConfigError("HARDWARE_VENDOR property is present but HARDWARE_MODEL property is missing in /etc/machine-info")
            if vendor is None and model is not None:
                raise ConfigError("HARDWARE_MODEL property is present but HARDWARE_VENDOR property is missing in /etc/machine-info")

            # use machine_detect() to get vendor and model
            for vendorName in Handy.getVendorNames():
                vendorPluginObj = Handy.getVendorModule(vendorName)
                ret = vendorPluginObj.machine_detect()
                if ret is not None:
                    vendor = vendorPluginObj.get_id()
                    model = ret[0]
                    block = ret[1]
                    break

        if vendor is not None:
            if vendorPluginObj is None:
                vendorPluginObj = Handy.getVendorModule(vendor)
            ret = vendorPluginObj.machine_get(model=model, block=block)
        else:
            ret = Machine()

        # supplement machine_type
        machineType = MachineInfo.getChassisTypeFromMachineInfoDict(machineInfoDict)
        if machineType is None:
            ret._setMachineType(machineType)

        # supplement name
        ret._setName(machineInfoDict.get("PRETTY_HOSTNAME", None))

        # supplement by udev devices
        for udevDev in udevContext.list_devices():
            # supplement component by udev devices
            if True:
                obj = Handy.findComponentFromComponentListByUdevDev(ret._components, udevDev)
                if obj is None:
                    componentVendor = udevDev.get("ID_COMPONENT_VENDOR", None)
                    componentModel = udevDev.get("ID_COMPONENT_MODEL", None)
                    componentType = udevDev.get("ID_COMPONENT_TYPE", None)
                    if componentVendor is not None:
                        if componentModel is None:
                            raise ConfigError("no ID_COMPONENT_MODEL property found for udev device %s" % (udevDev.path))
                        if componentType is not None:
                            raise ConfigError("redundant ID_COMPONENT_TYPE property found for udev device %s" % (udevDev.path))
                        obj = Handy.getVendorModule(componentVendor).component_get(componentModel, None)
                    elif componentModel is not None:
                        raise ConfigError("no ID_COMPONENT_VENDOR property found for udev device %s" % (udevDev.path))
                    elif componentType is not None:
                        obj = Component(component_type=componentType)
                    else:
                        raise ConfigError("invalid udev device %s" % (udevDev.path))
                    obj._parent = ret
                    ret._components.append(obj)

                if obj is not None:
                    obj._setName(udevDev.get("ID_COMPONENT_NAME", None))
                    if "ID_COMPONENT_DISABLEABLE" in udevDev:
                        if udevDev["ID_COMPONENT_DISABLEABLE"] == 1:
                            obj._setDisableable(True)         # may override vendor-plugin value
                        elif udevDev["ID_COMPONENT_DISABLEABLE"] == 0:
                            obj._setDisableable(False)        # may override vendor-plugin value
                        else:
                            raise ConfigError("invalid ID_COMPONENT_DISABLEABLE property found for udev device %s" % (udevDev.path))
                    if "ID_COMPONENT_REMOVABLE" in udevDev:
                        if udevDev["ID_COMPONENT_REMOVABLE"] == 1:
                            obj._setRemovable(True)           # may override vendor-plugin value
                        elif udevDev["ID_COMPONENT_REMOVABLE"] == 0:
                            obj._setRemovable(False)          # may override vendor-plugin value
                        else:
                            raise ConfigError("invalid ID_COMPONENT_REMOVABLE property found for udev device %s" % (udevDev.path))
                    if "ID_COMPONENT_PERIPHERAL" in udevDev:
                        if udevDev["ID_COMPONENT_PERIPHERAL"] == 1:
                            obj._setPeripheral(True)          # may override vendor-plugin value
                        elif udevDev["ID_COMPONENT_PERIPHERAL"] == 0:
                            obj._setPeripheral(False)         # may override vendor-plugin value
                        else:
                            raise ConfigError("invalid ID_COMPONENT_PERIPHERAL property found for udev device %s" % (udevDev.path))
                    continue

            # FIXME: supplement device by udev devices
            pass

        # supplement by seat udev rule file
        SeatUdevRule.readRuleFileAndUpdateComponentsAndDevices("seat-main", obj._components, obj._devices)

        # FIXME: supplement by libinput quirks file (if exists)
        pass

        # FIXME: supplement by component config file
        pass

        # supplement by dumb-component-device config file
        for item in DumbComponentDevice.read():
            if item["class"] == "component":
                # FIXME: check duplication
                del item["class"]
                obj = Component(**item)
                obj._parent = ret
                ret._components.append(obj)
            elif item["class"] == "device":
                # FIXME: check duplication
                del item["class"]
                obj = Device(**item)
                obj._parent = ret
                ret._devices.append(obj)
            elif item["class"] == "component.device":
                del item["class"]
                # FIXME
                assert False
            else:
                assert False

        # finish initialization
        ret._ready = True
        return ret

    def __init__(self, **kwargs):
        kwargs = kwargs.copy()

        # read:  self.get_name()
        # write: self.set_name()
        self._name = kwargs.pop("name", None)

        # read:  self.get_machine_type()
        # write: self.set_machine_type()
        self._type = kwargs.pop("machine_type", None)
        assert self._type is None or isinstance(self._type, MachineType)

        # read:  self.get_vendor(), self.get_model(), self.get_block(), self.get_serial()
        # write: self.set_manufacture_info()
        self._vendor = kwargs.pop("vendor", None)
        self._model = kwargs.pop("model", None)
        self._block = kwargs.pop("block", None)
        self._serialNumber = kwargs.pop("serial", None)
        if self._vendor is not None:
            assert self._vendor in Handy.getVendorNames()
            assert self._model is not None
        else:
            assert self._model is None
            assert self._block is None
            assert self._serialNumber is None

        # read:  self.get_seats()
        # write: self.add_seat(), self.remove_seat()
        pass

        # read:  self.get_system_components(), self.get_system_devices(), self.get_connectors(), self.get_peripherals()
        # write: self.add_component(), self.remove_component(), self.add_device(), self.remove_device()
        self._components = []
        self._devices = []

        # read:  self.get_lmsensors_config_file()
        # write: FIXME
        pass

        assert len(kwargs) == 0

        # this variable ensures that Machine object can only be created by Machine.get()
        self._ready = False

    def get_name(self):
        return self._name

    def get_machine_type(self):
        return self._type

    def get_vendor(self):
        return self._vendor

    def get_model(self):
        return self._model

    def get_block(self):
        # block are sub-model that are not known to ordinal customers, it's optional
        return self._block

    def get_serial(self):
        return self._serialNumber

    def get_seats(self):
        # FIXME
        return []

    def get_system_components(self, include_disabled=False):
        assert self._ready

        ret = []
        for c in self._components:
            if c.is_peripheral():
                continue
            if not include_disabled and c.is_disabled():
                continue
            assert not c.is_removed()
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

    def get_connectors(self, seat=None, include_disabled=False):
        assert self._ready
        assert seat is None

        # FIXME: should be only peripheral connectors
        ret = []
        for c in self.get_system_components(include_disabled=include_disabled):
            for d in c.get_devices():
                if not d.device_type.is_connector():
                    continue
                ret.append(d)
        for d in self.get_system_devices(include_disabled=include_disabled):
            if not d.device_type.is_connector():
                continue
            ret.append(d)
        return ret

    def get_peripherals(self, seat=None, include_disabled=False, include_removed=False):
        assert self._ready
        assert seat is None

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

    def set_name(self, name):
        assert self._ready
        if self.__setName(name):
            MachineInfo.saveToMachineInfo("PRETTY_HOSTNAME", name)

    def set_machine_type(self, machine_type):
        assert self._ready
        if self.__setMachineType(machine_type):
            MachineInfo.saveChassisTypeToConfig(machine_type)

    def set_manufacture_info(self, vendor, model, block, serial):
        # FIXME
        assert False

    def add_seat(self, seat_name):
        # FIXME
        assert False

    def remove_seat(self, seat_name):
        # FIXME
        assert False

    def add_component(self, component):
        assert self._ready

        self.__addComponent(component)

        if component.is_disabled() or component.is_removed():
            SeatUdevRule.writeRuleFile("seat-main", self._components, self._devices)
        elif component.is_dumb():
            DumbComponentDevice.write(self._components, self._devices)
        else:
            assert False

    def remove_component(self, component):
        assert self._ready

        self.__removeComponent(component)

        # FIXME: how to identify which file should be write
        if component.is_disabled() or component.is_removed():
            SeatUdevRule.writeRuleFile("seat-main", self._components, self._devices)
        elif component.is_dumb():
            DumbComponentDevice.write(self._components, self._devices)
        else:
            assert False

    def add_device(self, device):
        assert self._ready

        # FIXME
        assert False

    def remove_device(self, device):
        assert self._ready

        # FIXME
        assert False

    # FIXME: change prefix
    def get_lmsensors_config_file(self):
        assert self._ready

        pass

    def _setMachineType(self, machine_type):
        assert not self._ready
        self.__setMachineType(machine_type)

    def _setName(self, name):
        assert not self._ready
        self.__setName(name)

    def _addComponent(self, component):
        assert not self._ready
        self.__addComponent(component)

    def _removeComponent(self, component):
        assert not self._ready
        self.__removeComponent(component)

    def __setName(self, name):
        assert MachineInfo.checkMachineName(name)
        if name == self._name:
            return False
        self._name = name
        return True

    def __setMachineType(self, machine_type):
        assert isinstance(machine_type, MachineType)
        if machine_type == self._type:
            return False
        self._type = machine_type
        return True

    def __addComponent(self, component):
        assert isinstance(component, Component)

        # components that are not dumb nor offline should be auto detected, not added here
        if component.is_dumb():
            pass
        elif not component.is_online():
            pass
        else:
            assert False

        # name duplication check
        if True:
            tlist = [self._name]
            for c in self._components:
                tlist += [c.get_name()] + [d.get_name() for d in c._devices]
            for d in self._devices:
                tlist += [d.get_name()]
            tlist += [component.get_name()] + [d.get_name() for d in component._devices]
            tlist = [x for x in tlist if x is not None]
            assert len(set(tlist)) == len(tlist)

        # match rules duplication check
        if not component.is_dumb():
            if component.name is not None:
                for c in self._components:
                    if Handy.compareMatchRules(component.get_match_rules(), c.get_match_rules()):
                        assert False
                for c in self._components:
                    for d in c._devices:
                        if Handy.compareMatchRules(component.get_match_rules(), d.get_match_rules()):
                            assert False
                for d in self._devices:
                    if Handy.compareMatchRules(component.get_match_rules(), d.get_match_rules()):
                        assert False
            else:
                for c in self._components:
                    if c.get_name() is not None:
                        if Handy.compareMatchRules(component.get_match_rules(), c.get_match_rules()):
                            assert False
                for c in self._components:
                    for d in c._devices:
                        if d.get_name() is not None:
                            if Handy.compareMatchRules(component.get_match_rules(), d.get_match_rules()):
                                assert False
                for d in self._devices:
                    if d.get_name() is not None:
                        if Handy.compareMatchRules(component.get_match_rules(), d.get_match_rules()):
                            assert False
            for device in component._devices:
                if not device.is_dumb():
                    if device.get_name() is not None:
                        for c in self._components:
                            if Handy.compareMatchRules(device.get_match_rules(), c.get_match_rules()):
                                assert False
                        for c in self._components:
                            for d in c._devices:
                                if Handy.compareMatchRules(device.get_match_rules(), d.get_match_rules()):
                                    assert False
                        for d in self._devices:
                            if Handy.compareMatchRules(device.get_match_rules(), d.get_match_rules()):
                                assert False
                    else:
                        for c in self._components:
                            if c.get_name() is not None:
                                if Handy.compareMatchRules(device.get_match_rules(), c.get_match_rules()):
                                    assert False
                        for c in self._components:
                            for d in c._devices:
                                if d.get_name() is not None:
                                    if Handy.compareMatchRules(device.get_match_rules(), d.get_match_rules()):
                                        assert False
                        for d in self._devices:
                            if d.get_name() is not None:
                                if Handy.compareMatchRules(device.get_match_rules(), d.get_match_rules()):
                                    assert False

        # do add
        self._components.append(component)

    def __removeComponent(self, component):
        # only components dumb or offline components can be removed
        if component.is_dumb():
            pass
        elif not component.is_online():
            pass
        else:
            assert False

        # do remove
        self._components.remove(component)

    def check(self, auto_fix=False, error_callback=None):
        errCb = error_callback if error_callback is not None else Util.doNothing
        machineInfoDict = MachineInfo.readFromMachineInfo()

        if self._machineId is None:
            if auto_fix:
                self.set_machine_id(MachineId.generateMachineId())
            else:
                errCb("No machine id configured.")

        if self._name is None:
            errCb("No machine name configured.")

        if "HARDWARE_VENDOR" in machineInfoDict and (self._vendorPluginObj is None or self._vendorPluginObj.get_id() != machineInfoDict["HARDWARE_VENDOR"]):
            errCb("invalid HARDWARE_VENDOR property in /etc/machine-info.")

        if "HARDWARE_MODEL" in machineInfoDict and self._model != machineInfoDict["HARDWARE_MODEL"]:
            errCb("invalid HARDWARE_MODEL property in /etc/machine-info.")

        if self._type is None:
            errCb("No chassis type configured.")

        # FIXME
        # fpemud-os: kill CONFIG_VT, use seat-main instead of seat0
        # should be removed after logind can use seat0
        if True:
            fullfn, buf = self._generateRuleFile()
            if not os.path.exists(fullfn) or pathlib.Path(fullfn).read_text() != buf:
                if auto_fix:
                    with open(fullfn, "w") as f:
                        f.write(buf)
                else:
                    errCb("Invalid content for %s." % (fullfn))

        # FIXME
        # check sensor.conf is good
        # check the result of sensor-detect is same as sensor.conf


class Component:

    def __init__(self, vendor, model, block, componentType, devices, defaultMatcher):
        # read:  self.get_vendor(), self.get_model(), self.get_block()
        # write: No way to change "manufacture of this component"
        self._vendor = vendor
        self._model = model
        self._block = block
        if self._vendor is not None:
            assert self._model is not None
        else:
            assert self._model is None
            assert self._block is None

        # read:  self.get_component_type()
        # write: No way to change "type of this component"
        self._componentType = componentType
        assert self._componentType is not None

        # read:  self.get_all_devices(), self.query_devices(), self.get_default_matcher(), self.is_dumb()
        # write: self.to_dumb_component()
        #        "dumb -> normal" is not supported
        self._devices = devices
        self._defaultMatcher = defaultMatcher
        if self._defaultMatcher is None:
            # dumb component must have no devices
            assert len(self._devices) == 0

        # read:  self.get_matcher()
        # write: self.add_rules_to_matcher(), self.reset_matcher()
        self._matcher = self._defaultMatcher

        # read:  self.get_default_offline_reason()
        # write: self.set_default_offline_reason()
        self._defaultOfflineReason = OfflineReason.REMOVED

        # read:  self.get_serial()
        # write: self.set_serial()
        self._serial = None

        # read:  self.is_peripheral()
        # write: self.set_peripheral()
        self._bPeripheral = False

        # read:  self.get_seat()
        # write: self.set_seat()
        pass

        # read:  self.get_name()
        # write: self.set_name()
        self._name = None

        # read:  self.is_online(), self.is_disabled(), self.is_removed(), self.get_offline_reason()
        #        Runtime properties, only "attached Component object" can do the above operations
        # write: Runtime properties, not writable
        pass

        # read:  self.get_kernel_config(), self.get_kernel_cmdline_paramter(), self.get_lmsensors_config_file()
        #        Runtime properties, only "attached Component object" can do the above operations
        # write: Runtime properties, not writable
        pass

        # this variable differentiates "standalone Component object" and "attached Component object"
        self._parent = None

        # last rite check
        assert not Handy.hasDuplicateNames(self)
        assert not Handy.hasDuplicateMatchers(self)

    def get_vendor(self):
        return self._vendor

    def get_model(self):
        return self._model

    def get_block(self):
        # block are sub-model that are not known to ordinal customers, it's optional
        return self._block

    def get_component_type(self):
        return self._componentType

    def get_all_devices(self):
        return self._devices

    def query_devices(self, include_disabled=False):
        ret = []
        for d in self._devices:
            if not include_disabled and d.is_disabled():
                continue
            ret.append(d)
        return ret

    def is_dumb(self):
        return self._defaultMatcher is None

    def get_matcher(self):
        return self._matcher

    def get_default_offline_reason(self):
        return self._defaultOfflineReason

    def get_serial(self):
        return self._serialNumber

    def is_peripheral(self):
        return self._bPeripheral

    def get_seat(self):
        # FIXME
        return None

    def get_name(self):
        return self._name

    def is_online(self):
        assert self.__ready()
        if self.is_dumb():
            return True
        return self._bOnline

    def is_disabled(self):
        assert self.__ready()
        if self.is_online():
            return False
        return self.get_offline_reason() in [OfflineReason.DISABLED_BY_HARDWARE, OfflineReason.DISABLED_BY_BIOS, OfflineReason.DISABLED_BY_KERNEL_CONFIG, OfflineReason.DISABLED_BY_KERNEL_CMDLINE_PARAMETER]

    def is_removed(self):
        assert self.__ready()
        if self.is_online():
            return False
        return self.get_offline_reason() in [OfflineReason.REMOVED]

    def get_offline_reason(self):
        assert self.__ready()
        assert not self.is_dumb()
        assert not self._bOnline

        if False:                                                           # FIXME
            return OfflineReason.DISABLED_BY_KERNEL_CONFIG
        elif False:                                                         # FIXME
            return OfflineReason.DISABLED_BY_KERNEL_CMDLINE_PARAMETER
        else:
            return self._defaultOfflineReason

    def get_kernel_config(self, operation):
        assert self.__ready()
        assert not self.is_dumb()
        if operation == KernelConfigType.DISABLE:
            return None

    def get_kernel_cmdline_paramter(self, operation):
        assert self.__ready()
        assert not self.is_dumb()
        if operation == KernelCmdlineParameterType.DISABLE:
            return None
        else:
            assert False

    def get_lmsensors_config_file(self):
        assert self.__ready()
        # FIXME

    def to_dumb_component(self):
        assert self._defaultMatcher is not None

        self._defaultMatcher = None
        self._devices = []
        self._matcher = None

    def add_rules_to_matcher(self):
        assert False
        # FIXME: record to file

    def reset_matcher(self):
        assert False
        self._matcher = self._defaultMatcher.copy()
        # FIXME: record to file

    def set_default_offline_reason(self, offline_reason, pre_ready_call=False):
        assert isinstance(reason, OfflineReason)
        assert self.__readyCheck(pre_ready_call)

        if offline_reason == self._defaultOfflineReason:
            return
        self._defaultOfflineReason = offline_reason

        if not pre_ready_call:
            # FIXME: record to file
            pass

    def set_serial(self, serial, pre_ready_call=False):
        assert self.__readyCheck(pre_ready_call)

        if serial == self._serial:
            return
        self._serial = serial

        if not pre_ready_call:
            # FIXME: record to file
            pass

    def set_peripheral(self, value, pre_ready_call=False):
        assert self.__readyCheck(pre_ready_call)

        if value == self._bPeripheral:
            return
        self._bPeripheral = value

        if not pre_ready_call:
            # FIXME: record to file
            pass

    def set_seat(self, seat_name, pre_ready_call=False):
        # FIXME
        assert False

    def set_name(self, name, pre_ready_call=False):
        assert self.__readyCheck(pre_ready_call)

        if name == self._name:
            return
        self._name = name

        assert not _Util.hasDuplicateNames(self)

        if not pre_ready_call:
            # FIXME: record to file
            pass

    def __ready(self):
        return self._parent is not None and self._parent._ready

    def __readyCheck(self, pre_ready_call):
        if pre_ready_call:
            return self.__ready()
        else:
            return not self.__ready()


class Device:

    def __init__(self, vendor, model, block, deviceType, defaultMatcher):
        # read:  self.get_vendor(), self.get_model(), self.get_block()
        # write: No way to change "manufacture of this device"
        self._vendor = vendor
        self._model = model
        self._block = block
        if self._vendor is not None:
            assert self._model is not None
        else:
            assert self._model is None
            assert self._block is None

        # read:  self.get_device_type()
        # write: No way to change "type of this device"
        self._deviceType = deviceType
        assert self._deviceType is not None

        # read:  self.get_default_matcher(), self.is_dumb()
        # write: self.to_dumb_device()
        #        "dumb -> normal" is not supported
        self._defaultMatcher = defaultMatcher

        # read:  self.get_matcher()
        # write: self.add_rules_to_matcher(), self.reset_matcher()
        self._matcher = self._defaultMatcher

        # read:  self.get_default_offline_reason()
        # write: self.set_default_offline_reason()
        self._defaultOfflineReason = OfflineReason.REMOVED

        # read:  self.get_serial()
        # write: self.set_serial()
        self._serial = None

        # read:  self.get_name()
        # write: self.set_name()
        self._name = None

        # read:  self.is_online(), self.is_disabled(), self.is_removed(), self.get_offline_reason()
        #        Runtime properties, only "attached Device object" can do the above operations
        # write: Runtime properties, not writable
        pass

        # read:  self.get_kernel_config(), self.get_kernel_cmdline_paramter(), self.get_lmsensors_config_file()
        #        Runtime properties, only "attached Device object" can do the above operations
        # write: Runtime properties, not writable
        pass

        # this variable differentiates "standalone Device object" and "attached Device object"
        self._parent = None

        # last rite check
        assert not Handy.hasDuplicateNames(self)
        assert not Handy.hasDuplicateMatchers(self)

    def get_vendor(self):
        return self._vendor

    def get_model(self):
        return self._model

    def get_block(self):
        # block are sub-model that are not known to ordinal customers, it's optional
        return self._block

    def get_device_type(self):
        return self._deviceType

    def is_dumb(self):
        return self._defaultMatcher is None

    def get_matcher(self):
        return self._matcher

    def get_default_offline_reason(self):
        return self._defaultOfflineReason

    def get_serial(self):
        return self._serial

    def get_name(self):
        return self._name

    def is_online(self):
        assert self.__ready()
        if self.is_dumb():
            return True
        return self._bOnline

    def is_disabled(self):
        assert self.__ready()
        if self.is_online():
            return False
        return self.get_offline_reason() in [OfflineReason.DISABLED_BY_HARDWARE, OfflineReason.DISABLED_BY_BIOS, OfflineReason.DISABLED_BY_KERNEL_CONFIG, OfflineReason.DISABLED_BY_KERNEL_CMDLINE_PARAMETER]

    def is_removed(self):
        assert self.__ready()
        if self.is_online():
            return False
        return self.get_offline_reason() in [OfflineReason.REMOVED]

    def get_offline_reason(self):
        assert self.__ready()
        assert not self.is_dumb()
        assert not self._bOnline

        if False:                                                           # FIXME
            return OfflineReason.DISABLED_BY_KERNEL_CONFIG
        elif False:                                                         # FIXME
            return OfflineReason.DISABLED_BY_KERNEL_CMDLINE_PARAMETER
        else:
            return self._defaultOfflineReason

    def get_kernel_config(self, operation):
        assert self.__ready()
        assert not self.is_dumb()
        if operation == KernelConfigType.DISABLE:
            return None

    def get_kernel_cmdline_paramter(self, operation):
        assert self.__ready()
        assert not self.is_dumb()
        if operation == KernelCmdlineParameterType.DISABLE:
            return None
        else:
            assert False

    def get_lmsensors_config_file(self):
        assert self.__ready()

    def to_dumb_device(self):
        assert self._defaultMatcher is not None

        self._defaultMatcher = None
        self._matcher = None

    def add_rules_to_matcher(self):
        assert False
        # FIXME: record to file

    def reset_matcher(self):
        assert False
        self._matcher = self._defaultMatcher.copy()
        # FIXME: record to file

    def set_default_offline_reason(self, offline_reason, pre_ready_call=False):
        assert isinstance(reason, OfflineReason)
        assert self.__readyCheck(pre_ready_call)

        if offline_reason == self._defaultOfflineReason:
            return
        self._defaultOfflineReason = offline_reason

        if not pre_ready_call:
            # FIXME: record to file
            pass

    def set_serial(self, serial, pre_ready_call=False):
        assert self.__readyCheck(pre_ready_call)

        if serial == self._serial:
            return
        self._serial = serial

        if not pre_ready_call:
            # FIXME: record to file
            pass

    def set_name(self, name, pre_ready_call=False):
        assert self.__readyCheck(pre_ready_call)

        if name == self._name:
            return
        self._name = name

        assert not _Util.hasDuplicateNames(self)

        if not pre_ready_call:
            # FIXME: record to file
            pass

    def __ready(self):
        if isinstance(self._parent, Machine):
            return self._parent._ready
        elif isinstance(self._parent, Component):
            return self._parent is not None and self._parent._ready
        else:
            assert self._parent is None
            return False

    def __readyCheck(self, pre_ready_call):
        if pre_ready_call:
            return self.__ready()
        else:
            return not self.__ready()


class _Util:

    @staticmethod
    def hasDuplicateNames(obj):

        def _getNameListMachine(obj):
            tlist = [obj.get_name()]
            for c in obj.get_all_components():
                tlist += [c.get_name()] + [d.get_name() for d in c.get_all_devices()]
            for d in obj.get_all_devices:
                tlist += [d.get_name()]
            tlist += [component.get_name()] + [d.get_name() for d in component.get_all_devices()]
            return tlist

        def _getNameListComponent(obj):
            tlist = [obj.get_name()]
            for d in obj.get_all_devices:
                tlist += [d.get_name()]
            return tlist

        if isinstance(obj, Machine):
            tlist = _getNameListMachine(obj)
        elif isinstance(obj, Component):
            if obj._parent is not None:
                tlist = _getNameListMachine(obj._parent)
            else:
                tlist = _getNameListComponent(obj)
        elif isinstance(obj, Device):
            if obj._parent is not None:
                if obj._parent._parent is not None:
                    tlist = _getNameListMachine(obj._parent._parent)
                else:
                    tlist = _getNameListComponent(obj._parent)
            else:
                return False
        else:
            assert False

        tlist = [x for x in tlist if x is not None]
        return len(set(tlist)) == len(tlist)

    @staticmethod
    def hasDuplicateMatchers(obj):

        def _getMatcherListMachine(obj):
            tlist = [obj.get_matcher()]
            for c in obj.get_all_components():
                tlist += [c.get_matcher()] + [d.get_matcher() for d in c.get_all_devices()]
            for d in obj.get_all_devices:
                tlist += [d.get_matcher()]
            tlist += [component.get_matcher()] + [d.get_matcher() for d in component.get_all_devices()]
            return tlist

        def _getMatcherListComponent(obj):
            tlist = [obj.get_matcher()]
            for d in obj.get_all_devices:
                tlist += [d.get_matcher()]
            return tlist

        if isinstance(obj, Machine):
            tlist = _getMatcherListMachine(obj)
        elif isinstance(obj, Component):
            if obj._parent is not None:
                tlist = _getMatcherListMachine(obj._parent)
            else:
                tlist = _getMatcherListComponent(obj)
        elif isinstance(obj, Device):
            if obj._parent is not None:
                if obj._parent._parent is not None:
                    tlist = _getMatcherListMachine(obj._parent._parent)
                else:
                    tlist = _getMatcherListComponent(obj._parent)
            else:
                return False
        else:
            assert False

        tlist = [x for x in tlist if x is not None]
        return len(set(tlist)) == len(tlist)


"""
self.hwDict example:
{
    "mobo": {
        "vendor": "Asrock",
        "model": "X399 Fatality Professional Gaming",
    },
    "cpu": {
        "vendor": "Intel",
        "model": "i7-4600U",
        "cores": 4,
    },
    "memory: {
        "size": 16,             # in GiB
    },
    "gpu": {


    },
    "worker-gpu": {


    },
    "fan": {
        "only-fan": {
            "model": "Embedded",
            "power": "weak",
        },
    }

}
"""
