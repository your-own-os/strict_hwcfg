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



def get_device(dev_path):
    for vendorModName in VendorUtil.getVendorModuleNames():
        vendorObj = VendorUtil.getVendorModule(vendorModName)
        ret = vendorObj.device_detect(dev_path)
        if ret is not None:
            return ret
    return None


class Device:

    def __init__(self, innerVendorObj, model, block, serialNumber):
        super().__init__()

        self._innerVendorObj = innerVendorObj
        self._model = model
        self._block = block                     # can be None
        self._serialNumber = serialNumber       # can be None

    @property
    def vendor(self):
        return Vendor(self._innerVendorObj)

    @property
    def model(self):
        return self._model

    @property
    def block(self):
        # block are sub-model that are not known to ordinal customers, it's optional
        return self._block

    @property
    def serial_number(self):
        return self._serialNumber


class PeripheralInfo:

    def __init__(self, user_id, user_name):
        if user_id is None:
            assert user_name is None
            self._userId = None
            self._cfgFileList = [
                "/etc/strict_hwcfg/peripherals.json",
            ]
        else:
            self._userId = user_id
            self._userName = user_name
            self._cfgFileList = [
                "/etc/strict_hwcfg/peripherals.json",
                "/home/%s/.config/strict_hwcfg/peripherals.json" % (user_name),
            ]
        
    def get_all_records(self):
        ret = dict()
        for cfgFile in self._cfgFileList:
            if os.path.exists(cfgFile):
                with open(cfgFile) as f:
                    ret.update(json.load(f))
        return ret

    def add_record(self, match, label):
        pass

    def remove_record(self, match):
        pass

    def remove_all_records(self):
        for cfgFile in reversed(self._cfgFileList):
            if os.path.exists(cfgFile):
                os.unlink(cfgFile)
