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
import json
import pyudev
import pathlib
from .const import MachineType, Machine, Component, Device
from .common import ConfigError
from .vendor import VendorUtil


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


def get_machine():
    machineInfoDict = MachineInfo.readFromMachineInfo()

    machineId = MachineId.readMachineId()

    machineName = machineInfoDict.get("PRETTY_HOSTNAME", None)

    # use vendor and model in /etc/machine-info (which is a part of systemd-hostnamed)
    vendor = None
    model = None
    block = None
    if True:
        vendor = machineInfoDict.get("HARDWARE_VENDOR", None)
        model = machineInfoDict.get("HARDWARE_MODEL", None)
        if vendor is not None and model is None:
            raise ConfigError("HARDWARE_VENDOR property is present but HARDWARE_MODEL property is missing in /etc/machine-info")
        if vendor is None and model is not None:
            raise ConfigError("HARDWARE_MODEL property is present but HARDWARE_VENDOR property is missing in /etc/machine-info")

    # use udev to recognize vendor and model
    if vendor is None:
        ret = udevContext.list_devices(path="/devices/virtual/dmi/id")
        if len(ret) > 0:
            assert len(ret) == 1
            ret = ret[0]
            vendor = ret.properties("ID_VENDOR")
            model = ret.properties("ID_MODEL")

    # use machine_detect() to get vendor and model
    for vendorModName in VendorUtil.getVendorModuleNames():
        vendorPluginObj = VendorUtil.getVendorModule(vendorModName)
        if vendor is not None:
            if vendorPluginObj.get_id() != vendor:
                continue
            return Machine(vendorPluginObj, model, None, None, udevContext, machineInfoDict)
        else:
            ret = vendorPluginObj.machine_detect()
            if ret is not None:
                return Machine(vendorPluginObj, *ret, udevContext, machineInfoDict)
    if vendor is not None:
        raise ConfigError("HARDWARE_VENDOR property value in /etc/machine-info is not supported")

    return Machine(None, None, None, None, udevContext, machineInfoDict)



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
