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
from .core import Machine
from .handy import InternalHardwareVendor


class HardwareVendorImpl(InternalHardwareVendor):

    _MODELS = {
        "ecs.t1.small": (
            Machine.TYPE_HEADLESS,      # machine type
        ),
    }

    def get_id(self):
        return "aliyun"

    def get_name(self):
        return "aliyun"              # FIXME

    def machine_detect(self):
        manu = Util.dmiDecodeWithCache("system-manufacturer")
        if manu != "Alibaba Cloud":
            return None
        assert Util.dmiDecodeWithCache("system-product-name") == "Alibaba Cloud ECS"

        sn = Util.dmiDecodeWithCache("system-serial-number")

        model = Util.getMachineInfoWithCache("ALIYUN-HWNAME")
        assert model in self._MODELS

        return (model, None, sn)

    def machine_get_type(self, model, block):
        assert block is None
        return self._MODELS[model]

    def machine_get_spec(self, model, block):
        assert block is None

    def device_detect(self, dev_path):
        return None

    def get_all_products(self):
        return [(x, None) for x in self._MODELS.keys()]

    def query_service_for(self, model, block, serial_number):
        assert False

    def query_knowledge_for(self, model, block, konwledge_type):
        assert False

    def apply_oem_repair(self, model, block, serial_number):
        assert False



    # def _hwSpec(self):
    #     ret = {
    #     }

    #     if self.model == "ecs.t1.small":
    #         return ret
    #     assert False

    # def _hwDict(self, hwSpec):
    #     ret = _UtilHwDict.get(hwSpec)
    #     if "sensor" in ret:
    #         del ret["sensor"]

    #     return ret

    # def _changeList(self, origHwDict, hwDict):
    #     return []

    # def _kernelCfgRules(self):
    #     ret = _Util.kernelCfgRules()
    #     ret = _Util.kernelCfgRulesNoPowerSave(ret)
    #     if self.model == "ecs.t1.small":
    #         return ret
    #     assert False

    # def _useFlags(self):
    #     ret = _Util.getUseFlags("amd64")
    #     ret.update(_Util.getUseFlags3())
    #     return ret

