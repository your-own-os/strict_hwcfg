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


import abc
from .const import ComponentType, DeviceType
from .handy import Handy, SysSnapshotProber, ComponentDeviceFile
from .machine import DumbComponent, DumbDevice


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
    for vendorModName in Handy.getVendorModuleNames():
        vendorPluginObj = Handy.getVendorModule(vendorModName)
        ret.append(Vendor(vendorPluginObj))
    return ret


def get_vendor(vendor_id):
    return Vendor(Handy.getVendorModule(vendor_id))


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
        return None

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
                exec("from .vendors.%s.%s import TheComponent" % (self._id, pythonModule))
                componentClass = eval("TheComponent")
            except ModuleNotFoundError:
                assert False
        else:
            componentClass = DumbComponent

        return componentClass(self, model, block, componentType)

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
                exec("from .vendors.%s.%s import TheDevice" % (self._id, pythonModule))
                deviceClass = eval("TheDevice")
            except ModuleNotFoundError:
                assert False
        else:
            deviceClass = DumbDevice

        return deviceClass(self, model, block, deviceType)

    def fill_machine(self, machine, model, block):
        # FIXME
        assert False

    def supplement_components_and_devices(self, machine):
        prober = SysSnapshotProber(machine._sysSnapshot)
        for k, data in self._products["components"].items():
            if "prober" not in data:
                continue
            model, block = k
            prober.add_expression(data["prober"], lambda m=model, b=block: machine.add_component(ComponentDeviceFile.modify_component(self.component_get(m, b)), pre_ready_call=True))
        prober.evaluate()

        prober = SysSnapshotProber(machine._sysSnapshot)
        for k, data in self._products["devices"].items():
            if "prober" not in data:
                continue
            model, block = k
            prober.add_expression(data["prober"], lambda m=model, b=block: machine.add_device(ComponentDeviceFile.modify_device(self.device_get(m, b)), pre_ready_call=True))
        prober.evaluate()
