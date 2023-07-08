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
import glob
import copy
import pathlib
import multiprocessing
from collections import OrderedDict
from fm_util import FmUtil
from fm_param import FmConst


class MachineUsage:

    OFFICE = 1
    DEVELOPMENT = 2
    ROUTER = 3
    GAMING = 4

    MINING_BITCOIN = 5
    MINING_ETH = 6
    MINING_XMR = 7
    DATABASE_SERVICE_MARIADB = 8
    DATABASE_SERVICE_MONGODB = 9


class Chassis:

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

    TYPE_WORKSTATION = 1
    TYPE_LAPTOP = 2
    TYPE_TABLET = 3
    TYPE_HANDSET = 4
    TYPE_HEADLESS = 5

    @classmethod
    def detect(cls):
        assert False

    def __init__(self):
        # deprecated
        self._chassisType = None              # chassis type
        self.arch = None                      # str
        self.hwDict = None                    # dict
        self.kernelCfgRules = None            # ordered-dict(section-name,section-content)
        self.useFlags = None                  # ordered-dict(section-name,section-content)
        self.grubExtraWaitTime = None         # int

    @property
    def chassis_type(self):
        return self._chassisType




class HwCfgPcBranded(Chassis):

    def __init__(self):
        super().__init__()

        self.vendor = None
        self.model = None
        self.serialNumber = None
        self.hwSpec = None                    # dict
        self.changeList = []


class HwCfgPcAssembled(Chassis):

    def __init__(self):
        super().__init__()

        self.hwInfoFile = None
        self.lastUpdateTime = None


class FmMachineInfoGetter:

    def __init__(self, param):
        self._param = param
        self._obj = None

    def hwInfo(self):
        ret = None

        if ret is None:
            ret = _PcHp().info()
        if ret is None:
            ret = _PcAsus().info()
        if ret is None:
            ret = _PcAliyun().info()
        if ret is None:
            ret = _PcDiy().info()
        if ret is None:
            return ret

        r = FmUtil.getMachineInfoWithCache("CHASSIS")
        if r is not None:
            if r == "computer":
                ret.chassis_type = Chassis.COMPUTER
            elif r == "laptop":
                ret.chassis_type = Chassis.LAPTOP
            elif r == "tablet":
                ret.chassis_type = Chassis.TABLET
            elif r == "handset":
                ret.chassis_type = Chassis.HANDSET
            elif r == "headless":
                ret.chassis_type = Chassis.HEADLESS
            else:
                assert False

        return ret

    def machineUsage(self):
        pass


class _PcAliyun:

    _MODELS = [
        "ecs.t1.small",
    ]

    def info(self):
        self.manu = FmUtil.dmiDecodeWithCache("system-manufacturer")
        if self.manu != "Alibaba Cloud":
            return None
        assert FmUtil.dmiDecodeWithCache("system-product-name") == "Alibaba Cloud ECS"

        self.sn = FmUtil.dmiDecodeWithCache("system-serial-number")

        self.model = FmUtil.getMachineInfoWithCache("ALIYUN-HWNAME")
        assert self.model in self._MODELS

        ret = HwCfgPcBranded()
        ret.vendor = "ALIYUN"
        ret.model = self.model
        ret.hwSpec = self._hwSpec()
        ret.serialNumber = self.sn
        ret.arch = "amd64"
        ret.chassis_type = Chassis.COMPUTER
        ret.hwDict = self._hwDict(ret.hwSpec)
        ret.changeList = self._changeList(ret.hwSpec, ret.hwDict)
        ret.kernelCfgRules = self._kernelCfgRules()
        ret.useFlags = self._useFlags()
        ret.grubExtraWaitTime = 20
        return ret

    def _hwSpec(self):
        ret = {
        }

        if self.model == "ecs.t1.small":
            return ret
        assert False

    def _hwDict(self, hwSpec):
        ret = _UtilHwDict.get(hwSpec)
        if "sensor" in ret:
            del ret["sensor"]

        return ret

    def _changeList(self, origHwDict, hwDict):
        return []

    def _kernelCfgRules(self):
        ret = _Util.kernelCfgRules()
        ret = _Util.kernelCfgRulesNoPowerSave(ret)
        if self.model == "ecs.t1.small":
            return ret
        assert False

    def _useFlags(self):
        ret = _Util.getUseFlags("amd64")
        ret.update(_Util.getUseFlags3())
        return ret


class _PcAsus:

    def info(self):
        manuStrList = [
            "ASUSTeK COMPUTER INC.",
        ]

        self.manu = FmUtil.dmiDecodeWithCache("system-manufacturer")
        if self.manu not in manuStrList:
            return None

        self.model = FmUtil.dmiDecodeWithCache("system-product-name")
        self.sn = FmUtil.dmiDecodeWithCache("system-serial-number")

        ret = HwCfgPcBranded()
        ret.vendor = "ASUS"
        ret.model = self.model
        ret.hwSpec = self._hwSpec()
        ret.serialNumber = self.sn
        ret.arch = "amd64"
        ret.chassis_type = self._chassisType()
        ret.hwDict = _UtilHwDict.get(ret.hwSpec)
        ret.changeList = self._changeList(ret.hwSpec, ret.hwDict)
        ret.kernelCfgRules = self._kernelCfgRules()
        ret.useFlags = self._useFlags()
        ret.grubExtraWaitTime = 0
        return ret

    def _hwSpec(self):
        ret = {
        }

        if self.model == "T300CHI":
            return ret
        assert False

    def _chassisType(self):
        if self.model == "T300CHI":
            return Chassis.TABLET
        assert False

    def _changeList(self, origHwDict, hwDict):
        return []

    def _kernelCfgRules(self):
        ret = _Util.kernelCfgRules()
        if self.model == "T300CHI":
            ret = _Util.kernelCfgRulesForOnlyNewestIntelCpu(ret)
            return ret
        assert False

    def _useFlags(self):
        ret = _Util.getUseFlags("amd64")
        ret.update(_Util.getUseFlags2())
        return ret


class _PcHp:

    def info(self):
        self.manu = FmUtil.dmiDecodeWithCache("system-manufacturer")
        if self.manu not in ["Hewlett-Packard", "HP"]:
            return None

        self.model = FmUtil.dmiDecodeWithCache("system-product-name")
        self.sn = FmUtil.dmiDecodeWithCache("system-serial-number")

        ret = HwCfgPcBranded()
        ret.vendor = "HP"
        ret.model = self._name()
        ret.hwSpec = self._hwSpec()
        ret.serialNumber = self.sn
        ret.arch = "amd64"
        ret.chassis_type = self._chassisType()
        ret.hwDict = _UtilHwDict.get(ret.hwSpec)
        ret.changeList = self._changeList(ret.hwSpec, ret.hwDict)
        ret.kernelCfgRules = self._kernelCfgRules()
        ret.useFlags = self._useFlags()
        ret.grubExtraWaitTime = 0
        return ret

    def _name(self):
        if self.model == "HP EliteBook 820 G1":
            return self.model.replace("HP ", "")
        if self.model == "HP EliteBook 820 G3":
            return self.model.replace("HP ", "")
        if self.model == "HP EliteBook 840 G1":
            return self.model.replace("HP ", "")
        if self.model == "HP EliteBook 840 G3":
            return self.model.replace("HP ", "")
        if self.model == "HP EliteBook 850 G1":
            return self.model.replace("HP ", "")
        assert False

    def _hwSpec(self):
        ret = {
            "fan": {
                "only-fan": {
                    "model": "Embedded",
                    "power": "weak",
                },
            },
        }

        if self.model == "HP EliteBook 820 G1":
            return ret
        if self.model == "HP EliteBook 820 G3":
            return ret
        if self.model == "HP EliteBook 840 G1":
            ret.update({
                "cpu": {
                    "vendor": "Intel",
                    "model": "i7-4600U",
                    "cores": 4,
                }
            })
            return ret
        if self.model == "HP EliteBook 840 G3":
            return ret
        if self.model == "HP EliteBook 850 G1":
            return ret
        assert False

    def _chassisType(self):
        if self.model == "HP EliteBook 820 G1":
            return Chassis.LAPTOP
        if self.model == "HP EliteBook 820 G3":
            return Chassis.LAPTOP
        if self.model == "HP EliteBook 840 G1":
            return Chassis.LAPTOP
        if self.model == "HP EliteBook 840 G3":
            return Chassis.LAPTOP
        if self.model == "HP EliteBook 850 G1":
            return Chassis.LAPTOP
        assert False

    def _changeList(self, origHwDict, hwDict):
        return []

    def _kernelCfgRules(self):
        ret = _Util.kernelCfgRules()
        if self.model == "HP EliteBook 820 G1":
            ret = _Util.kernelCfgRulesForOnlyNewestIntelCpu(ret)
            return ret
        if self.model == "HP EliteBook 820 G3":
            ret = _Util.kernelCfgRulesForOnlyNewestIntelCpu(ret)
            return ret
        if self.model == "HP EliteBook 840 G1":
            ret = _Util.kernelCfgRulesForOnlyNewestIntelCpu(ret)
            return ret
        if self.model == "HP EliteBook 840 G3":
            ret = _Util.kernelCfgRulesForOnlyNewestIntelCpu(ret)
            return ret
        if self.model == "HP EliteBook 850 G1":
            ret = _Util.kernelCfgRulesForOnlyNewestIntelCpu(ret)
            return ret
        assert False

    def _useFlags(self):
        ret = _Util.getUseFlags("amd64")
        ret.update(_Util.getUseFlags2())
        return ret


class _PcDiy:

    def info(self):
        _tmpHwSpec = {
            "fan": {
                "only-fan": {
                    "model": "Embedded",
                    "power": "strong",
                },
            },
        }

        ret = HwCfgPcAssembled()
        ret.arch = "amd64"
        ret.hwDict = _UtilHwDict.get(_tmpHwSpec)
        ret.chassis_type = Chassis.COMPUTER              # FIXME
        ret.kernelCfgRules = _Util.kernelCfgRules()
        ret.useFlags = self._useFlags()
        ret.grubExtraWaitTime = 0
        return ret

    def _useFlags(self):
        ret = _Util.getUseFlags("amd64")
        ret.update(_Util.getUseFlags2())
        return ret

    def getCase(self, lastUpdateTimeToBeUpdated):
        return _Util.readHwCfgFile("CASE", lastUpdateTimeToBeUpdated)

    def getPower(self, lastUpdateTimeToBeUpdated):
        return _Util.readHwCfgFile("POWER", lastUpdateTimeToBeUpdated)

    def getMobo(self, lastUpdateTimeToBeUpdated):
        return None

    def getCpu(self, lastUpdateTimeToBeUpdated):
        buf = ""
        with open("/proc/cpuinfo", "r") as f:
            buf = f.read()
        m = re.search("^model name *: (.*)$", buf, re.M)
        if m is not None:
            return [m.group(1)]
        return _Util.readHwCfgFile("CPU", lastUpdateTimeToBeUpdated)


class _Util:

    @staticmethod
    def readHwCfgFile(fn, lastUpdateTimeToBeUpdated):
        if os.path.exists(FmConst.machineInfoFile):
            with open(fn, "r") as f:
                return f.read().split("\n")[0]
        return None

    @staticmethod
    def kernelCfgRules():
        ret = OrderedDict()
        for fullfn in sorted(glob.glob(os.path.join(FmConst.dataDir, "kernel-config-rules", "*.rules"))):
            fn = os.path.basename(fullfn)
            rname = fn[:len(".rules") * -1]
            m = re.fullmatch("[0-9]+-(.*)", rname)
            if m is not None:
                rname = m.group(1)
            with open(fullfn, "r") as f:
                ret[rname] = f.read()
        return ret

    @staticmethod
    def kernelCfgRulesNoPowerSave(kernelCfgRules):
        if True:
            rname = "hardware-management-and-monitor"

            buf = ""
            buf += "ACPI_PROCESSOR=n\n"
            buf += "[symbols:ACPI]=m,y\n"
            kernelCfgRules[rname] = kernelCfgRules[rname].replace("[symbols:ACPI]=m,y\n", buf)

            kernelCfgRules[rname] = kernelCfgRules[rname].replace("[symbols:/Power management and ACPI options/CPU Frequency scaling]=y\n", "")
            kernelCfgRules[rname] = kernelCfgRules[rname].replace("INTEL_IDLE=y\n", "")
            kernelCfgRules[rname] = kernelCfgRules[rname].replace("[symbols:/Power management and ACPI options/CPU Idle]=y\n", "")

        return kernelCfgRules

    @staticmethod
    def kernelCfgRulesForOnlyNewestIntelCpu(kernelCfgRules):
        if True:
            rname = "hardware-management-and-monitor"

            toBeReplaced = "[symbols:/Power management and ACPI options/CPU Frequency scaling]=y\n"
            buf = ""
            buf += "CPU_FREQ=y\n"
            buf += "CPU_FREQ_STAT=y\n"
            buf += "X86_INTEL_PSTATE=y\n"
            buf += "/Power management and ACPI options/CPU Frequency scaling/CPU Frequency scaling/Default CPUFreq governor=CPU_FREQ_DEFAULT_GOV_PERFORMANCE\n"
            buf += "[symbols:/Power management and ACPI options/CPU Frequency scaling]=n\n"
            kernelCfgRules[rname] = kernelCfgRules[rname].replace(toBeReplaced, buf)

        return kernelCfgRules

    @staticmethod
    def getUseFlags(arch):
        ret = OrderedDict()

        if arch == "amd64":
            buf = ""
            buf += "# ACPI must be used for x86 series architecture\n"
            buf += "*/* acpi\n"
            buf += "\n"
            buf += "# Position-Independent-Code is used for x86 series architecture\n"
            buf += "*/* pic\n"
            buf += "\n"
            buf += "# abi_x86_64 -> global support, abi_x86_32 -> per-package support, abi_x86_x32 -> disable\n"
            buf += "*/* ABI_X86: -* 64\n"
            buf += "\n"
            buf += "# support all the common x86 cpu flags\n"
            buf += "*/* CPU_FLAGS_X86: -* aes avx avx2 avx512f f16c fma3 fma4 mmx mmxext popcnt sse sse2 sse3 sse4_1 sse4_2 sse4a ssse3\n"
            ret["general"] = buf
        else:
            assert False

        return ret

    @staticmethod
    def getUseFlags2():
        ret = OrderedDict()

        if True:
            buf = ""
            buf += "*/* bluetooth\n"
            ret["bluetooth"] = buf

        if True:
            buf = ""
            buf += "# support all the common video cards\n"
            buf += "*/* VIDEO_CARDS: -* amdgpu intel nouveau radeon radeonsi virgl vmware\n"            # FIXME: amdgpu disappeared?
            ret["graphics"] = buf

        return ret

    @staticmethod
    def getUseFlags3():
        ret = OrderedDict()

        if True:
            buf = ""
            buf += "# support only common video standard\n"
            buf += "*/* VIDEO_CARDS: -* vesa\n"
            ret["graphics"] = buf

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
            "size": FmUtil.getPhysicalMemorySize(),         # memory size in GiB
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
