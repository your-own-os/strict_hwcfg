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

        # supplement name
        ret._name = machineInfoDict.get("PRETTY_HOSTNAME", None)

        # supplement machine_type
        machineType = MachineInfo.getChassisTypeFromMachineInfoDict(machineInfoDict)
        if machineType is None:
            ret._type = machineType

        # supplement extra record

        # supplement runtime devices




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
        return []

    def get_system_components(self, including_disabled=False):
        ret = []
        for c in self._components:
            if c.is_peripheral():
                continue
            if not including_disabled and c.is_disabled():
                continue
            ret.append(c)
        return ret

    def get_system_devices(self, including_disabled=False):
        ret = []
        for d in self._devices:
            if not including_disabled and d.is_disabled():
                continue
            ret.append(d)
        return ret

    def get_connectors(self, seat=None, including_disabled=False):
        assert seat is None

        ret = []
        for c in self.get_system_components(including_disabled=including_disabled):
            for d in c.get_devices():
                if not d.device_type.is_connector():
                    continue
                ret.append(d)
        for d in self.get_system_devices(including_disabled=including_disabled):
            if not d.device_type.is_connector():
                continue
            ret.append(d)
        return ret

    def get_peripherals(self, seat=None, including_disabled=False, including_removed=False):
        assert seat is None

        ret = []
        for c in self._components:
            if not c.is_peripheral():
                continue
            if not including_disabled and c.is_disabled():
                continue
            if not including_removed and c.is_removed():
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

    def add_removed_peripheral(self, component):
        pass

    def add_dumb_peripheral(self, component):
        pass

    def add_disabled_system_component(self, component):
        pass

    def add_dumb_system_component(self, component):
        pass

    def add_disabled_system_device(self, device):
        pass

    def add_dumb_system_device(self, component):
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
                elif line == "# peripheral":
                    section = "peripheral"            # peripheral section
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
                # FIXME
                continue

            if section == "peripheral":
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
        return self._disableType is not None

    def is_removed(self):
        return self._bRemoved

    def get_devices(self, include_disabled=False):
        assert self._udevMatch is not None
        return [d for d in self._devices if including_disabled or not d.is_disabled()]

    def get_disable_type(self):
        assert self._disableType is not None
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
        self._bDisableable = value

    def set_removable(self, value):
        assert self._parent is not None
        # FIXME
        self._bRemovable = value

    def set_peripheral(self, value):
        assert self._parent is not None
        # FIXME
        self._bPeripheral = value

    def add_disabled_device(self, device):
        assert self._parent is not None
        # FIXME

    def add_dumb_device(self, device):
        assert self._parent is not None
        # FIXME

    def get_udev_match(self):
        assert self._parent is not None
        assert self._udevMatch is not None
        return self._udevMatch

    def get_udev_rule(self):
        assert self._parent is not None
        assert self._udevMatch is not None
        buf += '%s, ENV{ID_COMPONENT_NAME}="%s"' % (self._udevMatch, self._name)
        if self._vendor is not None:
            buf += ', ENV{ID_COMPONENT_VENDOR}="%s"' % (self._vendor)
        if self._model is not None:
            buf += ', ENV{ID_COMPONENT_MODEL}="%s"' % (self._model)
        if self._bPeripheral:
            if not self._bRemovable:
                buf += ', TAG+="peripheral"'
            else:
                buf += ', TAG+="removable-peripheral"'
        return buf

    def get_kernel_config(self, operation):
        assert self._parent is not None
        if operation == KernelConfigType.DISABLE:
            return None

    def get_kernel_cmdline_paramter(self, operation):
        assert self._parent is not None
        assert self._udevMatch is not None
        if operation == KernelCmdlineParameterType.DISABLE:
            return None
        else:
            assert False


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
        return self._disableType is not None

    def get_disable_type(self):
        assert self._disableType is not None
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


class MachineId:

    @staticmethod
    def readMachineId():
        if os.path.exists("/etc/machine-id"):
            return pathlib.Path("/etc/machine-id").read_text().strip("\n")
        else:
            return None

    @staticmethod
    def generateMachineId():
        # FIXME: generate machine id by hardward information and random
        return "0" * 32

    @staticmethod
    def checkMachineId(machine_id):
        if machine_id is None:
            return False
        if len(machine_id) != 32:
            return False
        if any([c not in '0123456789abcdef' for c in machine_id]):
            return False
        return True

    @staticmethod
    def saveMachineId(machine_id):
        with open("/etc/machine-id.tmp", "w") as f:
            f.write(machine_id + "\n")
        os.rename('/etc/machine-id.tmp', '/etc/machine-id')


class MachineInfo:

    @staticmethod
    def readFromMachineInfo():
        ret = dict()
        if os.path.exists("/etc/machine-info"):
            with open("/etc/machine-info", "r") as f:
                for line in f.read().split("\n"):
                    if line.startswith("#"):
                        continue
                    m = re.fullmatch("(.*?)=(.*)", line)
                    if m is None:
                        continue
                    ret[m.group(1)] = m.group(2).strip("\"")
        return ret

    @staticmethod
    def saveToMachineInfo(key, value):
        assert key in ["CHASSIS", "PRETTY_HOSTNAME", "HARDWARE_VENDOR", "HARDWARE_MODEL"]

        with open('/etc/machine-info', 'r') as f:
            lines = f.readlines()

        bFound = False
        for i, line in enumerate(lines):
            if line.startswith(key + '='):
                lines[i] = key + '=' + value + '\n'
                bFound = True
                break
        if not bFound:
            lines.append(key + '=' + value + '\n')

        with open('/etc/machine-info.tmp', 'w') as f:
            f.writelines(lines)
        os.rename('/etc/machine-info.tmp', '/etc/machine-info')

    @staticmethod
    def checkMachineName(machine_name):
        if machine_name is None:
            return False
        return True

    @staticmethod
    def getChassisTypeFromMachineInfoDict(machineInfoDict):
        value = machineInfoDict.get("CHASSIS", None)
        if value is None:
            return None

        patternDict = {
            "computer": MachineType.COMPUTER,       # keys are regex patterns
            "laptop": MachineType.LAPTOP,
            "tablet": MachineType.TABLET,
            "handset": MachineType.HANDSET,
            "server": MachineType.SERVER,
            "vm": MachineType.VM,
            "container": MachineType.CONTAINER,
        }
        for pattern, chassisType in patternDict.items():
            if re.fullmatch(pattern, value):
                return chassisType
        return None

    @staticmethod
    def saveChassisTypeToConfig(chassis_type):
        _valueDict = {
            MachineType.COMPUTER: "computer",
            MachineType.LAPTOP: "laptop",
            MachineType.TABLET: "tablet",
            MachineType.HANDSET: "handset",
            MachineType.SERVER: "server",
            MachineType.VM: "vm",
        }

        with open('/etc/machine-info', 'r') as f:
            lines = f.readlines()

        bFound = False
        for i, line in enumerate(lines):
            if line.startswith('CHASSIS='):
                lines[i] = 'CHASSIS=' + _valueDict[chassis_type] + '\n'
                bFound = True
                break
        if not bFound:
            lines.append('CHASSIS=' + _valueDict[chassis_type] + '\n')

        with open('/etc/machine-info.tmp', 'w') as f:
            f.writelines(lines)
        os.rename('/etc/machine-info.tmp', '/etc/machine-info')


class ExtraComponentDeviceRecord:

    """Example:
    [
        {
            "type": 
            "udev_match":
        },
        {
            "type": 
        },
    ]
    """

    @staticmethod
    def read():
        fullfn = "/etc/udev/extra-component-device-record.json"
        if not os.path.exists(fullfn):
            return {}
        with open(fullfn) as f:
            return json.load(f)

    @staticmethod
    def write(data):
        fullfn = "/etc/udev/extra-component-device-record.json"
        os.makedirs(os.path.dirname(fullfn))
        with open(fullfn, "w") as f:
            return json.dump(data, f, indent=4)


class DumbComponentInfo:

    @staticmethod
    def read():
        fullfn = "/etc/udev/dumb-component.json"
        if not os.path.exists(fullfn):
            return {}
        with open(fullfn) as f:
            return json.load(f)

    @staticmethod
    def write(data):
        fullfn = "/etc/udev/dumb-component.json"
        os.makedirs(os.path.dirname(fullfn))
        with open(fullfn, "w") as f:
            return json.dump(data, f, indent=4)


class BlacklistedComponentAndDeviceInfo:

    @staticmethod
    def read():
        fullfn = "/etc/udev/blacklisted-component-device.json"
        if not os.path.exists(fullfn):
            return {}
        with open(fullfn) as f:
            return json.load(f)

    @staticmethod
    def write(data):
        fullfn = "/etc/udev/blacklisted-component-device.json"
        os.makedirs(os.path.dirname(fullfn))
        with open(fullfn, "w") as f:
            return json.dump(data, f, indent=4)


class MyUtil:

    @staticmethod
    def doNothing(msg):
        pass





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
