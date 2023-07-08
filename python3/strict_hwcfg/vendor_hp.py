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
from .core import Chassis
from .handy import InternalHardwareVendor


class HardwareVendorImpl(InternalHardwareVendor):

    def get_id(self):
        return "hp"

    def get_name(self):
        return "hp"              # FIXME

    def system_detect(self):
        manu = Util.dmiDecodeWithCache("system-manufacturer")
        if manu not in ["Hewlett-Packard", "HP"]:
            return None

        model = Util.dmiDecodeWithCache("system-product-name")
        model = self._convert_model_name(model)

        sn = Util.dmiDecodeWithCache("system-serial-number")

        return (model, None, sn)

    def system_get_chassis_type(self, model, block):
        assert block is None

        if model == "EliteBook 820 G1":
            return Chassis.TYPE_LAPTOP
        if model == "EliteBook 820 G3":
            return Chassis.TYPE_LAPTOP
        if model == "EliteBook 840 G1":
            return Chassis.TYPE_LAPTOP
        if model == "EliteBook 840 G3":
            return Chassis.TYPE_LAPTOP
        if model == "EliteBook 850 G1":
            return Chassis.TYPE_LAPTOP
        assert False

    def system_get_device_tree_spec(self, model, block):
        assert block is None

    def device_detect(self, dev_path):
        return None

    def query_service_for(self, model, block, serial_number):
        assert False

    def query_knowledge_for(self, model, block, konwledge_type):
        assert False

    def apply_oem_repair(self, model, block, serial_number):
        assert False

    def _convert_model_name(self, model):
        if model == "HP EliteBook 820 G1":
            return model.replace("HP ", "")
        if model == "HP EliteBook 820 G3":
            return model.replace("HP ", "")
        if model == "HP EliteBook 840 G1":
            return model.replace("HP ", "")
        if model == "HP EliteBook 840 G3":
            return model.replace("HP ", "")
        if model == "HP EliteBook 850 G1":
            return model.replace("HP ", "")
        assert False


# def _hwSpec(self):
#     ret = {
#         "fan": {
#             "only-fan": {
#                 "model": "Embedded",
#                 "power": "weak",
#             },
#         },
#     }

#     if self.model == "HP EliteBook 820 G1":
#         return ret
#     if self.model == "HP EliteBook 820 G3":
#         return ret
#     if self.model == "HP EliteBook 840 G1":
#         ret.update({
#             "cpu": {
#                 "vendor": "Intel",
#                 "model": "i7-4600U",
#                 "cores": 4,
#             }
#         })
#         return ret
#     if self.model == "HP EliteBook 840 G3":
#         return ret
#     if self.model == "HP EliteBook 850 G1":
#         return ret
#     assert False


# def _changeList(self, origHwDict, hwDict):
#     return []

# def _kernelCfgRules(self):
#     ret = _Util.kernelCfgRules()
#     if self.model == "HP EliteBook 820 G1":
#         ret = _Util.kernelCfgRulesForOnlyNewestIntelCpu(ret)
#         return ret
#     if self.model == "HP EliteBook 820 G3":
#         ret = _Util.kernelCfgRulesForOnlyNewestIntelCpu(ret)
#         return ret
#     if self.model == "HP EliteBook 840 G1":
#         ret = _Util.kernelCfgRulesForOnlyNewestIntelCpu(ret)
#         return ret
#     if self.model == "HP EliteBook 840 G3":
#         ret = _Util.kernelCfgRulesForOnlyNewestIntelCpu(ret)
#         return ret
#     if self.model == "HP EliteBook 850 G1":
#         ret = _Util.kernelCfgRulesForOnlyNewestIntelCpu(ret)
#         return ret
#     assert False

# def _useFlags(self):
#     ret = _Util.getUseFlags("amd64")
#     ret.update(_Util.getUseFlags2())
#     return ret
