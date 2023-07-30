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
    def machine_get(self, model, block):
        pass

    @abc.abstractmethod
    def component_probe(self, detected_components):
        pass

    @abc.abstractmethod
    def component_get(self, model, block):
        pass

    @abc.abstractmethod
    def device_detect(self, device):
        pass

    @abc.abstractmethod
    def device_get(self, model, block):
        pass


def get_all_vendors():
    ret = []
    for vendorModName in VendorUtil.getVendorModuleNames():
        vendorObj = VendorUtil.getVendorModule(vendorModName)
        ret.append(Vendor(vendorObj))
    return ret


def get_vendor(vendor_id):
    for vendorModName in VendorUtil.getVendorModuleNames():
        vendorObj = VendorUtil.getVendorModule(vendorModName)
        if vendor_id == vendorObj.get_id():
            return Vendor(vendorObj)
    return None


class VendorUtil:

    @staticmethod
    def getVendorNames():
        selfDir = os.path.dirname(os.path.realpath(__file__))
        ret = []
        for fn in os.listdir(selfDir):
            if fn.startswith("vendor_"):
                ret.append(fn.replace("vendor_"))
        return sorted(ret)

    @staticmethod
    def getVendorModuleNames():
        selfDir = os.path.dirname(os.path.realpath(__file__))
        ret = []
        for fn in os.listdir(selfDir):
            if fn.startswith("vendor_"):
                ret.append(fn)
        return sorted(ret)

    @staticmethod
    def getVendorModule(vendorName):
        try:
            exec("from . import vendor_%s" % vendorName)
            return eval("vendor_%s.VendorPluginImpl" % vendorName)
        except ModuleNotFoundError:
            assert False

    @staticmethod
    def modName2vendorName(modName):
        assert modName.startswith("vendor_")
        return modName[len("vendor_"):].replace("_", "-")

    @staticmethod
    def vendorName2modName(vendorName):
        return "vendor_" + vendorName.replace("-", "_")
