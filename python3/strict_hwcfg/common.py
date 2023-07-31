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
import functools
import subprocess
import multiprocessing


class Handy:

    @functools.cache
    @staticmethod
    def getVendorNames():
        selfDir = os.path.dirname(os.path.realpath(__file__))
        ret = []
        for fn in os.listdir(selfDir):
            if fn.startswith("vendor_"):
                ret.append(fn.replace("vendor_"))
        return sorted(ret)

    @functools.cache
    @staticmethod
    def getVendorModuleNames():
        selfDir = os.path.dirname(os.path.realpath(__file__))
        ret = []
        for fn in os.listdir(selfDir):
            if fn.startswith("vendor_"):
                ret.append(fn)
        return sorted(ret)

    @staticmethod
    def getVendorModule(vendorName):
        try:
            exec("from . import vendor_%s" % vendorName)
            return eval("vendor_%s.VendorPluginImpl" % vendorName)
        except ModuleNotFoundError:
            assert False

    @staticmethod
    def doNothing(msg):
        pass

    @staticmethod
    def matchUdevDevAndComponent(udevDevice, component):
        for k, v in component.get_udev_match():
            if k not in udevDevice:
                return False
            if udevDevice[k] != v:
                return False
        return True

    @staticmethod
    def matchUdevDevAndDevice(udevDevice, device):
        for k, v in device.get_udev_match():
            if k not in udevDevice:
                return False
            if udevDevice[k] != v:
                return False
        return True

    @staticmethod
    def findComponentFromComponentListByUdevDev(componentList, udevDev):
        for c in componentList:
            if Handy.matchUdevDevAndComponent(udevDev, c):
                return c
        return None

    @staticmethod
    def findComponentFromComponentListByUdevMatch(componentList, udevMatch):
        ret = None
        for c in componentList:
            if c.get_udev_match() == udevMatch:
                assert ret is None
                ret = c
        return ret

    @staticmethod
    def findDeviceFromDeviceListByUdevDev(deviceList, udevDev):
        for d in deviceList:
            if Handy.matchUdevDevAndDevice(udevDev, d):
                return d
        return None

    @staticmethod
    def findDeviceFromDeviceListByUdevMatch(deviceList, udevMatch):
        ret = None
        for d in deviceList:
            if d.get_udev_match() == udevMatch:
                assert ret is None
                ret = d
        return ret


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


class SeatUdevRule:

    @classmethod
    def readRuleFileAndUpdateComponentsAndDevices(cls, seatName, components, devices):
        assert seatName == "seat-main"

        fullfn = cls._fullfn(seatName)

        retPeripheralDict = dict()

        section = None
        preEnd = False
        for line in pathlib.Path(fullfn).read_text().split("\n"):
            if section is None:
                if line == "# seat":
                    section = "seat"                  # seat section
                elif line == "# component":
                    section = "component"             # component section
                elif line == "# device":
                    section = "device"                # device section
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
                if "ENV{ID_COMPONENT_" in line:
                    udevMatch = Util.udevRuleGetMatchPart(line)
                    if Handy.findComponentFromComponentListByUdevMatch(udevMatch) is None:                   # don't update a exist component, should use runtime udev info
                        obj = None

                        m = re.search(r'ENV\{ID_COMPONENT_VENDOR\}="(.*?)", ENV\{ID_COMPONENT_MODEL\}="(.*?)"', line)
                        if m is not None:
                            obj = VendorUtil.getVendorModule(m.group(1)).component_get(m.group(2), None)
                            line = line.replace(m.group(0), "")
                        else:
                            m = re.search(r'ENV\{ID_COMPONENT_TYPE\}="(.*?)"', line)
                            if m is not None:
                                obj = Component(component_type=ComponentType(m.group(1)), udev_match=udevMatch)
                                line = line.replace(m.group(0), "")
                            else:
                                raise ConfigError("invalid content in %s" % (fullfn))

                        m = re.search(r'ENV\{ID_COMPONENT_NAME\}="(.*?)"', line)
                        if m is not None:
                            obj._setName(m.group(1))
                            line = line.replace(m.group(0), "")

                        m = re.search(r'ENV\{ID_COMPONENT_DISABLEABLE\}=(1|0)', line)
                        if m is not None:
                            if m.group(1) == "1":
                                obj._setDisableable(True)
                            elif m.group(1) == "0":
                                obj._setDisableable(False)
                            else:
                                assert False
                            line = line.replace(m.group(0), "")

                        m = re.search(r'ENV\{ID_COMPONENT_REMOVABLE\}=(1|0)', line)
                        if m is not None:
                            if m.group(1) == "1":
                                obj._setRemovable(True)
                            elif m.group(1) == "0":
                                obj._setRemovable(False)
                            else:
                                assert False
                            line = line.replace(m.group(0), "")

                        m = re.search(r'ENV\{ID_COMPONENT_PERIPHERAL\}=(1|0)', line)
                        if m is not None:
                            if m.group(1) == "1":
                                obj._setPeripheral(True)
                            elif m.group(1) == "0":
                                obj._setPeripheral(False)
                            else:
                                assert False
                            line = line.replace(m.group(0), "")

                        # no redundant should exist
                        if "ENV{ID_COMPONENT_" in line:
                            raise ConfigError("invalid content in %s" % (fullfn))

                        components.append(obj)

                continue

            if section == "device":
                # FIXME
                continue

    @classmethod
    def generateRuleFile(cls, seatName, components, devices):
        assert seatName == "seat-main"

        fullfn = cls._fullfn(seatName)

        buf = ""
        if True:
            buf += "# seat\n"
            buf += 'TAG=="seat", ENV{ID_SEAT}="%s"\n' % (seatName)
            buf += "\n"
            buf += "\n"

        if True:
            buf += "# component\n"
            for obj in components:
                buf += obj.get_udev_rule() + "\n"
            buf += "\n"
            buf += "\n"

        if True:
            buf += "# device\n"
            # FIXME
            buf += "\n"
            buf += "\n"

        return (fullfn, buf)

    @classmethod
    def writeRuleFile(cls, seatName, components, devices):
        fullfn, buf = cls.generateRuleFile(seatName, components, devices)
        with open(fullfn, "w") as f:
            f.write(buf)

    @staticmethod
    def _fullfn(seatName):
        return "/etc/udev/rules.d/72-%s.rules" % (seatName)


class DumbComponentDevice:

    """
    Example:
    [
        {
            "class": "component",
            "component_type": "fan",
            "name": "The big fan on desk",
            "is_peripheral": true,
            "seat": "seat1",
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

    _FULLFN = "/etc/udev/dumb-component-device.json"

    @classmethod
    def read(cls):
        # load data
        if os.path.exists(cls._FULLFN):
            with open(cls._FULLFN) as f:
                ret = json.load(f)
        else:
            ret = []

        # convert data
        for item in ret:
            if "class" not in item:
                raise ConfigError("invalid item found in %s" % (cls._FULLFN))

            if item["class"] == "component":
                try:
                    item["component_type"] = ComponentType(item["component_type"])
                except ValueError:
                    raise ConfigError("invalid item found in %s" % (cls._FULLFN))
            elif item["class"] in ["device", "component.device"]:
                try:
                    item["device_type"] = DeviceType(item["devie_type"])
                except ValueError:
                    raise ConfigError("invalid item found in %s" % (cls._FULLFN))

        return ret

    @classmethod
    def write(components, devices):
        data = []

        # components
        for c in components:
            if c.is_dumb():
                item = {
                    "class": "component",
                    "component_type": c.component_type.value,
                }
                if c.name is not None:
                    item["name"] = c.name
                if c.is_peripheral():
                    item["is_peripheral"] = True
                data.append(item)

        # devices
        pass                # FIXME

        # save to file
        os.makedirs(os.path.dirname(cls._FULLFN))
        with open(cls._FULLFN, "w") as f:
            return json.dump(data, f, indent=4)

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

    @staticmethod
    def udevRuleGetMatchPart(udevRule):
        # FIXME
        assert False
        return None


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

