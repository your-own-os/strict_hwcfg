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
from .machine import Component, Device, Connector, DumbDevice, DumbConnector


class VendorPluginStandard(VendorPlugin):

    class ProbeFailed(Exception):
        pass

    def __init__(self, vendor_dir, indexDict):
        self._dir = vendor_dir

        self._id = indexDict["vendor_id"]

        self._name = indexDict["vendor_name"]

        self._products = {
            "machines": indexDict.get("machines", []),
            "components": indexDict.get("components", []),
            "devices": indexDict.get("devices", []),
            "connectors": indexDict.get("connectors", []),
        }
        for data in self._products["machines"]:
            _assertMachineInfoData(data)
        for data in self._products["components"]:
            _assertComponentInfoData(data)
        for data in self._products["devices"]:
            _assertDeviceInfoData(data)
        for data in self._products["connectors"]:
            _assertConnectorInfoData(data)

    def get_id(self):
        return self._id

    def get_name(self):
        return self._name

    def get_all_products(self):
        ret = []
        for category, dataList in self._products:
            for data in dataList:
                ret.append((category, data["model"]))
        return ret

    def probe_machine(self, sys_snapshot, machine, model):
        # FIXME
        return None

    def probe_components(self, sys_snapshot):
        ret = []
        for componentInfoData in self._products["components"]:
            if "class" in componentInfoData:
                # normal component
                componentClass = _getClass(self, componentInfoData["class"])
                while True:
                    try:
                        obj = componentClass(componentInfoData, sys_snapshot)
                        assert isinstance(componentClass, VendorPluginStandardComponent)
                        ret.append(obj)
                    except componentClass.ProbeFailed:
                        # keep probing until failure, which means no more component left
                        break
            else:
                # dumb component
                for c in sys_snapshot.dumb.use_components([lambda x: x["model"] == componentInfoData["model"]]):
                    obj = Component(self.get_id(), model, c.get("serial", None), c["component_type"],
                                    c["id"],        # id
                                    None)           # saveId
                    ret.append(obj)

        return ret


class VendorPluginStandardComponent(Component):

    ProbeFailed = VendorPluginStandard.ProbeFailed

    def __init__(self, model, serial, componentType, sysSnapshot, componentId, componentSaveId, privateData):
        super().__init__(model, serial, componentType, componentId, componentSaveId)

        deviceInfoList, connectorInfoList = privateData

        # add devices
        for info in deviceInfoList:
            info = info.copy()
            model = info.pop("model", None)
            if model is not None:
                # FIXME: go to the corresponding vendor
                assert False
            else:
                deviceType = DeviceType(info.pop("device_type"))
                if "class" in info:
                    # normal device
                    deviceClass = _getClass(self, info.pop("class"))
                    assert isinstance(deviceClass, VendorPluginStandardDevice)
                    obj = deviceClass(model, deviceType, sysSnapshot, componentId)
                else:
                    # dumb device
                    obj = DumbDevice(model, deviceType)
                self._addDevice(obj)

            assert len(info) == 0

        # add connectors
        for info in connectorInfoList:
            self._addConnector(DumbConnector(ConnectorType(info["connector_type"])))


class VendorPluginStandardDevice(Device):

    ProbeFailed = VendorPluginStandard.ProbeFailed

    def __init__(self, model, serial, deviceType, sysSnapshot, componentId, deviceId):
        super().__init__(model, serial, deviceType)


class VendorPluginStandardConnector(Connector):

    ProbeFailed = VendorPluginStandard.ProbeFailed

    def __init__(self, model, serial, deviceType, sysSnapshot, componentId, connectorId):
        super().__init__(model, serial, deviceType)


def _assertMachineInfoData(data):
    pass


def _assertComponentInfoData(data):
    data = data.copy()

    assert "model" in data
    data.pop("model")

    assert "model_name" in data
    data.pop("model_name")

    data.pop("block_name", None)

    assert "component_type" in data
    data.pop("component_type")

    data.pop("class", None)

    for deviceInfo in data.pop("devices", []):
        pass

    for connectorInfo in data.pop("connectors", []):
        pass

    assert len(data) == 0


def _assertDeviceInfoData(data):
    pass


def _assertConnectorInfoData(data):
    pass


def _getClass(vendorPlugin, className):
    try:
        className = ".vendors.%s.%s" % (vendorPlugin.get_id(), className)
        exec("import %s" % (className))
        return eval(className)
    except ModuleNotFoundError:
        assert False
