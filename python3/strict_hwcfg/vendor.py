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


class Vendor:

    def __init__(self, internalVendor):
        self._i = internalVendor

    @property
    def id(self):
        return self._i.get_id()

    @property
    def name(self):
        return self._i.get_name()

    def get_all_products(self):
        return self._i.get_all_products()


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

    def __init__(self, vendor_dir):
        self._dir = vendor_dir

        data = None
        with open(os.path.join(self._dir, "__index__.json")) as f:
            data = json.load(f)

        self._id = data["vendor_id"]

        self._name = data["vendor_name"]

        self._products = {
            "machines": dict(),
            "components": dict(),
            "devices": dict(),
        }
        for category, dataDict in self._products.items():
            if category not in data:
                continue
            for model, blockDict in data[category].items():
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

        componentType = ComponentType(dataDict[k]["component_type"])

        componentClass = None
        if "module" in dataDict[k]:
            try:
                pythonModule = dataDict[k]["module"]
                exec("from . import vendor_%s.%s" % (self._id, pythonModule))
                componentClass = eval("vendor_%s.%s.TheComponent" % (self._id, pythonModule))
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

        deviceType = DeviceType(dataDict[k]["device_type"])

        deviceClass = None
        if "module" in dataDict[k]:
            try:
                pythonModule = dataDict[k]["module"]
                exec("from . import vendor_%s.%s" % (self._id, pythonModule))
                componentClass = eval("vendor_%s.%s.TheDevice" % (self._id, pythonModule))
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







        matcherDict = {}                                # {matcher: (model, block)}
        with open(os.path.join(self._dir, "component-matcher-cache.json")) as f:
            matcherDict = json.load(f)

        for 


def get_all_vendors():
    ret = []
    for vendorModName in VendorUtil.getVendorModuleNames():
        vendorPluginObj = VendorUtil.getVendorModule(vendorModName)
        ret.append(Vendor(vendorPluginObj))
    return ret


def get_vendor(vendor_id):
    for vendorModName in VendorUtil.getVendorModuleNames():
        vendorPluginObj = VendorUtil.getVendorModule(vendorModName)
        if vendor_id == vendorPluginObj.get_id():
            return Vendor(vendorPluginObj)
    return None

