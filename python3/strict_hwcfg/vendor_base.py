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
    def getVendorPlugin(vendorName):
        if vendorName == "unknown":
            from .vendor_plugin_unknown import VendorPluginUnknown
            return VendorPluginUnknown()

        selfDir = os.path.dirname(os.path.realpath(__file__))
        vendorDir = os.path.join(selfDir, "vendors", vendorName)

        indexDict = None
        with open(os.path.join(vendorDir, "__index__.json")) as f:
            indexDict = json.load(f)

        if indexDict["plugin_type"] == "standard":
            from .vendor_plugin_standard import VendorPluginStandard
            return VendorPluginStandard(vendorDir, indexDict)

        if indexDict["plugin_type"] == "custom":
            try:
                exec("from .vendors.%s import VendorPluginImpl" % (vendorName))
                return eval("VendorPluginImpl()")
            except ModuleNotFoundError:
                assert False

        assert False
