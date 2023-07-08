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


from .util import Util


class AssembledChassis(Chassis):

    def __init__(self):
        super().__init__()

        self._chassisType = None
        if True:
            r = Util.getMachineInfoWithCache("CHASSIS")
            if r is not None:
                if r == "computer":
                    self._chassisType = Chassis.COMPUTER
                elif r == "laptop":
                    self._chassisType = Chassis.LAPTOP
                elif r == "tablet":
                    self._chassisType = Chassis.TABLET
                elif r == "handset":
                    self._chassisType = Chassis.HANDSET
                elif r == "headless":
                    self._chassisType = Chassis.HEADLESS
                else:
                    assert False

    @property
    def chassis_type(self):
        return self._chassisType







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

