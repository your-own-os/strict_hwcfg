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


class BrandChassis(Chassis):

    @staticmethod
    def detect():
        vendorObj = None
        model = None
        block = None
        serialNumber = None
        for vendorModName in Handy.get_vendor_module_names():
            vendorDetectFunc = None
            try:
                exec("from . import %s" % (vendorModName))
                vendorDetectFunc = eval("%s.detect" % (vendorModName))
            except ModuleNotFoundError:
                assert False
            ret = vendorDetectFunc()
            if ret is not None:
                vendorObj, model, block, serialNumber = ret
                assert isinstance(vendorObj, BrandChassisVendor)
                break

        if vendorObj is not None:
            return BrandChassis(vendorObj, model, block, serialNumber)
        else:
            return None

    def __init__(self, vendorObj, model, block, serialNumber):
        super().__init__()

        self._vendorObj = vendorObj
        self._model = model
        self._block = block
        self._serialNumber = serialNumber

    @property
    def chassis_type(self):
        assert False

    @property
    def vendor(self):
        return self._vendorObj.name

    @property
    def model(self):
        return self._model

    @property
    def block(self):
        # block are sub-model that are not known to ordinal customers, it's optional
        return self._block

    @property
    def serial_number(self):
        assert False

    def get_device_tree(self):
        assert False

    def get_device_tree_spec(self):
        assert False

    def get_change_list(self):
        assert False


class Handy:

    @staticmethod
    def get_vendor_module_names():
        selfDir = os.path.dirname(os.path.realpath(__file__))
        ret = []
        for fn in os.listdir(selfDir):
            if fn.startswith("vendor_"):
                assert fn.endswith(".py")
                ret.append(fn.replace(".py", ""))
        return sorted(ret)

    @staticmethod
    def modName2vendorName(modName):
        assert modName.startswith("vendor_")
        return modName[len("vendor_"):].replace("_", "-")

    @staticmethod
    def vendorName2modName(vendorName):
        return "vendor_" + vendorName.replace("-", "_")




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

        ret = ChassisPcBranded()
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

        ret = ChassisPcBranded()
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

        ret = ChassisPcAssembled()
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

