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
from .util import Expression
from .const import ComponentType, DeviceType
from .handy import Handy
from .machine import Component, Device, DumbComponent, DumbDevice


class Vendor:

    def __init__(self, vendorPluginObj):
        self._i = vendorPluginObj

    @property
    def id(self):
        return self._i.get_id()

    @property
    def name(self):
        return self._i.get_name()

    def get_all_products(self):
        return self._i.get_all_products()


def get_all_vendors():
    ret = []
    for vendorModName in VendorUtil.getVendorModuleNames():
        vendorPluginObj = VendorUtil.getVendorModule(vendorModName)
        ret.append(Vendor(vendorPluginObj))
    return ret


def get_vendor(vendor_id):
    return Vendor(VendorUtil.getVendorModule(vendor_id))


class VendorPlugin:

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
    def machine_detect(self):
        pass

    @abc.abstractmethod
    def component_get(self, model, block):
        pass

    @abc.abstractmethod
    def device_get(self, model, block):
        pass

    @abc.abstractmethod
    def fill_machine(self, machine, model, block):
        pass

    @abc.abstractmethod
    def supplement_components_and_devices(self, machine):
        pass


class VendorPluginType1(VendorPlugin):

    class _ValueProvider(Expression.ValueProvider):

        def __init__(self, sysSnapshot):
            self._sysSnapshot = sysSnapshot

            self._stage = 0
            self._cpuCoreIndex = None
            self._udevDevIndex = None
            self._bluetoothDevIndex = None
            self.next()

        def get_variables(self):
            if self._stage == 0:
                return [
                    ("cpuCore", self._sysSnapshot.get_all_cpu_cores()[self._cpuCoreIndex]),
                    ("udevDev", None),
                    ("bluetoothDev", None),
                ]
            elif self._stage == 1:
                return [
                    ("cpuCore", None),
                    ("udevDev", self._sysSnapshot.get_all_udev_devices()[self._udevDevIndex].udevDev),
                    ("bluetoothDev", None),
                ]
            elif self._stage == 2:
                return [
                    ("cpuCore", None),
                    ("udevDev", None),
                    ("bluetoothDev", self._sysSnapshot.get_all_bluetooth_devices()[self._udevBluetoothIndex]),
                ]
            else:
                assert False

        def next(self):
            while True:
                if self._stage == 0:
                    if self._cpuCoreIndex is None:
                        if len(self._sysSnapshot.get_all_cpu_cores()) > 0:
                            self._cpuCoreIndex = 0
                            return
                        else:
                            self._stage += 1
                            continue
                    else:
                        if len(self._sysSnapshot.get_all_cpu_cores()) > self._cpuCoreIndex + 1:
                            self._cpuCoreIndex += 1
                            return
                        else:
                            self._cpuCoreIndex = None
                            self._stage += 1
                            continue

                if self._stage == 1:
                    if self._udevDevIndex is None:
                        if len(self._sysSnapshot.get_all_udev_devices()) > 0:
                            self._udevDevIndex = 0
                            return
                        else:
                            self._stage += 1
                            continue
                    else:
                        if len(self._sysSnapshot.get_all_udev_devices()) > self._udevDevIndex + 1:
                            self._udevDevIndex += 1
                            if not self._sysSnapshot.get_all_udev_devices()[self._udevDevIndex].used:
                                return
                            else:
                                continue
                        else:
                            self._udevDevIndex = None
                            self._stage += 1
                            continue

                if self._stage == 2:
                    if self._bluetoothDevIndex is None:
                        if len(self._sysSnapshot.get_all_bluetooth_devices()) > 0:
                            self._bluetoothDevIndex = 0
                            return
                        else:
                            self._stage += 1
                            continue
                    else:
                        if len(self._sysSnapshot.get_all_bluetooth_devices()) > self._bluetoothDevIndex + 1:
                            self._bluetoothDevIndex += 1
                            if not self._sysSnapshot.get_all_bluetooth_devices()[self._bluetoothDevIndex].used:
                                return
                            else:
                                continue
                        else:
                            self._bluetoothDevIndex = None
                            self._stage += 1
                            continue

                assert False

        def eof(self):
            return self._stage > 2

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

    def machine_detect(self):
        # FIXME
        assert False

    def component_get(self, model, block):
        dataDict = self._products["components"]

        k = (model, block)
        if k not in dataDict:
            return None
        data = dataDict[k]

        componentType = ComponentType(data["component_type"])

        componentClass = None
        if "module" in data:
            try:
                pythonModule = data["module"]
                exec("from . import vendors.%s.%s" % (self._id, pythonModule))
                componentClass = eval("vendors.%s.%s.TheComponent" % (self._id, pythonModule))
            except ModuleNotFoundError:
                assert False
        else:
            componentClass = DumbComponent

        ret = componentClass(self, model, block, componentType)
        return ret

    def device_get(self, model, block):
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
                exec("from . import vendors.%s.%s" % (self._id, pythonModule))
                deviceClass = eval("vendors.%s.%s.TheDevice" % (self._id, pythonModule))
            except ModuleNotFoundError:
                assert False
        else:
            deviceClass = DumbDevice

        ret = deviceClass(self, model, block, deviceType)
        return ret

    def fill_machine(self, machine, model, block):
        # FIXME
        assert False

    def supplement_components_and_devices(self, machine):
        for k, data in self._products["components"].items():
            if "prober" not in data:
                continue
            model, block = k
            exprObj = Expression(data["prober"])
            valueProvider = self._ValueProvider(machine._sysSnapshot)
            while True:
                if exprObj.evaluate(exprObj, valueProvider):
                    machine.add_component(self.component_get(model, block))
                else:
                    valueProvider.next()

        for k, data in self._products["devices"].items():
            if "prober" not in data:
                continue
            model, block = k
            exprObj = Expression(data["prober"])
            valueProvider = self._ValueProvider(machine._sysSnapshot)
            while True:
                if exprObj.evaluate(exprObj, valueProvider):
                    machine.add_device(self.device_get(model, block))
                else:
                    valueProvider.next()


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

    @functools.cache
    @staticmethod
    def getVendorModuleNames():
        return ["vendors.%s" % (x) for x in Handy.getVendorNames()]

    @staticmethod
    def getVendorModule(vendorName):
        selfDir = os.path.dirname(os.path.realpath(__file__))
        vendorDir = os.path.join(selfDir, "vendors", vendorName)

        indexDict = None
        with open(os.path.join(vendorDir, "__index__.json")) as f:
            indexDict = json.load(f)

        if indexDict.get("vendor_type", None) == "type1":
            return VendorPluginType1(vendorDir, indexDict)
        else:
            try:
                exec("from .vendors.%s import VendorPluginImpl" % (vendorName))
                return eval("VendorPluginImpl()")
            except ModuleNotFoundError:
                assert False
