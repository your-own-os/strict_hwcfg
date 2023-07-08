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
import uuid
import time
import stat
import psutil
import crcmod
import parted
import struct
import pathlib
import tempfile
import subprocess


class Util:

    _dmiDecodeCache = dict()

    @classmethod
    def dmiDecodeWithCache(cls, key):
        if key in cls._dmiDecodeCache:
            return cls._dmiDecodeCache[key]

        ret = subprocess.check_output(["dmidecode", "-s", key], universal_newlines=True)
        cls._dmiDecodeCache[key] = ret
        return ret

    _getMachineInfoCache = dict()

    @classmethod
    def getMachineInfoWithCache(cls, key):
        if cls._getMachineInfoCache is not None:
            return cls._getMachineInfoCache.get(key, None)

        cls._getMachineInfoCache = dict()
        if os.path.exists("/etc/machine-info"):
            with open("/etc/machine-info", "r") as f:
                for line in f.read().split("\n"):
                    if line.startswith("#"):
                        continue
                    m = re.fullmatch("(.*?)=(.*)", line)
                    if m is None:
                        continue
                    cls._getMachineInfoCache[m.group(1)] = m.group(2).strip("\"")
        return cls._getMachineInfoCache.get(key, None)



class _Util:

    @staticmethod
    def readHwCfgFile(fn, lastUpdateTimeToBeUpdated):
        if os.path.exists(FmConst.machineInfoFile):
            with open(fn, "r") as f:
                return f.read().split("\n")[0]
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






        # deprecated
        self.arch = None                      # str
        self.hwDict = None                    # dict
        self.kernelCfgRules = None            # ordered-dict(section-name,section-content)
        self.useFlags = None                  # ordered-dict(section-name,section-content)
        self.grubExtraWaitTime = None         # int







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

