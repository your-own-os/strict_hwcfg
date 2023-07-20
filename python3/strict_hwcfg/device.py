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


import enum
from .vendor import Vendor, VendorUtil




"""
self.hwDict example:
{
    "mobo": {
        "vendor": "Asrock",
        "model": "X399 Fatality Professional Gaming",
    },
    "cpu": {
        "vendor": "Intel",
        "model": "i7-4600U",
        "cores": 4,
    },
    "memory: {
        "size": 16,             # in GiB
    },
    "gpu": {


    },
    "worker-gpu": {


    },
    "fan": {
        "only-fan": {
            "model": "Embedded",
            "power": "weak",
        },
    }

}
"""

class DeviceType(enum.Enum):

    MOTHER_BOARD = enum.auto()
    CPU = enum.auto()
    MEMORY = enum.auto()
    GRAPHICS_CARD = enum.auto()
    COMPUTING_CARD = enum.auto()
    SOUND_CARD = enum.auto()
    FIXED_DISK = enum.auto()
    FAN = enum.auto()
    PUMP = enum.auto()


class Device:

    def __init__(self, vendorPlugin, model, block, serialNumber):
        super().__init__()

        self._vendorPlugin = vendorPlugin
        self._model = model
        self._block = block                     # can be None
        self._serialNumber = serialNumber       # can be None

    @property
    def name(self):
        pass

    @property
    def vendor(self):
        return self._vendorPlugin.get_id()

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

    def get_interfaces(self):
        pass

    def get_interface_name(self):
        pass

    def set_name(self, name):
        pass

    def set_name_for_interface(self):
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
    def name(self):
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
