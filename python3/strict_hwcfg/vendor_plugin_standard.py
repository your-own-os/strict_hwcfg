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


import platform
import importlib
from .errors import ConfigError
from .vendor import VendorPlugin, VendorUtil
from .types import MachineType, ComponentType, DeviceType, ConnectorType, OfflineReason
from .machine import Machine, Component, Device, Connector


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

        modelSet = set()
        for info in self._products["machines"]:
            _assertMachineInfo(info, modelSet)
            modelSet.add(info["model"])

        modelSet = set()
        for info in self._products["components"]:
            _assertComponentInfo(info, modelSet)

        modelSet = set()
        for info in self._products["devices"]:
            _assertDeviceInfo(info, modelSet)

        modelSet = set()
        for info in self._products["connectors"]:
            _assertConnectorInfo(info, modelSet)

    def get_id(self):
        return self._id

    def get_name(self):
        return self._name

    def get_all_products(self):
        ret = []
        for category, infoList in self._products:
            for info in infoList:
                ret.append((category, info["model"]))
        return ret

    def get_machine_info(self, model):
        for info in self._products["machines"]:
            if info["model"] == model:
                return info
        return None

    def get_component_info(self, model):
        for info in self._products["components"]:
            if info["model"] == model:
                return info
        return None

    def get_device_info(self, model):
        for info in self._products["devices"]:
            if info["model"] == model:
                return info
        return None

    def probe_machine(self, sys_snapshot, model=None):
        mObj = None

        for machineInfo in self._products["machines"]:
            # smart machine
            if "machine_class" in machineInfo:
                clazz = _getClass(self, machineInfo["machine_class"])
                assert issubclass(clazz, VendorPluginStandardMachine)
                try:
                    mObj = clazz(sys_snapshot, self, machineInfo)
                    break
                except clazz.ProbeFailed:
                    pass

        if mObj is not None:
            for vendorName in VendorUtil.getVendorNames():
                for c in VendorUtil.getVendorPlugin(vendorName).probe_components(sys_snapshot):
                    mObj._addComponent(c)

        return mObj

    def probe_components(self, sys_snapshot):
        ret = []
        for componentInfo in self._products["components"]:
            # smart component
            if "component_class" in componentInfo:
                clazz = _getClass(self, componentInfo["component_class"])
                assert issubclass(clazz, VendorPluginStandardComponent)
                while True:
                    try:
                        obj = clazz(sys_snapshot, self, componentInfo)
                        if "saved_component_class" in componentInfo:
                            # use saved components
                            c = sys_snapshot.saved.query_component_by_save_info(self.get_id(), componentInfo["model"], None, obj.get_save_info())
                            if c is not None:
                                sys_snapshot.saved.use_component(c)
                        else:
                            assert obj.get_save_info() is None
                        ret.append(obj)
                    except clazz.ProbeFailed:
                        # keep probing until failure, which means no more component left
                        break

            # saved component
            if "saved_component_class" in componentInfo:
                clazz = _getClass(self, componentInfo["saved_component_class"])
                assert issubclass(clazz, VendorPluginStandardSavedComponent)
                for c in sys_snapshot.saved.query_components([lambda x: x.data.get("vendor", None) == self.get_id() and x.data.get("model", None) == componentInfo["model"]]):
                    ret.append(clazz(self, componentInfo, c.data))
                    sys_snapshot.saved.use_component(c)

            # dumb component
            for c in sys_snapshot.dumb.query_components([lambda x: x.data.get("vendor", None) == self.get_id() and x.data.get("model", None) == componentInfo["model"]]):
                if not componentInfo.get("allow_dumb", False):
                    raise ConfigError("invalid dumb component found")
                ret.append(VendorPluginStandardDumbComponent(self, componentInfo, c.data))
                sys_snapshot.dumb.use_component(c)

        return ret

    def probe_devices(self, model, component_id):
        pass


class VendorPluginStandardMachine(Machine):

    ProbeFailed = VendorPluginStandard.ProbeFailed

    def __init__(self, sysSnapshot, vendorPlugin, machineInfo, serial):
        # create instance
        super().__init__(vendorPlugin.get_id(),                       # vendor
                         machineInfo["model"],                        # model
                         serial,                                      # serial
                         MachineType(machineInfo["machine_type"]),    # machineType
                         platform.machine())                          # arch

        # add components
        pass

        # add devices
        for machineDeviceInfo in machineInfo.get("devices", []):
            if "count" in machineDeviceInfo:
                for i in range(0, machineDeviceInfo["count"]):
                    if "vendor" in machineDeviceInfo:
                        # reference to other vendor's device
                        assert "model" in machineDeviceInfo
                        realVendorPlugin = VendorUtil.getVendorPlugin(machineDeviceInfo["vendor"])
                        assert isinstance(realVendorPlugin, VendorPluginStandard)
                        realMachineDeviceInfo = realVendorPlugin.get_device_info(machineDeviceInfo["model"])
                        assert machineDeviceInfo.get("device_type", realMachineDeviceInfo["device_type"]) == realMachineDeviceInfo["device_type"]
                    else:
                        realVendorPlugin = vendorPlugin
                        realMachineDeviceInfo = machineDeviceInfo

                    if "device_class" in realMachineDeviceInfo:
                        # smart device
                        clazz = _getClass(realVendorPlugin, realMachineDeviceInfo["device_class"])
                        assert issubclass(clazz, VendorPluginStandardDevice)
                        obj = clazz(sysSnapshot, realVendorPlugin, self, realMachineDeviceInfo, i)
                    else:
                        # dumb device
                        obj = Device(None,                                                          # vendor
                                     None,                                                          # model
                                     DeviceType(realMachineDeviceInfo["device_type"]),              # deviceType
                                     realMachineDeviceInfo.get("id", str(i)),                       # id, FIMXE, componentConnectInfo["id"] should have like %d
                                     None)                                                          # offlineReason
                    self._addDevice(obj)
            else:
                if "vendor" in machineDeviceInfo:
                    # reference to other vendor's device
                    assert "model" in machineDeviceInfo
                    realVendorPlugin = VendorUtil.getVendorPlugin(machineDeviceInfo["vendor"])
                    assert isinstance(realVendorPlugin, VendorPluginStandard)
                    realMachineDeviceInfo = realVendorPlugin.get_device_info(machineDeviceInfo["model"])
                    assert machineDeviceInfo.get("device_type", realMachineDeviceInfo["device_type"]) == realMachineDeviceInfo["device_type"]
                else:
                    realVendorPlugin = vendorPlugin
                    realMachineDeviceInfo = machineDeviceInfo

                if "device_class" in realMachineDeviceInfo:
                    # smart device
                    clazz = _getClass(realVendorPlugin, realMachineDeviceInfo["device_class"])
                    assert issubclass(clazz, VendorPluginStandardDevice)
                    obj = clazz(sysSnapshot, realVendorPlugin, self, realMachineDeviceInfo)
                else:
                    # dumb device
                    obj = Device(None,                                                              # vendor
                                 None,                                                              # model
                                 DeviceType(realMachineDeviceInfo["device_type"]),                  # deviceType
                                 realMachineDeviceInfo.get("id", "default"),                        # id
                                 None)                                                              # offlineReason
                self._addDevice(obj)

        # add connectors
        pass

        # add static methods
        for funcName, returnValue in machineInfo.get("static_methods", {}).items():
            assert not hasattr(self, funcName)
            setattr(self, funcName, lambda o, v=returnValue: v)


class VendorPluginStandardComponent(Component):

    ProbeFailed = VendorPluginStandard.ProbeFailed

    def __init__(self, sysSnapshot, vendorPlugin, componentInfo, serial, id, offlineReason, saveInfo):
        # create instance
        super().__init__(vendorPlugin.get_id(),                             # vendor
                         componentInfo["model"],                            # model
                         serial,                                            # serial
                         ComponentType(componentInfo["component_type"]),    # componentType
                         id,                                                # id
                         offlineReason,                                     # offlineReason
                         saveInfo)                                          # saveInfo

        # add devices
        for componentDeviceInfo in componentInfo.get("devices", []):
            if "count" in componentDeviceInfo:
                for i in range(0, componentDeviceInfo["count"]):
                    if "vendor" in componentDeviceInfo:
                        # reference to other vendor's device
                        assert "model" in componentDeviceInfo
                        realVendorPlugin = VendorUtil.getVendorPlugin(componentDeviceInfo["vendor"])
                        assert isinstance(realVendorPlugin, VendorPluginStandard)
                        realComponentDeviceInfo = realVendorPlugin.get_device_info(componentDeviceInfo["model"])
                        assert componentDeviceInfo.get("device_type", realComponentDeviceInfo["device_type"]) == realComponentDeviceInfo["device_type"]
                    else:
                        realVendorPlugin = vendorPlugin
                        realComponentDeviceInfo = componentDeviceInfo

                    if "device_class" in realComponentDeviceInfo:
                        # smart device
                        clazz = _getClass(realVendorPlugin, realComponentDeviceInfo["device_class"])
                        assert issubclass(clazz, VendorPluginStandardDevice)
                        obj = clazz(sysSnapshot, realVendorPlugin, self, realComponentDeviceInfo, i)
                    else:
                        # dumb device
                        obj = Device(None,                                                               # vendor
                                     None,                                                               # model
                                     DeviceType(realComponentDeviceInfo["device_type"]),                 # deviceType
                                     realComponentDeviceInfo.get("id", str(i)),                          # id, FIMXE, componentConnectInfo["id"] should have like %d
                                     None if self.is_online() else OfflineReason.POWER_OFF)              # offlineReason
                    self._addDevice(obj)
            else:
                if "vendor" in componentDeviceInfo:
                    # reference to other vendor's device
                    assert "model" in componentDeviceInfo
                    realVendorPlugin = VendorUtil.getVendorPlugin(componentDeviceInfo["vendor"])
                    assert isinstance(realVendorPlugin, VendorPluginStandard)
                    realComponentDeviceInfo = realVendorPlugin.get_device_info(componentDeviceInfo["model"])
                    assert componentDeviceInfo.get("device_type", realComponentDeviceInfo["device_type"]) == realComponentDeviceInfo["device_type"]
                else:
                    realVendorPlugin = vendorPlugin
                    realComponentDeviceInfo = componentDeviceInfo

                if "device_class" in realComponentDeviceInfo:
                    # smart device
                    clazz = _getClass(realVendorPlugin, realComponentDeviceInfo["device_class"])
                    assert issubclass(clazz, VendorPluginStandardDevice)
                    obj = clazz(sysSnapshot, realVendorPlugin, self, realComponentDeviceInfo)
                else:
                    # dumb device
                    obj = Device(None,                                                                   # vendor
                                 None,                                                                   # model
                                 DeviceType(realComponentDeviceInfo["device_type"]),                     # deviceType
                                 realComponentDeviceInfo.get("id", "default"),                           # id
                                 None if self.is_online() else OfflineReason.POWER_OFF)                  # offlineReason
                self._addDevice(obj)

        # add connectors
        for componentConnectorInfo in componentInfo.get("connectors", []):
            if "count" in componentConnectorInfo:
                for i in range(0, componentConnectorInfo["count"]):
                    if "connector_class" in componentConnectorInfo:
                        # smart connector
                        clazz = _getClass(vendorPlugin, componentConnectorInfo["connector_class"])
                        assert issubclass(clazz, VendorPluginStandardConnector)
                        obj = clazz(sysSnapshot, vendorPlugin, self, componentConnectorInfo, i)
                    else:
                        # dumb connector
                        obj = Connector(ConnectorType(componentConnectorInfo["connector_type"]),            # connectorType
                                        componentConnectorInfo.get("id", str(i)),                           # id, FIMXE, componentConnectInfo["id"] should have like %d
                                        None if self.is_online() else OfflineReason.POWER_OFF)              # offlineReason
                    self._addConnector(obj)
            else:
                if "connector_class" in componentConnectorInfo:
                    # smart connector
                    clazz = _getClass(vendorPlugin, componentConnectorInfo["connector_class"])
                    assert issubclass(clazz, VendorPluginStandardConnector)
                    obj = clazz(sysSnapshot, vendorPlugin, self, componentConnectorInfo)
                else:
                    # dumb connector
                    obj = Connector(ConnectorType(componentConnectorInfo["connector_type"]),            # connectorType
                                    componentConnectorInfo.get("id", "default"),                        # id
                                    None if self.is_online() else OfflineReason.POWER_OFF)              # offlineReason
                self._addConnector(obj)

        # add static methods
        for funcName, returnValue in componentInfo.get("static_methods", {}).items():
            assert not hasattr(self, funcName)
            setattr(self, funcName, lambda o, v=returnValue: v)


class VendorPluginStandardSavedComponent(Component):

    def __init__(self, vendorPlugin, componentInfo, savedComponentData, offlineReason):
        # create instance
        super().__init__(vendorPlugin.get_id(),                             # vendor
                         componentInfo["model"],                            # model
                         savedComponentData.get("serial", None),            # serial
                         ComponentType(componentInfo["component_type"]),    # componentType
                         savedComponentData.get("id", "default"),           # id
                         offlineReason,                                     # offlineReason
                         savedComponentData["save_info"])                   # saveInfo


class VendorPluginStandardDumbComponent(Component):

    ProbeFailed = VendorPluginStandard.ProbeFailed

    def __init__(self, vendorPlugin, componentInfo, dumbComponentData):
        # create instance
        super().__init__(vendorPlugin.get_id(),                             # vendor
                         componentInfo["model"],                            # model
                         dumbComponentData.get("serial", None),             # serial
                         ComponentType(componentInfo["component_type"]),    # componentType
                         dumbComponentData.get("id", "default"),            # id
                         None,                                              # offlineReason
                         None)                                              # saveInfo

        # add devices
        for componentDeviceInfo in componentInfo.get("devices", []):
            if "model" in componentDeviceInfo:
                # FIXME: go to the corresponding vendor
                assert False
            else:
                # dumb device
                obj = Device(None,                                              # vendor
                             None,                                              # model
                             DeviceType(componentDeviceInfo["device_type"]),    # deviceType
                             componentDeviceInfo.get("id", "default"),          # id
                             None)                                              # offlineReason
            self._addDevice(obj)

        # add connectors
        for componentConnectorInfo in componentInfo.get("connectors", []):
            # dumb connector
            obj = Connector(ConnectorType(componentConnectorInfo["connector_type"]),    # connectorType
                            componentConnectorInfo.get("id", "default"),                # id
                            None)                                                       # offlineReason
            self._addConnector(obj)


class VendorPluginStandardDevice(Device):

    ProbeFailed = VendorPluginStandard.ProbeFailed

    def __init__(self, sysSnapshot, vendorPlugin, machineOrComponent, deviceInfo, deviceId, offlineReason):
        if "model" in deviceInfo:
            vendor = vendorPlugin.get_id()
            model = deviceInfo["model"]
        else:
            vendor = None
            model = None
        super().__init__(vendor,                                          # vendor
                         model,                                           # model
                         DeviceType(deviceInfo["device_type"]),           # deviceType
                         deviceId,                                        # id
                         offlineReason)                                   # offlineReason

        # add static methods
        for funcName, returnValue in deviceInfo.get("static_methods", {}).items():
            assert not hasattr(self, funcName)
            setattr(self, funcName, lambda o, v=returnValue: v)


class VendorPluginStandardConnector(Connector):

    ProbeFailed = VendorPluginStandard.ProbeFailed

    def __init__(self, sysSnapshot, vendorPlugin, machineOrComponent, connectorInfo, connectorId, offlineReason):
        super().__init__(ConnectorType(connectorInfo["connector_type"]),  # connectorType
                         connectorId,                                     # id
                         offlineReason)                                   # offlineReason

        # add static methods
        for funcName, returnValue in connectorInfo.get("static_methods", {}).items():
            assert not hasattr(self, funcName)
            setattr(self, funcName, lambda o, v=returnValue: v)


def _assertMachineInfo(info, modelSet):
    info = info.copy()

    assert "model" in info
    assert info["model"] not in modelSet
    info.pop("model")

    info.pop("machine_class", None)

    for deviceInfo in info.pop("devices", []):
        deviceInfo = deviceInfo.copy()

        if "vendor" in deviceInfo:
            assert "model" in deviceInfo
            deviceInfo.pop("vendor")

        deviceInfo.pop("model", None)

        assert "device_type" in deviceInfo
        deviceInfo.pop("device_type")

        deviceInfo.pop("id", None)

        deviceInfo.pop("device_class", None)

        deviceInfo.pop("description", None)     # FIXME: remove it?

        deviceInfo.pop("count", None)

        deviceInfo.pop("static_methods", None)

        assert len(deviceInfo) == 0

    for connectorInfo in info.pop("connectors", []):
        connectorInfo = connectorInfo.copy()

        assert "connector_type" in connectorInfo
        connectorInfo.pop("connector_type")

        connectorInfo.pop("id", None)

        connectorInfo.pop("connector_class", None)

        connectorInfo.pop("description", None)     # FIXME: remove it?

        connectorInfo.pop("count", None)

        connectorInfo.pop("static_methods", None)

        assert len(connectorInfo) == 0

    info.pop("static_methods", None)

    # FIXME
    # assert len(info) == 0


def _assertComponentInfo(info, modelSet):
    info = info.copy()

    assert "model" in info
    assert info["model"] not in modelSet
    info.pop("model")

    info.pop("model_name", None)

    assert "component_type" in info
    info.pop("component_type")

    info.pop("component_class", None)
    savedComponentClass = info.pop("saved_component_class", None)

    allowDumb = info.pop("allow_dumb", False)
    assert not (allowDumb and savedComponentClass is not None)

    for deviceInfo in info.pop("devices", []):
        deviceInfo = deviceInfo.copy()

        if "vendor" in deviceInfo:
            assert "model" in deviceInfo
            deviceInfo.pop("vendor")

        deviceInfo.pop("model", None)

        assert "device_type" in deviceInfo
        deviceInfo.pop("device_type")

        deviceInfo.pop("id", None)

        deviceInfo.pop("device_class", None)

        deviceInfo.pop("description", None)     # FIXME: remove it?

        deviceInfo.pop("count", None)

        deviceInfo.pop("static_methods", None)

        assert len(deviceInfo) == 0

    for connectorInfo in info.pop("connectors", []):
        connectorInfo = connectorInfo.copy()

        assert "connector_type" in connectorInfo
        connectorInfo.pop("connector_type")

        connectorInfo.pop("id", None)

        connectorInfo.pop("connector_class", None)

        connectorInfo.pop("description", None)     # FIXME: remove it?

        connectorInfo.pop("count", None)

        connectorInfo.pop("static_methods", None)

        assert len(connectorInfo) == 0

    info.pop("static_methods", None)

    assert len(info) == 0


def _assertDeviceInfo(info, modelSet):
    info = info.copy()

    assert "model" in info
    assert info["model"] not in modelSet
    info.pop("model")

    info.pop("model_name", None)

    info.pop("device_class", None)

    info.pop("static_methods", None)

    # FIXME
    # assert len(info) == 0


def _assertConnectorInfo(info, modelSet):
    info.pop("device_class", None)

    info.pop("static_methods", None)

    # FIXME
    # assert len(info) == 0


def _getClass(vendorPlugin, className):
    try:
        # className example: c3271u.Component
        idx = className.rindex(".")
        relativeModulePath = ".vendors.%s.%s" % (vendorPlugin.get_id(), className[:idx])
        className = className[idx+1:]
        return getattr(importlib.import_module(relativeModulePath, package=__package__), className)
    except ModuleNotFoundError:
        assert False
