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


class VendorPluginSimple(VendorPlugin):

    def __init__(self, vendor_dir):
        self._dir = vendor_dir

        self._id = None
        self._name = None
        with open(os.path.join(self._dir, "vendor.json")) as f:
            data = json.load(f)
            self._id = data["vendor_id"]
            self._name = data["vendor_name"]

    def get_id(self):
        return self._id

    def get_name(self):
        return self._name

    def get_all_products(self):
        ret = []
        for fullfn in glob.glob(os.path.join(self._dir, '**/*.json'), recursive=True):
            tlist = Util.filenameRemoveExt(os.path.basename(fullfn)).split(".")
            if len(tlist) == 2:
                ret.append((tlist[0], tlist[1]))
            elif len(tlist) == 1:
                ret.append((tlist[0], None))
            else:
                assert False
        return ret

    def machine_detect(self):
        return None

    def machine_get(self, model, block):
        return None

    def component_probe(self, detected_components):
        matcherDict = {}                                # {matcher: (model, block)}
        with open(os.path.join(self._dir, "component-matcher-cache.json")) as f:
            matcherDict = json.load(f)

        for 




    def component_get(self, model, block):
        assert block is None

        data = None
        for fullfn in glob.glob(os.path.join(self._dir, '**/%s.json' % (model)), recursive=True):
            with open(fullfn) as f:
                tdata = json.load(f)
                if "component_type" in tdata:
                    data = tdata
                    break
        if data is None:
            return None

        devList = []
        for d in data.pop("devices", []):
            if "vendor" in d:
                obj = Handy.getVendorModule(d.pop("vendor")).device_get(d.pop("model"), d.pop("block", None))
            else:
                obj = Device(None, None, None, d.pop("device_type"), Matcher(d.pop("match_expr")) if "match_expr" in d else None)
            if "default_offline_reason" in d:
                obj.set_default_offline_reason(d.pop("default_offline_reason"), pre_ready_call=True)
            assert len(d) == 0
            devList.append(obj)

        ret = Component(self._id, model, block, data.pop("component_type"), devList, Matcher(data.pop("match_expr")) if "match_expr" in data else None)
        if "is_peripheral" in data:
            ret.set_peripheral(data.pop("is_peripheral"), pre_ready_call=True)
        if "default_offline_reason" in data:
            ret.set_default_offline_reason(data.pop("default_offline_reason"), pre_ready_call=True)

        assert len(data) == 0
        return ret

    def device_detect(self, device):
        assert False

    def device_get(self, model, block):
        assert block is None

        data = None
        for fullfn in glob.glob(os.path.join(self._dir, '**/%s.json' % (model)), recursive=True):
            with open(fullfn) as f:
                tdata = json.load(f)
                if "device_type" in tdata:
                    data = tdata
                    break
        if data is None:
            return None

        obj = Device(self._id, model, block, d.pop("device_type"), Matcher(d.pop("match_expr")) if "match_expr" in d else None)

        if "default_offline_reason" in d:
            obj._setDefaultOfflineReason(d.pop("default_offline_reason"))

        assert len(d) == 0
        return obj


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

