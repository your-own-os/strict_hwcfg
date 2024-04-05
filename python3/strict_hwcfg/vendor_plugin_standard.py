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
from .types import ComponentType, DeviceType, ConnectorType
from .machine import Component, Device, Connector, DumbComponent, DumbDevice, DumbConnector


class VendorPluginStandard(VendorPlugin):

    class ProbeFailed(Exception):
        pass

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
        # FIXME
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
                        obj = componentClass(self.get_id(), model, block, componentType, sys_snapshot, (deviceInfoList, connectorInfoList))
                        assert isinstance(componentClass, VendorPluginStandardComponent)
                        ret.append(obj)
                    except componentClass.ProbeFailed:
                        # keep probing until failure, which means no more component left
                        break
            else:
                # dumb component
                for c in sys_snapshot.dumb.use_components([lambda x: x["model"] == model]):
                    obj = DumbComponent(self.get_id(), model, block, c["id"])
                    ret.append(obj)

            assert len(data) == 0

        return ret


class VendorPluginStandardComponent(Component):

    ProbeFailed = VendorPluginStandard.ProbeFailed

    def __init__(self, model, block, serial, componentType, sysSnapshot, componentId, componentSaveId, privateData):
        super().__init__(model, block, serial, componentType, componentId, componentSaveId)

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
                deviceType = DeviceType(info.pop("device_type"))
                if "class" in info:
                    # normal device
                    deviceClass = _getClass(self, info.pop("class"))
                    assert isinstance(deviceClass, VendorPluginStandardDevice)
                    obj = deviceClass(model, block, deviceType, sysSnapshot, componentId)
                else:
                    # dumb device
                    obj = DumbDevice(model, block, deviceType)
                self._addDevice(obj)

            assert len(info) == 0

        # add connectors
        for info in connectorInfoList:
            self._addConnector(DumbConnector(ConnectorType(info["connector_type"])))


class VendorPluginStandardDevice(Device):

    ProbeFailed = VendorPluginStandard.ProbeFailed

    def __init__(self, model, block, serial, deviceType, sysSnapshot, componentId, deviceId):
        super().__init__(model, block, serial, deviceType)


class VendorPluginStandardConnector(Connector):

    ProbeFailed = VendorPluginStandard.ProbeFailed

    def __init__(self, model, block, serial, deviceType, sysSnapshot, componentId, connectorId):
        super().__init__(model, block, serial, deviceType)


def _getClass(vendorPlugin, className):
    try:
        className = ".vendors.%s.%s" % (vendorPlugin.get_id(), className)
        exec("import %s" % (className))
        return eval(className)
    except ModuleNotFoundError:
        assert False
