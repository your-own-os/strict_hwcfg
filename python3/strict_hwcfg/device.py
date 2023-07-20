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


from .vendor import Vendor, VendorUtil


class Device:

    def __init__(self, vendorObjPlugin, model, block, serialNumber):
        super().__init__()

        self._innerVendorObj = vendorObjPlugin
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

    @property
    def device_name(self):
        pass

    def get_interfaces(self):
        pass

    def get_interface_description(self):
        pass

    def set_description(self, description):
        pass

    def set_description_for_interface(self):
        pass


class Peripheral:

    def __init__(self, parent, name, vendor, model, block, serialNumber, bRemovable):
        self._parent = parent

        self._name = None
        self._vendor = None
        self._model = None
        self._block = None
        self._serialNumber = None
        self._bRemovable = None

    @property
    def peripheral_name(self):
        return self._name

    @property
    def vendor(self):
        return self._vendor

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

    def is_removable(self):
        return self._bRemovable

    def is_online(self):
        tlist = self._parent._context.list_devices(tag="seat", ID_PERIPHERAL_NAME=self._name)
        if len(tlist) == 0:
            return False
        elif len(tlist) == 1:
            return True
        else:
            assert False
    
    def get_device(self):
        pass
