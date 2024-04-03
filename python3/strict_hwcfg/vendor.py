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
import abc
import json
import functools
from .handy import Handy, MachineInfoFile
from .machine import Machine


class Vendor:

    def __init__(self, vendorPlugin):
        self._i = vendorPlugin

    @property
    def id(self):
        return self._i.get_id()

    @property
    def name(self):
        return self._i.get_name()

    def get_all_products(self):
        return self._i.get_all_products()


class VendorPlugin(abc.ABC):

    @abc.abstractmethod
    def get_id(self):
        pass

    @abc.abstractmethod
    def get_name(self):
        pass

    @abc.abstractmethod
    def get_all_products(self):
        pass

    @abc.abstractmethod
    def get_component(self, model, block):
        pass

    @abc.abstractmethod
    def get_device(self, model, block):
        pass

    @abc.abstractmethod
    def probe_machine(self, sys_snapshot, model=None, block=None):
        pass

    @abc.abstractmethod
    def probe_components(self, sys_snapshot):
        pass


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
        dataDict = self._products["components"]

        if (model, block) not in dataDict:
            return None
        data = dataDict[(model, block)].copy()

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
        dataDict = self._products["devices"]

        k = (model, block)
        if k not in dataDict:
            return None
        data = dataDict[k]

        deviceType = DeviceType(data["device_type"])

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

        return deviceClass(self, model, block, deviceType)

    def probe_machine(self, sys_snapshot, machine, model, block):
        # FIXME
        assert False

    def probe_components(self):
        prober = SysSnapshotProber()
        for k, data in self._products["components"].items():
            if "prober" not in data:
                continue
            model, block = k
            print(k)
            prober.add_expression(data["prober"], lambda m=model, b=block: machine.add_component(ComponentDeviceConnectorPropertiesFile.modify_component(self.get_component(m, b)), pre_ready_call=True))
        prober.evaluate(machine._sysSnapshot)


class VendorPluginUnknown(VendorPlugin):

    def get_id(self):
        return "unknown"

    def get_name(self):
        return "Unknown"

    def get_all_products(self):
        return []

    def get_component(self, model, block):
        return None

    def get_device(self, model, block):
        return None

    def probe_machine(self, sys_snapshot, model=None, block=None):
        assert model is None and block is None

        mObj = Machine(self, None, None, None, MachineInfoFile.getChassisType())

        # DIY machine have no device and connector of its own, we don't probe for them
        pass

        # DIY machine can have components from all vendors
        for vendorPlugin in VendorUtil.getVendorPlugins():
            mObj._addComponents(vendorPlugin.probe_components(sys_snapshot))

        # supplement saved components
        mObj._addComponents(ComponentsFile.get_components())

        return mObj

    def probe_components(self):
        return []


class VendorUtil:

    @functools.cache
    @staticmethod
    def getVendorNames():
        selfDir = os.path.dirname(os.path.realpath(__file__))
        vendorsDir = os.path.join(selfDir, "vendors")
        ret = [x for x in os.listdir(vendorsDir) if not x.startswith("__")]
        assert all([os.path.isdir(os.path.join(vendorsDir, x)) for x in ret])
        ret.sort()
        return ret

    @classmethod
    def getVendorPlugins(cls):
        return [cls.getVendorPlugin(x) for x in cls.getVendorNames()]

    @functools.cache
    @staticmethod
    def getVendorPlugin(vendorName):
        selfDir = os.path.dirname(os.path.realpath(__file__))
        vendorDir = os.path.join(selfDir, "vendors", vendorName)

        indexDict = None
        with open(os.path.join(vendorDir, "__index__.json")) as f:
            indexDict = json.load(f)

        if indexDict["vendor_type"] == "standard":
            return VendorPluginStandard(vendorDir, indexDict)
        elif indexDict["vendor_type"] == "custom":
            try:
                exec("from .vendors.%s import VendorPluginImpl" % (vendorName))
                return eval("VendorPluginImpl()")
            except ModuleNotFoundError:
                assert False
        else:
            assert False
