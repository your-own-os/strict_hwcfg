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
import copy
import json
import pathlib
import subprocess
import multiprocessing


class Handy:

    @staticmethod
    def udevDevMatchComponent(udevDevice, component):
        for k, v in component.get_udev_match():
            if k not in udevDevice:
                return False
            if udevDevice[k] != v:
                return False
        return True

    @staticmethod
    def findComponentFromComponentListByUdevDev(componentList, udevDevice):
        for c in componentList:
            if Handy.udevDevMatchComponent(udevDevice, c):
                return c
        return None

    @staticmethod
    def udevDevMatchDevice(udevDevice, device):
        for k, v in device.get_udev_match():
            if k not in udevDevice:
                return False
            if udevDevice[k] != v:
                return False
        return True

    @staticmethod
    def findDeviceFromDeviceListByUdevDev(deviceList, udevDevice):
        for c in deviceList:
            if Handy.udevDevMatchDevice(udevDevice, c):
                return c
        return None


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


class DumbComponentDeviceInfo:

    """
    Example:
    [
        {
            "class": "component",
            "component_type": "fan",
            "name": "The big fan on desk",
            "is_peripheral": true,
        },
        {
            "class": "device",
            "device_type": "pump",
            "name": "Main pump",
        },
        {
            "class": "component.device",
            "device_type": "pump",
        },
    ]
    """

    _FULLFN = "/etc/udev/supplimentary-component-device-info.json"

    @classmethod
    def read(cls):
        # load data
        if os.path.exists(cls._FULLFN):
            with open(cls._FULLFN) as f:
                ret = json.load(f)
        else:
            ret = []

        # check data
        for item in ret:
            if "class" not in item:
                raise ConfigError("invalid item found in %s" % (cls._FULLFN))

            if item["class"] == "component":
                try:
                    item["component_type"] = ComponentType(item["component_type"])
                    if "vendor" not in item:
                        item["vendor"] = None
                    if "model" not in item:
                        item["model"] = None
                    if "block" not in item:
                        item["block"] = None
                    if "serial" not in item:
                        item["serial"] = None
                except ValueError:
                    raise ConfigError("invalid item found in %s" % (cls._FULLFN))
            elif item["class"] in ["device", "component.device"]:
                try:
                    item["device_type"] = ComponentType(item["devie_type"])
                    if "vendor" not in item:
                        item["vendor"] = None
                    if "model" not in item:
                        item["model"] = None
                    if "block" not in item:
                        item["block"] = None
                except ValueError:
                    raise ConfigError("invalid item found in %s" % (cls._FULLFN))

            if item["vendor"] is None:
                if item["model"] is not None or item["block"] is not None
                    raise ConfigError("invalid item found in %s" % (cls._FULLFN))
            elif item["model"] is None:
                if item["block"] is not None:
                    raise ConfigError("invalid item found in %s" % (cls._FULLFN))

            if "is_peripheral" not in item:
                item["is_peripheral"] = False

            if "name" not in item:
                item["name"] = None

        return ret

    @classmethod
    def write(data):
        os.makedirs(os.path.dirname(cls._FULLFN))
        with open(cls._FULLFN, "w") as f:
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



class SeatHandy:

    MONITOR_LAYOUT_TYPE_HEADLESS = "headless"
    MONITOR_LAYOUT_TYPE_SINGLE_MONITOR = "single-monitor"

    @classmethod
    def readSeatCfg(cls):
        cfgFile = "/etc/seat.cfg"

        cfgDict = dict()
        if not os.path.exists(cfgFile):
            cfgDict["seat-main"] = {
                "monitor-layout": {
                    "type": cls.MONITOR_LAYOUT_TYPE_SINGLE_MONITOR,
                },
                "peripheral-interface-wildcards": [
                    "*",
                ],
                "peripheral-device-wildcards": [
                    "*",
                ],
            }
        else:
            with open(cfgFile) as f:
                cfgDict = json.load(f)

        # FIXME: should check and raise ConfigError
        pass

        return cfgDict

    @classmethod
    def generateUdevRules(cls, cfgDict):
        assert "seat-main" in cfgDict                       # FIXME

        ret = dict()
        ret["72-seat-main.rules"] = cls._template.relpace("@@SEAT_NAME@@", "seat-main").strip("\n") + "\n"
        return ret

    _template = """
# generated by strict_hwcfg

TAG=="seat", ENV{ID_SEAT}="@@SEAT_NAME@@"
"""



class Util:

    _dmiDecodeCache = dict()

    @classmethod
    def dmiDecodeWithCache(cls, key):
        if key in cls._dmiDecodeCache:
            return cls._dmiDecodeCache[key]

        ret = subprocess.check_output(["dmidecode", "-s", key], universal_newlines=True)
        cls._dmiDecodeCache[key] = ret
        return ret


class _UtilHwDict:

    @staticmethod
    def get(hwSpec):
        if hwSpec is not None:
            ret = copy.deepcopy(hwSpec)
        else:
            ret = dict()

        _UtilHwDict._getCpuInfo(ret)
        _UtilHwDict._getMemInfo(ret)
        _UtilHwDict._getSensorInfo(ret)
        return ret

    @staticmethod
    def _getCpuInfo(ret):
        buf = pathlib.Path("/proc/cpuinfo").read_text()

        ret["cpu"] = dict()

        ret["cpu"]["vendor"] = "Unknown"
        if True:
            m = re.search(r'vendor_id\s*:\s*(\S+)', buf, re.M)
            if m is not None:
                if m.group(1) == "GenuineIntel":
                    ret["cpu"]["vendor"] = "Intel"
                if m.group(1) == "AuthenticAMD":
                    ret["cpu"]["vendor"] = "AMD"

        ret["cpu"]["model"] = "Unknown"
        if True:
            m = re.search(r'model name\s*:\s*(.*)', buf, re.M)
            if m is not None:
                # intel models
                if "i7-4600U" in m.group(1):
                    ret["cpu"]["model"] = "i7-4600U"

                # amd models
                if "Ryzen Threadripper 1920X" in m.group(1):
                    ret["cpu"]["model"] = "Ryzen Threadripper 1920X"
                if "Ryzen Threadripper 2990WX" in m.group(1):
                    ret["cpu"]["model"] = "Ryzen Threadripper 2990WX"

        ret["cpu"]["cores"] = multiprocessing.cpu_count()

    @staticmethod
    def _getMemInfo(ret):
        ret["memory"] = {
            "size": Util.getPhysicalMemorySize(),         # memory size in GiB
        }

    @staticmethod
    def _getSensorInfo(ret):
        ret["sensor"] = dict()


class DevHwCfgDb:

    @staticmethod
    def getDevHwCfg(vendorId, deviceId):
        ret = DevHwCfgDb._doGetDrm(vendorId, deviceId)
        if ret is not None:
            return ret

        return None

    @staticmethod
    def _doGetDrm(vendorId, deviceId):
        # returns: {
        #     "mem": 8,           # unit: GB
        #     "fp64": 760,        # unit: gflops
        #     "fp32": 13200,      # unit: gflops
        #     "fp16": 24500,      # unit: gflops
        # }

        if vendorId == 0x1002 and deviceId == 0x66af:
            # AMD Radeon VII, https://www.amd.com/en/products/graphics/amd-radeon-vii
            return {
                "mem": 16 * 1024 * 1024 * 1024,                # 16GiB
                "fp64": int(3.46 * 1024),                      # 3.46 TFLOPs
                "fp32": int(13.8 * 1024),                      # 13.8 TFLOPs
                "fp16": int(27.7 * 1024),                      # 27.7 TFLOPs
            }

        # unknown device
        return None










# class _PcDiy:

#     def info(self):
#         _tmpHwSpec = {
#             "fan": {
#                 "only-fan": {
#                     "model": "Embedded",
#                     "power": "strong",
#                 },
#             },
#         }

#         ret = ChassisPcAssembled()
#         ret.arch = "amd64"
#         ret.hwDict = _UtilHwDict.get(_tmpHwSpec)
#         ret.chassis_type = Chassis.COMPUTER              # FIXME
#         ret.kernelCfgRules = _Util.kernelCfgRules()
#         ret.useFlags = self._useFlags()
#         ret.grubExtraWaitTime = 0
#         return ret

#     def _useFlags(self):
#         ret = _Util.getUseFlags("amd64")
#         ret.update(_Util.getUseFlags2())
#         return ret

#     def getCase(self, lastUpdateTimeToBeUpdated):
#         return _Util.readHwCfgFile("CASE", lastUpdateTimeToBeUpdated)

#     def getPower(self, lastUpdateTimeToBeUpdated):
#         return _Util.readHwCfgFile("POWER", lastUpdateTimeToBeUpdated)

#     def getMobo(self, lastUpdateTimeToBeUpdated):
#         return None

#     def getCpu(self, lastUpdateTimeToBeUpdated):
#         buf = ""
#         with open("/proc/cpuinfo", "r") as f:
#             buf = f.read()
#         m = re.search("^model name *: (.*)$", buf, re.M)
#         if m is not None:
#             return [m.group(1)]
#         return _Util.readHwCfgFile("CPU", lastUpdateTimeToBeUpdated)

