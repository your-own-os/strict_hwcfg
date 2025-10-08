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
import json
import platform
import functools
import importlib
from .errors import ConfigError
from .types import MachineType, ComponentType, DeviceType, ConnectorType, OfflineReason
from .handy import MachineInfoFile
from .machine import Machine, Component, Device, Connector


class VendorUtil:

    @functools.cache
    @staticmethod
    def getVendorNames():
        selfDir = os.path.dirname(os.path.realpath(__file__))
        vendorsDir = os.path.join(selfDir, "vendors")
        ret = [x for x in os.listdir(vendorsDir) if not x.startswith("_")]      # excludes "_unknown" and "__init__.py"
        assert all([os.path.isdir(os.path.join(vendorsDir, x)) for x in ret])
        ret.sort()
        return ret

    @functools.cache
    @staticmethod
    def getVendorImpl(vendorName):
        vendorDir = None
        if True:
            selfDir = os.path.dirname(os.path.realpath(__file__))
            realVendorName = vendorName if vendorName != "unknown" else "_unknown"
            vendorDir = os.path.join(selfDir, "vendors", realVendorName)

        indexDict = None
        try:
            with open(os.path.join(vendorDir, "__index__.json")) as f:
                indexDict = json.load(f)
        except FileNotFoundError:
            raise ValueError('invalid vendor "%s"' % (vendorName))

        from .vendor import VendorImpl
        return VendorImpl(vendorDir, indexDict)


class Vendor:

    def __init__(self, vendorImpl):
        self._i = vendorImpl

    @property
    def id(self):
        return self._i.get_id()

    @property
    def name(self):
        return self._i.get_name()

    def get_all_products(self):
        return self._i.get_all_products()


class VendorImpl:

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
        assert model is None    # FIXME: it is complex to filter by model, must create object and relase it if id not match

        for machineInfo in self._products["machines"]:
            if "machine_class" in machineInfo:
                clazz = _getClass(self, VendorImplMachine, machineInfo["machine_class"])
                try:
                    return clazz(sys_snapshot, self, machineInfo)
                except self.ProbeFailed:
                    pass
            else:
                return VendorImplMachine(sys_snapshot, self, machineInfo)
        return None

    def probe_machine_components(self, sys_snapshot, model=None, id=None):
        assert id is None   # FIXME: it is complex to filter by id, must create object and relase it (clear use_component) if id not match

        ret = []

        for componentInfo in self._products["components"]:
            if model is not None and componentInfo["model"] != model:
                continue

            # smart component
            if "component_class" in componentInfo:
                clazz = _getClass(self, VendorImplComponent, componentInfo["component_class"])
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
                    except self.ProbeFailed:
                        # keep probing until failure, which means no more component left
                        break

            # saved component
            if "saved_component_class" in componentInfo:
                if componentInfo["saved_component_class"] == "default":
                    clazz = VendorImplSavedComponent
                else:
                    clazz = _getClass(self, VendorImplSavedComponent, componentInfo["saved_component_class"])
                for c in sys_snapshot.saved.query_components([lambda x: x.data["vendor"] == self.get_id() and x.data["model"] == componentInfo["model"]]):
                    ret.append(clazz(self, componentInfo, c.data))
                    sys_snapshot.saved.use_component(c)

            # dumb component
            for c in sys_snapshot.dumb.query_components([lambda x: x.data["vendor"] == self.get_id() and x.data["model"] == componentInfo["model"]]):
                if "component_class" in componentInfo:
                    if "dumb_component_class" in componentInfo:
                        if componentInfo["dumb_component_class"] == "default":
                            clazz = VendorImplDumbComponent
                        else:
                            clazz = _getClass(self, VendorImplDumbComponent, componentInfo["dumb_component_class"])
                    else:
                        raise ConfigError("invalid dumb component found")
                else:
                    clazz = VendorImplDumbComponent
                ret.append(clazz(self, componentInfo, c.data))
                sys_snapshot.dumb.use_component(c)

        return ret

    def probe_machine_devices(self, sys_snapshot, model=None, id=None):
        pass

    def probe_component_devices(self, sys_snapshot, componnet_id, model=None, id=None):
        pass


class VendorImplMachine(Machine):

    ProbeFailed = VendorImpl.ProbeFailed

    def __init__(self, sysSnapshot, vendorImpl, machineInfo, machineType=None, serial=None):
        if machineType is None:
            machineType = MachineType(machineInfo["machine_type"])

        # create instance
        super().__init__(vendorImpl.get_id(),                         # vendor
                         machineInfo["model"],                        # model
                         serial,                                      # serial
                         machineType,                                 # machineType
                         platform.machine())                          # arch

        # add components
        for vendorName in VendorUtil.getVendorNames() + ["unknown"]:
            for c in VendorUtil.getVendorImpl(vendorName).probe_machine_components(sysSnapshot):
                self._addComponent(c)

        # add devices
        for machineDeviceInfo in machineInfo.get("devices", []):
            if "count" in machineDeviceInfo:
                for i in range(0, machineDeviceInfo["count"]):
                    # reference to other deviceInfo
                    # or
                    # use inline deviceInfo
                    if "vendor" in machineDeviceInfo:
                        realVendorImpl = VendorUtil.getVendorImpl(machineDeviceInfo["vendor"])
                        realMachineDeviceInfo = realVendorImpl.get_device_info(machineDeviceInfo["model"])
                    else:
                        realVendorImpl = vendorImpl
                        realMachineDeviceInfo = machineDeviceInfo

                    # smart device
                    # or
                    # dumb device
                    if "device_class" in realMachineDeviceInfo:
                        clazz = _getClass(realVendorImpl, VendorImplDevice, realMachineDeviceInfo["device_class"])
                        obj = clazz(sysSnapshot, realVendorImpl, self, realMachineDeviceInfo, i)
                    else:
                        obj = Device(None,                                                          # vendor
                                     None,                                                          # model
                                     DeviceType(realMachineDeviceInfo["device_type"]),              # deviceType
                                     realMachineDeviceInfo.get("id", str(i)),                       # id, FIMXE, componentConnectInfo["id"] should have like %d
                                     None)                                                          # offlineReason

                    self._addDevice(obj)
            else:
                # reference to other deviceInfo
                # or
                # use inline deviceInfo
                if "vendor" in machineDeviceInfo:
                    realVendorImpl = VendorUtil.getVendorImpl(machineDeviceInfo["vendor"])
                    realMachineDeviceInfo = realVendorImpl.get_device_info(machineDeviceInfo["model"])
                else:
                    realVendorImpl = vendorImpl
                    realMachineDeviceInfo = machineDeviceInfo

                # smart device
                # or
                # dumb device
                if "device_class" in realMachineDeviceInfo:
                    clazz = _getClass(realVendorImpl, VendorImplDevice, realMachineDeviceInfo["device_class"])
                    obj = clazz(sysSnapshot, realVendorImpl, self, realMachineDeviceInfo)
                else:
                    obj = Device(None,                                                              # vendor
                                 None,                                                              # model
                                 DeviceType(realMachineDeviceInfo["device_type"]),                  # deviceType
                                 realMachineDeviceInfo.get("id", "default"),                        # id
                                 None)                                                              # offlineReason

                self._addDevice(obj)

        # add connectors
        for machineConnectorInfo in machineInfo.get("connectors", []):
            # dumb connector
            obj = Connector(ConnectorType(machineConnectorInfo["connector_type"]),    # connectorType
                            machineConnectorInfo.get("id", "default"),                # id
                            None)                                                     # offlineReason
            self._addConnector(obj)

        # add property methods for machine
        for funcName, returnValue in machineInfo.get("property_methods", {}).items():
            assert not hasattr(self, funcName)
            setattr(self, funcName, lambda v=returnValue: v)


class VendorImplComponent(Component):

    ProbeFailed = VendorImpl.ProbeFailed

    def __init__(self, sysSnapshot, vendorImpl, componentInfo, serial, id, offlineReason, saveInfo):
        # create instance
        super().__init__(vendorImpl.get_id(),                             # vendor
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
                    # reference to other deviceInfo
                    # or
                    # use inline deviceInfo
                    if "vendor" in componentDeviceInfo:
                        realVendorImpl = VendorUtil.getVendorImpl(componentDeviceInfo["vendor"])
                        realComponentDeviceInfo = realVendorImpl.get_device_info(componentDeviceInfo["model"])
                    else:
                        realVendorImpl = vendorImpl
                        realComponentDeviceInfo = componentDeviceInfo

                    # smart device
                    # or
                    # dumb device
                    if "device_class" in realComponentDeviceInfo:
                        clazz = _getClass(realVendorImpl, VendorImplDevice, realComponentDeviceInfo["device_class"])
                        obj = clazz(sysSnapshot, realVendorImpl, self, realComponentDeviceInfo, i)
                    else:
                        obj = Device(None,                                                               # vendor
                                     None,                                                               # model
                                     DeviceType(realComponentDeviceInfo["device_type"]),                 # deviceType
                                     realComponentDeviceInfo.get("id", str(i)),                          # id, FIMXE, componentConnectInfo["id"] should have like %d
                                     None if self.is_online() else OfflineReason.POWER_OFF)              # offlineReason

                    self._addDevice(obj)
            else:
                # reference to other deviceInfo
                # or
                # use inline deviceInfo
                if "vendor" in componentDeviceInfo:
                    realVendorImpl = VendorUtil.getVendorImpl(componentDeviceInfo["vendor"])
                    realComponentDeviceInfo = realVendorImpl.get_device_info(componentDeviceInfo["model"])
                else:
                    realVendorImpl = vendorImpl
                    realComponentDeviceInfo = componentDeviceInfo

                # smart device
                # or
                # dumb device
                if "device_class" in realComponentDeviceInfo:
                    clazz = _getClass(realVendorImpl, VendorImplDevice, realComponentDeviceInfo["device_class"])
                    obj = clazz(sysSnapshot, realVendorImpl, self, realComponentDeviceInfo)
                else:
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
                    # smart connector
                    # or
                    # dumb connector
                    if "connector_class" in componentConnectorInfo:
                        clazz = _getClass(vendorImpl, VendorImplConnector, componentConnectorInfo["connector_class"])
                        obj = clazz(sysSnapshot, vendorImpl, self, componentConnectorInfo, i)
                    else:
                        obj = Connector(ConnectorType(componentConnectorInfo["connector_type"]),            # connectorType
                                        componentConnectorInfo.get("id", str(i)),                           # id, FIMXE, componentConnectInfo["id"] should have like %d
                                        None if self.is_online() else OfflineReason.POWER_OFF)              # offlineReason

                    self._addConnector(obj)
            else:
                # smart connector
                # or
                # dumb connector
                if "connector_class" in componentConnectorInfo:
                    clazz = _getClass(vendorImpl, VendorImplConnector, componentConnectorInfo["connector_class"])
                    obj = clazz(sysSnapshot, vendorImpl, self, componentConnectorInfo)
                else:
                    obj = Connector(ConnectorType(componentConnectorInfo["connector_type"]),            # connectorType
                                    componentConnectorInfo.get("id", "default"),                        # id
                                    None if self.is_online() else OfflineReason.POWER_OFF)              # offlineReason
                self._addConnector(obj)

        # add property methods for component
        for funcName, returnValue in componentInfo.get("property_methods", {}).items():
            assert not hasattr(self, funcName)
            setattr(self, funcName, lambda v=returnValue: v)


class VendorImplSavedComponent(Component):

    def __init__(self, vendorImpl, componentInfo, savedComponentData, offlineReason=OfflineReason.UNKNOWN):
        # create instance
        super().__init__(vendorImpl.get_id(),                             # vendor
                         componentInfo["model"],                            # model
                         savedComponentData.get("serial", None),            # serial
                         ComponentType(componentInfo["component_type"]),    # componentType
                         savedComponentData.get("id", "default"),           # id
                         offlineReason,                                     # offlineReason
                         savedComponentData["save_info"])                   # saveInfo


class VendorImplDumbComponent(Component):

    ProbeFailed = VendorImpl.ProbeFailed

    def __init__(self, vendorImpl, componentInfo, dumbComponentData):
        # create instance
        super().__init__(vendorImpl.get_id(),                             # vendor
                         componentInfo["model"],                            # model
                         dumbComponentData.get("serial", None),             # serial
                         ComponentType(componentInfo["component_type"]),    # componentType
                         dumbComponentData.get("id", "default"),            # id
                         None,                                              # offlineReason
                         None)                                              # saveInfo

        # add devices
        for componentDeviceInfo in componentInfo.get("devices", []):
            if "vendor" in componentDeviceInfo:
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
            obj = Connector(ConnectorType(componentConnectorInfo["connector_type"]),    # connectorType
                            componentConnectorInfo.get("id", "default"),                # id
                            None)                                                       # offlineReason
            self._addConnector(obj)


class VendorImplDevice(Device):

    ProbeFailed = VendorImpl.ProbeFailed

    def __init__(self, sysSnapshot, vendorImpl, machineOrComponent, deviceInfo, id, offlineReason):
        if "model" in deviceInfo:
            vendor = vendorImpl.get_id()
            model = deviceInfo["model"]
        else:
            vendor = None
            model = None
        super().__init__(vendor,                                          # vendor
                         model,                                           # model
                         DeviceType(deviceInfo["device_type"]),           # deviceType
                         id,                                              # id
                         offlineReason)                                   # offlineReason

        # add property methods
        for funcName, returnValue in deviceInfo.get("property_methods", {}).items():
            assert not hasattr(self, funcName)
            setattr(self, funcName, lambda v=returnValue: v)


class VendorImplConnector(Connector):

    ProbeFailed = VendorImpl.ProbeFailed

    def __init__(self, sysSnapshot, vendorImpl, machineOrComponent, connectorInfo, id, offlineReason):
        super().__init__(ConnectorType(connectorInfo["connector_type"]),  # connectorType
                         id,                                              # id
                         offlineReason)                                   # offlineReason

        # add property methods
        for funcName, returnValue in connectorInfo.get("property_methods", {}).items():
            assert not hasattr(self, funcName)
            setattr(self, funcName, lambda v=returnValue: v)


def _assertMachineInfo(info, modelSet):
    info = info.copy()

    x = info.pop("model")
    assert x not in modelSet
    info.pop("model_name", None)

    info.pop("machine_type")

    machineClass = info.pop("machine_class")

    for componentInfo in info.pop("components", []):
        componentInfo = componentInfo.copy()

        componentInfo.pop("vendor")
        componentInfo.pop("model")

        assert len(componentInfo) == 0

    for deviceInfo in info.pop("devices", []):
        deviceInfo = deviceInfo.copy()

        if "vendor" in deviceInfo:
            deviceInfo.pop("vendor")
            deviceInfo.pop("model")
        else:
            # inline device
            deviceInfo.pop("device_type")
            deviceInfo.pop("id", None)

            deviceClass = deviceInfo.pop("device_class", None)
            if deviceClass is not None:
                # for inline device, deviceClass must be in the same package as the machineClass
                assert deviceClass.split(".")[0] == machineClass.split(".")[0]
            else:
                # this is a dumb device if "device_class" property is not set, and uses the default dumb device class
                pass

            deviceInfo.pop("description", None)
            deviceInfo.pop("property_methods", None)

        deviceInfo.pop("count", None)

        deviceInfo.pop("comment", None)

        assert len(deviceInfo) == 0

    for connectorInfo in info.pop("connectors", []):
        connectorInfo = connectorInfo.copy()

        # all connectors are inline
        connectorInfo.pop("connector_type")
        connectorInfo.pop("id", None)

        connectorClass = connectorInfo.pop("connector_class", None)
        if connectorClass is not None:
            # for inline connector, connectorClass must be in the same package as the machineClass
            assert connectorClass.split(".")[0] == machineClass.split(".")[0]
        else:
            # this is a dumb connector if "connector_class" property is not set, and uses the default dumb connector class
            pass

        connectorInfo.pop("description", None)
        connectorInfo.pop("property_methods", None)

        connectorInfo.pop("count", None)

        connectorInfo.pop("comment", None)

        assert len(connectorInfo) == 0

    info.pop("property_methods", None)

    info.pop("comment", None)

    assert len(info) == 0


def _assertComponentInfo(info, modelSet):
    info = info.copy()

    x = info.pop("model")
    assert x not in modelSet
    info.pop("model_name", None)

    info.pop("component_type")

    componentClass = info.pop("component_class", None)
    if componentClass is not None:
        # only with "saved_component_class" property set, we are able to save this component, "saved_component_class" property can have value "default" or a class identifier
        info.pop("saved_component_class", None)
        # only with "dumb_component_class" property set, this component are able to be a dumb component, "dumb_component_class" property can have value "default" or a class identifier
        dumbComponentClass = info.pop("dumb_component_class", None)
    else:
        # when "component_class" is not set, this component can't be saved, and is a dumb component which uses the default dumb component class
        dumbComponentClass = None

    for deviceInfo in info.pop("devices", []):
        deviceInfo = deviceInfo.copy()

        if "vendor" in deviceInfo:
            deviceInfo.pop("vendor")
            deviceInfo.pop("model")
            # this device must be able to be a dumb device when component is able to be a dumb component, but we are not able to check here
        else:
            # inline device
            deviceInfo.pop("device_type")
            deviceInfo.pop("id", None)

            deviceClass = deviceInfo.pop("device_class", None)
            if deviceClass is not None:
                # smart device must not be in dumb component
                assert componentClass is not None
                # for inline device, deviceClass must be in the same package as the componentClass
                assert deviceClass.split(".")[0] == componentClass.split(".")[0]
                # this device must be able to be a dumb device when component is able to be a dumb component, "dumb_device_class" property can have value "default" or a class identifier
                if dumbComponentClass is not None:
                    deviceInfo.pop("dumb_device_class")
            else:
                # this is a dumb device if "device_class" property is not set, and uses the default dumb device class
                pass

            deviceInfo.pop("description", None)
            deviceInfo.pop("property_methods", None)

        deviceInfo.pop("count", None)

        deviceInfo.pop("comment", None)

        assert len(deviceInfo) == 0

    for connectorInfo in info.pop("connectors", []):
        connectorInfo = connectorInfo.copy()

        # all connectors are inline
        connectorInfo.pop("connector_type")
        connectorInfo.pop("id", None)

        connectorClass = connectorInfo.pop("connector_class", None)
        if connectorClass is not None:
            # smart connector must not be in dumb component
            assert componentClass is not None
            # for inline connector, connectorClass must be in the same package as the componentClass
            assert connectorClass.split(".")[0] == componentClass.split(".")[0]
            # this connector must be able to be a dumb connector when component is able to be a dumb component, "dumb_connector_class" property can have value "default" or a class identifier
            if dumbComponentClass is not None:
                deviceInfo.pop("dumb_connector_class")
        else:
            # this is a dumb connector if "connector_class" property is not set, and uses the default dumb connector class
            pass

        connectorInfo.pop("description", None)
        connectorInfo.pop("property_methods", None)

        connectorInfo.pop("count", None)

        connectorInfo.pop("comment", None)

        assert len(connectorInfo) == 0

    info.pop("property_methods", None)

    info.pop("comment", None)

    assert len(info) == 0


def _assertDeviceInfo(info, modelSet):
    info = info.copy()

    x = info.pop("model")
    assert x not in modelSet
    info.pop("model_name", None)

    info.pop("device_type")

    deviceClass = info.pop("device_class", None)
    if deviceClass is not None:
        # only with "dumb_device_class" property set, this device can be a dumb device (so that can be used in dumb component), "dumb_device_class" property can have value "default" or a class identifier
        info.pop("dumb_device_class", None)
    else:
        # when "device_class" is not set, this device is a dumb device which uses the default dumb device class
        pass

    info.pop("property_methods", None)

    info.pop("comment", None)

    assert len(info) == 0


def _getClass(vendorImpl, baseClass, className):
    ret = None

    try:
        # className example: c3271u.Component
        idx = className.rindex(".")
        relativeModulePath = ".vendors.%s.%s" % (vendorImpl.get_id(), className[:idx])
        className = className[idx+1:]
        ret = getattr(importlib.import_module(relativeModulePath, package=__package__), className)
    except ModuleNotFoundError:
        assert False

    assert issubclass(ret, baseClass)
    return ret
