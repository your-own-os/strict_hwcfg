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


from .vendor_base import VendorPlugin
from .types import ComponentType, DeviceType
from .machine import DumbComponent, DumbDevice


class VendorPluginStandard(VendorPlugin):

    def __init__(self, vendor_dir, indexDict):
        self._dir = vendor_dir

        self._id = indexDict["vendor_id"]

        self._name = indexDict["vendor_name"]

        self._products = {
            "machines": dict(),
            "components": dict(),
            "devices": dict(),
        }
        for category, dataDict in self._products.items():
            if category not in indexDict:
                continue
            for model, blockDict in indexDict[category].items():
                for block, value in blockDict.items():
                    if block == "":
                        assert len(blockDict) == 1
                        block = None
                    dataDict[(model, block)] = value

    def get_id(self):
        return self._id

    def get_name(self):
        return self._name

    def get_all_products(self):
        ret = []
        for category, dataDict in self._products:
            for model, block in dataDict.keys():
                ret.append((category, model, block))
        return ret

    def get_component(self, model, block):
        data = self._products["components"][(model, block)].copy()

        # FIXME
        if "model_name" in data:
            del data["model_name"]

        componentType = ComponentType(data.pop("component_type"))

        if "module" in data:
            try:
                pythonModule = data.pop("module")
                exec("from .vendors.%s.%s import TheComponent" % (self._id, pythonModule))
                componentClass = eval("TheComponent")
                ret = componentClass(self, model, block, componentType)
            except ModuleNotFoundError:
                assert False
        else:
            devices = data.pop("devices", [])
            connectors = data.pop("connectors", [])
            ret = DumbComponent(None, None, None, componentType, devices, connectors)

        if "prober" in data:
            del data["prober"]
        assert len(data) == 0
        return ret

    def get_device(self, model, block):
        data = self._products["devices"][(model, block)]

        deviceClass = None
        if "module" in data:
            try:
                pythonModule = data["module"]
                exec("from .vendors.%s.%s import TheDevice" % (self._id, pythonModule))
                deviceClass = eval("TheDevice")
            except ModuleNotFoundError:
                assert False
        else:
            deviceClass = DumbDevice

        return deviceClass(self, model, block, DeviceType(data["device_type"]))

    def probe_machine(self, sys_snapshot, machine, model, block):
        return None

    def probe_components(self, sys_snapshot):
        for k, data in self._products["components"].items():
            model, block = k






            prober.add_expression(data["prober"], lambda m=model, b=block: machine.add_component(ComponentDeviceConnectorPropertiesFile.modify_component(self.get_component(m, b)), pre_ready_call=True))
        prober.evaluate(machine._sysSnapshot)


class VendorPluginStandardComponent:


class VendorPluginStandardDevice:

