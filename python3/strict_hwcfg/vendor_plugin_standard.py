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
from .machine import Component, DumbComponent, DumbDevice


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

    def probe_machine(self, sys_snapshot, machine, model, block):
        return None

    def probe_components(self, sys_snapshot):
        ret = []
        for k, data in self._products["components"].items():
            model, block = k

            data = data.copy()
            data.pop("model_name")
            componentType = ComponentType(data.pop("component_type"))
            deviceInfoList = data.pop("devices", [])
            connectorInfoList = data.pop("connectors", [])

            if "class" in data:
                # normal component
                componentClass = _getClass(self, data.pop("class"))
                while True:
                    try:
                        obj = componentClass(model, block, componentType, sys_snapshot, (deviceInfoList, connectorInfoList))
                        ret.append(obj)
                    except componentClass.ProbeFailed:
                        # keep probing until failure, which means no more component left
                        break
            else:
                # dumb component
                for c in sys_snapshot.dumb.use_components([lambda x: x["model"] == model]):
                    obj = DumbComponent(self, model, block, c["id"])
                    ret.append(obj)

            assert len(data) == 0

        return ret


class VendorPluginStandardComponent(Component):

    class ProbeFailed(Exception):
        pass

    def __init__(self, model, block, serial, componentType, sysSnapshot, componentId, privateData):
        super().__init__(model, block, serial, componentType)

        deviceInfoList, connectorInfoList = privateData

        # add devices
        for info in deviceInfoList:
            info = info.copy()
            model, block = info.pop("model", None), info.pop("block", None)
            if model is not None:
                # FIXME: go to the corresponding vendor
                assert False
            else:
                assert block is None
                deviceType = info.pop("device_type")
                if "class" in info:
                    # normal device
                    deviceClass = _getClass(self, info.pop("class"))
                    obj = deviceClass(model, block, componentType, sysSnapshot, componentId)
                    self._addDevice(obj)
                else:
                    # dumb device
                    obj = DumbDevice(self, model, block)
                    self._addDevice(obj)

                assert len(data) == 0



            deviceType = info.pop("device_type", None)



        # add connectors
        for info in connectorInfoList:
            self._addConnector(DumbConnector(ConnectorType(info["connector_type"])))






def _getClass(vendorPlugin, className):
    try:
        className = ".vendors.%s.%s" % (vendorPlugin.get_id(), className)
        exec("import %s" % (className))
        componentClass = eval(className)
        assert isinstance(componentClass, VendorPluginStandardComponent)
        return componentClass
    except ModuleNotFoundError:
        assert False





    # def _getDevice(self, model, block):
    #     data = self._products["devices"][(model, block)]

    #     deviceClass = None
    #     if "module" in data:
    #         try:
    #             pythonModule = data["module"]
    #             exec("from .vendors.%s.%s import TheDevice" % (self._id, pythonModule))
    #             deviceClass = eval("TheDevice")
    #         except ModuleNotFoundError:
    #             assert False
    #     else:
    #         deviceClass = DumbDevice

    #     return deviceClass(self, model, block, DeviceType(data["device_type"]))



