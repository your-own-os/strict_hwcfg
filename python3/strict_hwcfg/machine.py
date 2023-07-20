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
import re
import abc
import enum
from .common import Util
from .common import ConfigError
from .vendor import Vendor, VendorUtil


def get_machine():
    # use vendor and model in /etc/machine-info
    vendor = None
    model = None
    if True:
        machineInfoDict = MachineUtil.readFromMachineInfo()
        vendor = machineInfoDict.get("HARDWARE_VENDOR", None)
        model = machineInfoDict.get("HARDWARE_MODEL", None)
        if vendor is not None and model is None:
            raise ConfigError("HARDWARE_VENDOR property is present but HARDWARE_MODEL property is missing in /etc/machine-info")
        if vendor is None and model is not None:
            raise ConfigError("HARDWARE_MODEL property is present but HARDWARE_VENDOR property is missing in /etc/machine-info")

    # use udev to recognize vendor and model (duplicate with /etc/machine-info?)
    if vendor is None:
        pass

    # use machine_detect() to get vendor and model
    for vendorModName in VendorUtil.getVendorModuleNames():
        vendorPluginObj = VendorUtil.getVendorModule(vendorModName)
        if vendor is not None:
            if vendorPluginObj.get_id() != vendor:
                continue
            return BrandedMachine(vendorPluginObj, model, None, None, machineInfoDict)
        else:
            ret = vendorPluginObj.machine_detect()
            if ret is not None:
                return BrandedMachine(vendorPluginObj, *ret, machineInfoDict)
    if vendor is not None:
        raise ConfigError("HARDWARE_VENDOR property value in /etc/machine-info is not supported")

    return AssembledMachine(machineInfoDict)


class ChassisType(enum.Enum):

    COMPUTER = enum.auto()
    LAPTOP = enum.auto()
    TABLET = enum.auto()
    HANDSET = enum.auto()
    SERVER = enum.auto()
    VM = enum.auto()
    CONTAINER = enum.auto()


class Machine(abc.ABC):

    def __init__(self, machineId, machineName, chassisType):
        self._machineId = machineId
        self._machineName = machineName
        self._chassisType = chassisType

    @property
    def machine_id(self):
        return self._machineId

    @property
    def machine_name(self):
        return self._machineName

    @property
    def chassis_type(self):
        return self._chassisType

    def get_system_devices(self):
        pass

    def get_peripheral_interfaces(self):
        pass

    def get_peripheral_devices(self, including_offline=False):
        pass

    def get_monitor_layout(self):
        pass

    def get_loudspeaker_layout(self):
        pass

    # FIXME?
    def get_device_tree(self):
        pass

    def set_machine_id(self, machine_id):
        assert MachineUtil.checkMachineId(machine_id)

        if machine_id == self._machineId:
            return

        self._machineId = machine_id
        MachineUtil.saveMachineId(machine_id)

    def set_machine_name(self, machine_name):
        assert MachineUtil.checkMachineName(machine_name)

        if machine_name == self._machineName:
            return

        self._machineName = machine_name
        MachineUtil.saveToMachineInfo("PRETTY_HOSTNAME", machine_name)

    def set_chassis_type(self, chassis_type):
        assert isinstance(chassis_type, ChassisType)

        if chassis_type == self._chassisType:
            return

        self._chassisType = chassis_type
        MachineUtil.saveChassisTypeToConfig(chassis_type)

    def check(self, auto_fix=False, error_callback=None):
        _errCb = error_callback if error_callback is not None else MachineUtil.doNothing

        if self._machineId is None:
            if auto_fix:
                self.set_machine_id(MachineUtil.generateMachineId())
            else:
                _errCb("No machine id configured.")
        if self._machineName is None:
            _errCb("No machine name configured.")
        if self._chassisType is None:
            _errCb("No chassis type configured.")


class BrandedMachine(Machine):

    def __init__(self, vendorPluginObj, model, block, serialNumber, machineInfoDict):
        machineId = MachineUtil.readMachineId()

        machineName = machineInfoDict.get("PRETTY_HOSTNAME", None)

        chassisType = MachineUtil.getChassisTypeFromMachineInfoDict(machineInfoDict)
        if chassisType is None:
            chassisType = vendorPluginObj.machine_get_chassis_type(model, block)

        super().__init__(machineId, machineName, chassisType)

        self._vendorPluginObj = vendorPluginObj
        self._model = model
        self._block = block                     # can be None
        self._serialNumber = serialNumber       # can be None

    @property
    def vendor(self):
        return Vendor(self._vendorPluginObj)

    @property
    def model(self):
        return self._model

    @property
    def block(self):
        # block are sub-model that are not known to ordinal customers, it's optional
        return self._block

    @property
    def serial_number(self):
        return self._serialNumber

    def get_device_tree_spec(self):
        return self._vendorPluginObj.machine_get_spec(self._model, self._blocks)

    def get_change_list(self):
        assert False

    def check(self, auto_fix=False, error_callback=None):
        super().check(auto_fix, error_callback)

        _errCb = error_callback if error_callback is not None else MachineUtil.doNothing

        # check udev vendor and model
        pass


class AssembledMachine(Machine):

    def __init__(self, machineInfoDict):
        machineId = MachineUtil.readMachineId()

        machineName = machineInfoDict.get("PRETTY_HOSTNAME", None)

        if "HARDWARE_VENDOR" in machineInfoDict:
            raise ConfigError("HARDWARE_VENDOR property should not exist in /etc/machine-info for assembled machine")
        if "HARDWARE_MODEL" in machineInfoDict:
            raise ConfigError("HARDWARE_MODEL property should not exist in /etc/machine-info for assembled machine")

        chassisType = MachineUtil.getChassisTypeFromMachineInfoDict(machineInfoDict)

        super().__init__(machineId, machineName, chassisType)


class MachineUtil:

    @staticmethod
    def doNothing(msg):
        pass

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
            "computer": ChassisType.COMPUTER,       # keys are regex patterns
            "laptop": ChassisType.LAPTOP,
            "tablet": ChassisType.TABLET,
            "handset": ChassisType.HANDSET,
            "server": ChassisType.SERVER,
            "vm": ChassisType.VM,
            "container": ChassisType.CONTAINER,
        }
        for pattern, chassisType in patternDict.items():
            if re.fullmatch(pattern, value):
                return chassisType
        return None

    @staticmethod
    def saveChassisTypeToConfig(chassis_type):
        _valueDict = {
            ChassisType.COMPUTER: "computer",
            ChassisType.LAPTOP: "laptop",
            ChassisType.TABLET: "tablet",
            ChassisType.HANDSET: "handset",
            ChassisType.SERVER: "server",
            ChassisType.VM: "vm",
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


# fpemud-os: kill CONFIG_VT, use seat-main instead of seat0

TAG=="seat", ENV{ID_SEAT}="seat-main"
