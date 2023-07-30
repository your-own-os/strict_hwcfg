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


from .const import MachineType
from .const import ComponentType
from .const import DeviceType
from .common import ConfigError
from .vendor import VendorUtil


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
            for vendorName in VendorUtil.getVendorNames():
                vendorPluginObj = VendorUtil.getVendorModule(vendorName)
                ret = vendorPluginObj.machine_detect()
                if ret is not None:
                    vendor = vendorPluginObj.get_id()
                    model = ret[0]
                    block = ret[1]
                    break

        if vendor is not None:
            if vendorPluginObj is None:
                vendorPluginObj = VendorUtil.getVendorModule(vendor)
            ret = vendorPluginObj.machine_get(model=model, block=block)
        else:
            ret = Machine()

        # supplement machine_type
        machineType = MachineInfo.getChassisTypeFromMachineInfoDict(machineInfoDict)
        if machineType is None:
            ret._type = machineType

        # supplement name
        ret._name = machineInfoDict.get("PRETTY_HOSTNAME", None)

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
                        obj = VendorUtil.getVendorModule(componentVendor).component_get(componentModel, None)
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
        SeatUdevRule.readRuleFileAndModifyComponentsAndDevices("seat-main", self._components, self._devices)

        # supplement by config file dumb-component-device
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

        self._type = kwargs.pop("machine_type", None)
        assert self._type is None or isinstance(self._type, MachineType)

        self._vendor = kwargs.pop("vendor", None)
        self._model = kwargs.pop("model", None)
        self._block = kwargs.pop("block", None)
        self._serialNumber = kwargs.pop("serial", None)
        if self._vendor is None:
            assert self._model is None and self._block is None and self._serialNumber is None
        elif self._model is None:
            assert self._vendor in VendorUtil.getVendorNames()
            assert self._block is None and self._serialNumber is None

        self._name = kwargs.pop("name", None)

        self._components = kwargs.pop("components", [])
        # FIXME: don't allow multiple no-name-same-type components

        self._devices = kwargs.pop("devices", [])
        # FIXME: don't allow multiple no-name-same-type components

        # this variable ensures that Machine object can only be created by Machine.get()
        self._ready = False

        assert len(kwargs) == 0

    @property
    def machine_type(self):
        return self._type

    @property
    def vendor(self):
        return self._vendor

    @property
    def model(self):
        return self._model

    @property
    def block(self):
        # block are sub-model that are not known to ordinal customers, it's optional
        return self._block

    @property
    def serial(self):
        return self._serialNumber

    @property
    def name(self):
        return self._name

    def get_seats(self):
        # FIXME
        return []

    def get_system_components(self, include_disabled=False):
        ret = []
        for c in self._components:
            if c.is_peripheral():
                continue
            if not include_disabled and c.is_disabled():
                continue
            ret.append(c)
        return ret

    def get_system_devices(self, include_disabled=False):
        ret = []
        for d in self._devices:
            if not include_disabled and d.is_disabled():
                continue
            ret.append(d)
        return ret

    def get_connectors(self, seat=None, include_disabled=False):
        # FIXME: should be only peripheral connectors
        assert seat is None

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

    def set_machine_type(self, machine_type):
        assert isinstance(machine_type, MachineType)

        if machine_type == self._type:
            return

        self._type = machine_type
        MachineInfo.saveChassisTypeToConfig(machine_type)

    def set_name(self, name):
        assert MachineInfo.checkMachineName(name)

        if name == self._name:
            return

        self._name = name
        MachineInfo.saveToMachineInfo("PRETTY_HOSTNAME", name)

    def add_disabled_system_component(self, component):
        pass

    def add_dumb_system_component(self, component):
        assert component.is_dump() and not component.is_peripheral()
        assert all([component.name != x.name for x in self._components])
        assert all([component.name != x.name for x in self._devices])

        self._components.append(component)
        DumbComponentDevice.write(self._components, self._devices)

    def add_disabled_system_device(self, device):
        pass

    def add_dumb_system_device(self, device):
        assert device.is_dump()
        assert all([device.name != x.name for x in self._components])
        assert all([device.name != x.name for x in self._devices])

        self._devices.append(device)
        DumbComponentDevice.write(self._components, self._devices)

    def add_disabled_peripheral(self, component):
        pass

    def add_removed_peripheral(self, component):
        pass

    def add_dumb_peripheral(self, component):
        assert component.is_dump() and component.is_peripheral()
        assert all([component.name != x.name for x in self._components])
        assert all([component.name != x.name for x in self._devices])

        self._components.append(component)
        DumbComponentDevice.write(self._components, self._devices)

    # change prefix
    def get_lmsensors_config_file(self):
        pass






    def add_component(self, name, vendor=None, model=None, block=None, serial=None, is_peripheral=False, is_removable=False, udev_match=None):
        assert all([name != v.name for v in self._componentDict.values()])
        assert all([name != k for k in self._dumbComponentDict.keys()])

        if vendor is None:
            assert model is None and block is None and serial is None
        elif model is None:
            assert block is None and serial is None

        if udev_match is None:
            self._componentDict[name] = Component(name, vendor, model, block, serial, is_peripheral, is_removable, udev_match)
            self._writeRuleFile()
        else:
            assert udev_match is None
            self._dumbComponentDict[name] = Component(name, vendor, model, block, serial, is_peripheral, is_removable, udev_match)
            DumbComponentInfo.write(self._dumbComponentDict)

    def add_component_by_udev_device(self, name, device, is_peripheral=False, is_removable=False):
        assert all([name != v.name for v in self._componentDict.values()])
        assert all([name != k for k in self._dumbComponentDict.keys()])
        assert isinstance(device, pyudev.Device)

        # FIXME: should auto detect or calculate vendor, model, block, serial, match_pattern
        assert False

    def remove_component(self, name):
        for m, obj in self._componentDict.items():
            if obj.name == name:
                assert obj.is_peripheral()
                del self._componentDict[m]
                self._writeRuleFile()
                return

        for k in self._dumbComponentDict.keys():
            if k == name:
                del self._dumbComponentDict[k]
                DumbComponentInfo.write(self._dumbComponentDict)
                return

        assert False

    def check(self, auto_fix=False, error_callback=None):
        errCb = error_callback if error_callback is not None else MyUtil.doNothing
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

    def _matchBlackListComponentOrDevice(self, udevMatch):
        if udevMatch is None:
            # there's no need nor no way to blacklist dumb component or device
            return False
        else:
            return udevMatch in self._blacklistDict.values()

    def _readRuleFile(self):
        fullfn = "/etc/udev/rules.d/72-seat-main.rules"

        retPeripheralDict = dict()

        section = None
        preEnd = False
        for line in pathlib.Path(fullfn).read_text().split("\n"):
            if section is None:
                if line == "# seat":
                    section = "seat"                  # seat section
                elif line == "# component":
                    section = "component"             # component section
                else:
                    pass
                continue
            else:
                if line == "":
                    if not preEnd:
                        preEnd = True
                    else:
                        section = None          # exit section after two consecutive \n
                        preEnd = False
                    continue
                
            if section == "seat":
                continue

            if section == "component":
                m = re.search(r'(.*), ENV\{ID_COMPONENT_NAME\}="(.*?)"', line)
                if m is None:
                    continue
                pMatch = m.group(1)
                pName = m.group(2)

                m = re.search(r'ENV\{ID_COMPONENT_VENDOR\}="(.*?)"', line)
                if m is None:
                    pVendor = None
                else:
                    pVendor = m.group(1)

                m = re.search(r'ENV\{ID_COMPONENT_MODEL\}="(.*?)"', line)
                if m is None:
                    pModel = None
                else:
                    pModel = m.group(1)

                m = re.search(r'TAG+="peripheral"', line)
                if m is not None:
                    pRemovable = False
                else:
                    m = re.search(r'TAG+="removable-peripheral"', line)
                    if m is not None:
                        pRemovable = True
                    else:
                        raise ConfigError("invalid content in %s" % (fullfn))

                retPeripheralDict[pMatch] = Component(self, pName, pVendor, pModel, None, None, pRemovable)
                continue

            # ignore other section type
            pass

        return retPeripheralDict

    def _generateRuleFile(self):
        fullfn = "/etc/udev/rules.d/72-seat-main.rules"

        buf = ""
        if True:
            buf += "# seat\n"
            buf += 'TAG=="seat", ENV{ID_SEAT}="seat-main"\n'
            buf += "\n"
            buf += "\n"
        if True:
            buf += "# component\n"
            for m, obj in self._componentDict.items():
                buf += '%s, ENV{ID_COMPONENT_NAME}="%s"' % (m, obj.name)
                if obj.vendor is not None:
                    buf += ', ENV{ID_COMPONENT_VENDOR}="%s"' % (obj.vendor)
                if obj.model is not None:
                    buf += ', ENV{ID_COMPONENT_MODEL}="%s"' % (obj.model)
            buf += "\n"
            buf += "\n"
        if True:
            buf += "# peripheral\n"
            for m, obj in self._componentDict.items():
                if not obj.is_removable():
                    buf += '%s, TAG+="peripheral"\n' % (m)
                else:
                    buf += '%s, TAG+="removable-peripheral"\n' % (m)
            buf += "\n"
            buf += "\n"

        return (fullfn, buf)

    def _writeRuleFile(self):
        fullfn, buf = self._generateRuleFile()
        with open(fullfn, "w") as f:
            f.write(buf)


class Component:

    def __init__(self, **kwargs):
        kwargs = kwargs.copy()

        self._type = kwargs.pop("component_type")
        assert isinstance(self._type, ComponentType)                              # we must have a component type

        self._vendor = kwargs.pop("vendor", None)
        self._model = kwargs.pop("model", None)
        self._block = kwargs.pop("block", None)
        self._serialNumber = kwargs.pop("serial", None)
        if self._vendor is None:
            assert self._model is None and self._block is None and self._serialNumber is None
        elif self._model is None:
            assert self._block is None and self._serialNumber is None

        self._name = kwargs.pop("name", None)

        self._bDumb = kwargs.pop("is_dumb", False)
        self._bDisableable = kwargs.pop("is_disableable", False)
        self._bRemovable = kwargs.pop("is_removable", False)
        assert not (self._bDumb and (self._bDisableable or self._bRemovable))     # we can't disable or remove a dumb component
        assert not (self._bDisableable and self._bRemovable)                      # we can't differentiate disabled and removed

        self._bPeripheral = kwargs.pop("is_peripheral", False)
        if self._bPeripheral:
            self._connectedOn = kwargs.pop("connected_on", None)
        else:
            assert "connected_on" not in kwargs

        self._disableType = kwargs.pop("disable_type", None)
        if self._disableType is not None:
            assert isinstance(self._disableType, DisableType)
            assert self._bDisableable

        self._bRemoved = kwargs.pop("removed_status", False)
        if self._bRemoved:
            assert self._bRemovable

        self._udevMatch = kwargs.pop("udev_match", None)
        if self._udevMatch is not None:
            # dumb component or blacklisted component should have no devices
            self._devices = kwargs.pop("devices", [])
            # FIXME: don't allow multiple no-name-same-type devices

        assert len(kwargs) == 0

        # this variable differentiates "standalone Component object" and "attached Component object"
        self._parent = None

    @property
    def component_type(self):
        return self._type

    @property
    def vendor(self):
        return self._vendor

    @property
    def model(self):
        return self._model

    @property
    def block(self):
        # block are sub-model that are not known to ordinal customers, it's optional
        return self._block

    @property
    def serial(self):
        return self._serialNumber

    @property
    def name(self):
        return self._name

    def is_dumb(self):
        return self._bDumb

    def is_disableable(self):
        return self._bDisableable 

    def is_removable(self):
        return self._bRemovable

    def is_peripheral(self):
        return self._bPeripheral

    def is_disabled(self):
        assert self.is_disableable()
        return self._disableType is not None

    def is_removed(self):
        assert self.is_removable()
        return self._bRemoved

    def get_devices(self, include_disabled=False):
        assert self._udevMatch is not None
        return [d for d in self._devices if include_disabled or not d.is_disabled()]

    def get_disable_type(self):
        assert self.is_disabled()
        return self._disableType

    def set_name(self, name):
        assert self._parent is not None
        self.__setName(name)

    def set_manufacture_info(self, vendor, model, block, serial):
        assert self._parent is not None
        # FIXME
        assert False

    def set_disableable(self, value):
        assert self._parent is not None
        self.__setDisableable(value)

    def set_removable(self, value):
        assert self._parent is not None
        self.__setRemovable(value)

    def set_peripheral(self, value):
        assert self._parent is not None
        self.__setPerpheral(value)

    def add_disabled_device(self, device):
        assert self._parent is not None
        # FIXME

    def add_dumb_device(self, device):
        assert self._parent is not None
        # FIXME

    # change prefix
    def get_udev_match(self):
        assert self._parent is not None
        assert self._udevMatch is not None
        return self._udevMatch

    # change prefix
    def get_udev_rule(self):
        assert self._parent is not None
        assert self._udevMatch is not None

        buf += '%s' % (self._udevMatch)

        if self._vendor is not None:
            assert self._model is not None
            buf += ', ENV{ID_COMPONENT_VENDOR}="%s", ENV{ID_COMPONENT_MODEL}="%s"' % (self._vendor, self._model)
        else:
            buf += ', ENV{ID_COMPONENT_TYPE}="%s"' % (self._type.value)

        if self._name is not None:
            buf += ', ENV{ID_COMPONENT_NAME}="%s"' % (self._name)

        # FIXME: should consider override
        if self._bDisableable:
            buf += ', ENV{ID_COMPONENT_DISABLEABLE}=1'

        # FIXME: should consider override
        if self._bRemovable:
            buf += ', ENV{ID_COMPONENT_REMOVABLE}=1'

        # FIXME: should consider override
        if self._bPeripheral:
            buf += ', ENV{ID_COMPONENT_PERIPHERAL}=1'

        return buf

    # change prefix
    def get_kernel_config(self, operation):
        assert self._parent is not None
        if operation == KernelConfigType.DISABLE:
            return None

    # change prefix
    def get_kernel_cmdline_paramter(self, operation):
        assert self._parent is not None
        assert self._udevMatch is not None
        if operation == KernelCmdlineParameterType.DISABLE:
            return None
        else:
            assert False

    # change prefix
    def get_lmsensors_config_file(self):
        pass

    def _setName(self, name):
        assert self._parent is None or not self._parent._ready
        self.__setName(name)

    def _setManufactureInfo(self, vendor, model, block, serial):
        assert self._parent is None or not self._parent._ready
        self.__setManufactureInfo(vendor, model, block, serial)

    def _setDisableable(self, value):
        assert self._parent is None or not self._parent._ready
        self.__setDisableable(value)

    def _setRemovable(self, value):
        assert self._parent is None or not self._parent._ready
        self.__setRemovable(value)

    def _setPerpheral(self, value):
        assert self._parent is None or not self._parent._ready
        self._setPerpheral(value)

    def __setName(self, name):
        # FIXME: add check
        self._name = name

    def __setManufactureInfo(self, vendor, model, block, serial):
        # FIXME: add check
        self._vendor = vendor
        self._model = model
        self._block = block
        self._serialNumber = serial

    def __setDisableable(self, value):
        # FIXME: add check
        self._bDisableable = value

    def __setRemovable(self, value):
        # FIXME: add check
        self._bRemovable = value

    def __setPerpheral(self, value):
        # FIXME: add check
        self._bPeripheral = value


class Device:

    def __init__(self, **kwargs):
        kwargs = kwargs.copy()

        self._type = kwargs.pop("device_type")
        assert isinstance(self._type, DeviceType)                              # we must have a device type

        self._vendor = kwargs.pop("vendor", None)
        self._model = kwargs.pop("model", None)
        self._block = kwargs.pop("block", None)
        if self._vendor is None:
            assert self._model is None and self._block is None
        elif self._model is None:
            assert self._block is None

        self._name = kwargs.pop("name", None)

        self._bDumb = kwargs.pop("is_dumb", False)
        self._bDisableable = kwargs.pop("is_disableable", False)
        assert not (self._bDumb and self._bDisableable)                        # we can't disable a dumb component

        self._disableType = kwargs.pop("disable_type", None)
        if self._disableType is not None:
            assert isinstance(self._disableType, DisableType)
            assert self._bDisableable

        self._udevMatch = kwargs.pop("udev_match", None)

        assert len(kwargs) == 0

        # this variable differentiates "po Device object" and "valid Device object"
        self._parent = None

    @property
    def device_type(self):
        return self._type

    @property
    def vendor(self):
        return self._vendor

    @property
    def model(self):
        return self._model

    @property
    def block(self):
        # block are sub-model that are not known to ordinal customers, it's optional
        return self._block

    @property
    def name(self):
        return self._name

    def is_dumb(self):
        return self._bDumb

    def is_disableable(self):
        return self._bDisableable

    def is_disabled(self):
        assert self.is_disableable()
        return self._disableType is not None

    def get_disable_type(self):
        assert self.is_disbled()
        return self._disableType

    def set_name(self):
        assert self._parent is not None
        # FIXME
        assert False

    def set_manufacture_info(self, vendor, model, block, serial):
        assert self._parent is not None
        # FIXME
        assert False

    def set_disableable(self, value):
        assert self._parent is not None
        # FIXME
        assert False

    def get_udev_match(self):
        assert self._parent is not None
        assert self._udevMatch is not None
        return self._udevMatch

    def get_udev_rule(self):
        assert self._parent is not None
        assert self._udevMatch is not None
        # FIXME

    def get_kernel_config(self, operation):
        assert self._parent is not None
        if operation == KernelConfigType.DISABLE:
            return None

    def get_kernel_cmdline_paramter(self, operation):
        assert self._parent is not None
        if operation == KernelCmdlineParameterType.BLACKLIST:
            return None
        else:
            assert False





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
