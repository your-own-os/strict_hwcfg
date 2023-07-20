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
import pyudev
import pathlib
from .common import ConfigError
from .vendor import Vendor, VendorUtil
from .device import Peripheral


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


class Component:

    def __init__(self, vendorPlugin, model, block, serialNumber):
        super().__init__()

        self._vendorPlugin = vendorPlugin
        self._model = model
        self._block = block                     # can be None
        self._serialNumber = serialNumber       # can be None

    @property
    def name(self):
        pass

    @property
    def vendor(self):
        return self._vendorPlugin.get_id()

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

    def get_interfaces(self):
        pass

    def get_interface_name(self):
        pass

    def set_name(self, name):
        pass

    def set_name_for_interface(self):
        pass


class Peripheral:

    def __init__(self, parent, name, vendor, model, block, serialNumber, bRemovable):
        self._parent = parent

        self._name = None
        self._vendor = None
        self._model = None
        self._block = None
        self._serialNumber = None
        self._bRemovable = None

    @property
    def name(self):
        return self._name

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
    def serial_number(self):
        return self._serialNumber

    def is_removable(self):
        return self._bRemovable

    def is_online(self):
        tlist = self._parent._context.list_devices(tag="seat", ID_PERIPHERAL_NAME=self._name)
        if len(tlist) == 0:
            return False
        elif len(tlist) == 1:
            return True
        else:
            assert False
    
    def get_device(self):
        pass


class Machine:

    @staticmethod
    def get():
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
                return Machine(vendorPluginObj, model, None, None, machineInfoDict)
            else:
                ret = vendorPluginObj.machine_detect()
                if ret is not None:
                    return Machine(vendorPluginObj, *ret, machineInfoDict)
        if vendor is not None:
            raise ConfigError("HARDWARE_VENDOR property value in /etc/machine-info is not supported")

        return Machine(VendorUtil.getNullVendorModule(), None, None, None, machineInfoDict)

    def __init__(self, vendorPluginObj, model, block, serialNumber, machineInfoDict):
        self._vendorPluginObj = vendorPluginObj
        self._context = pyudev.Context()

        self._machineId = MachineUtil.readMachineId()

        self._machineName = machineInfoDict.get("PRETTY_HOSTNAME", None)

        self._model = model                     # can be None
        self._block = block                     # can be None
        self._serialNumber = serialNumber       # can be None

        self._chassisType = MachineUtil.getChassisTypeFromMachineInfoDict(machineInfoDict)
        if self._chassisType is None:
            self._chassisType = vendorPluginObj.machine_get_chassis_type(model, block)

        self._peripheralDict = self._readRuleFile()

    @property
    def machine_id(self):
        return self._machineId

    @property
    def machine_name(self):
        return self._machineName

    @property
    def vendor(self):
        return self._vendorPluginObj.get_id()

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

    @property
    def chassis_type(self):
        return self._chassisType

    def get_peripherals(self):
        return self._peripheralDict.values()

    def get_system_devices(self):
        pass

    def get_peripheral_interfaces(self):
        pass

    def get_peripheral_devices(self):
        pass

    def get_monitor_layout(self):
        pass

    def get_loudspeaker_layout(self):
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

    def add_peripheral(self, peripheral_name, match_pattern, removable=True):
        for pObj in self._peripheralDict.values():
            assert pObj.peripheral_name != peripheral_name

        self._peripheralDict[match_pattern] = Peripheral(peripheral_name, None, None, None, None, removable)
        self._writeRuleFile()

    def remove_peripheral(self, peripheral_name):
        for m, pObj in self._peripheralDict.items():
            if pObj.peripheral_name == peripheral_name:
                del self._peripheralDict[m]
                return
        assert False

    def check(self, auto_fix=False, error_callback=None):
        _errCb = error_callback if error_callback is not None else MachineUtil.doNothing

        if self._machineId is None:
            if auto_fix:
                self.set_machine_id(MachineUtil.generateMachineId())
            else:
                _errCb("No machine id configured.")

        if self._machineName is None:
            _errCb("No machine name configured.")

        if self._vendorPluginObj.get_id() == "vendor_null":
            machineInfoDict = MachineUtil.readFromMachineInfo()
            if "HARDWARE_VENDOR" in machineInfoDict:
                _errCb("HARDWARE_VENDOR property should not exist in /etc/machine-info for assembled machine.")
            if "HARDWARE_MODEL" in machineInfoDict:
                _errCb("HARDWARE_MODEL property should not exist in /etc/machine-info for assembled machine.")
        else:
            # FIXME: check udev vendor and model
            pass

        if self._chassisType is None:
            _errCb("No chassis type configured.")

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
                    _errCb("Invalid content for %s." % (fullfn))

    def _readRuleFile(self):
        fullfn = "/etc/udev/rules.d/72-seat-main.rules"

        retPeripheralDict = dict()

        section = None
        preEnd = False
        for line in pathlib.Path(fullfn).read_text().split("\n"):
            if section is None:
                if line == "# seat":
                    section = "seat"            # seat section
                elif line == "# peripheral":
                    section = "peripheral"      # peripheral section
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

            if section == "peripheral":
                m = re.search(r'(.*), ENV\{ID_PERIPHERAL_NAME\}="(.*?)"', line)
                if m is None:
                    continue
                pMatch = m.group(1)
                pName = m.group(2)

                m = re.search(r'ENV\{ID_PERIPHERAL_VENDOR\}="(.*?)"', line)
                if m is None:
                    pVendor = None
                else:
                    pVendor = m.group(1)

                m = re.search(r'ENV\{ID_PERIPHERAL_MODEL\}="(.*?)"', line)
                if m is None:
                    pModel = None
                else:
                    pModel = m.group(1)

                m = re.search(r'ENV\{ID_PERIPHERAL_REMOVEABLE\}=([0-9]+)', line)
                if m is None:
                    pRemovable = True
                else:
                    if m.group(1) == "1":
                        pRemovable = True
                    elif m.group(1) == "0":
                        pRemovable = False
                    else:
                        raise ConfigError("invalid content in %s" % (fullfn))

                retPeripheralDict[pMatch] = Peripheral(self, pName, pVendor, pModel, None, None, pRemovable)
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
            buf += "# peripheral\n"
            for m, pObj in self._peripheralDict.items():
                buf += '%s, ENV{ID_PERIPHERAL_NAME}="%s"' % (m, pObj.peripheral_name)
                if pObj.vendor is not None:
                    buf += ', ENV{ID_PERIPHERAL_VENDOR}="%s"' % (pObj.vendor)
                if pObj.model is not None:
                    buf += ', ENV{ID_PERIPHERAL_MODEL}="%s"' % (pObj.model)
                if not pObj.is_removable():
                    buf += ', ENV{ID_PERIPHERAL_REMOVEABLE}=0'
                buf += "\n"
            buf += "\n"
            buf += "\n"

        return (fullfn, buf)

    def _writeRuleFile(self):
        fullfn, buf = self._generateRuleFile()
        with open(fullfn, "w") as f:
            f.write(buf)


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
