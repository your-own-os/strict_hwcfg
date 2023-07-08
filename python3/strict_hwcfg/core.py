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
from .util import Util
from .handy import Handy, SeatHandy


class MachineUsage:

    OFFICE = 1
    DEVELOPMENT = 2
    ROUTER = 3
    GAMING = 4

    MINING_BITCOIN = 5
    MINING_ETH = 6
    MINING_XMR = 7
    DATABASE_SERVICE_MARIADB = 8
    DATABASE_SERVICE_MONGODB = 9


class Machine(abc.ABC):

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

    TYPE_COMPUTER = 1
    TYPE_LAPTOP = 2
    TYPE_TABLET = 3
    TYPE_HANDSET = 4
    TYPE_HEADLESS = 5

    def __init__(self):
        self._seatCfgDict = SeatHandy.readSeatCfg()

    @property
    @abc.abstractmethod
    def machine_type(self):
        pass

    # FIXME: name is bad
    @property
    @abc.abstractmethod
    def usage(self):
        pass

    def get_system_devices(self):
        pass

    def get_peripheral_interfaces(self):
        pass

    def get_peripheral_devices(self):
        pass

    # FIXME?
    def get_device_tree(self):
        pass

    def get_seat_names(self):
        # we use seat order in config
        return self._seatCfgDict.keys()

    def get_seat(self, seat_name):
        return self._seatCfgDict[seat_name]

    def generate_udev_rules(self):
        ret = dict()
        ret.update(SeatHandy.generateUdevRules(self._seatCfgDict))
        return ret


class BrandedMachine(Machine):

    def __init__(self, innerVendorObj, model, block, serialNumber):
        super().__init__()

        self._innerVendorObj = innerVendorObj
        self._model = model
        self._block = block                     # can be None
        self._serialNumber = serialNumber       # can be None

    @property
    def machine_type(self):
        return self._innerVendorObj.machine_get_type(self._model, self._block)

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

    def get_device_tree_spec(self):
        return self._innerVendorObj.machine_get_spec(self._model, self._blocks)

    def get_change_list(self):
        assert False


class AssembledMachine(Machine):

    def __init__(self):
        super().__init__()

        self._machineType = None
        if True:
            r = Util.getMachineInfoWithCache("CHASSIS")
            if r is not None:
                if r == "computer":
                    self._machineType = Machine.TYPE_COMPUTER
                elif r == "laptop":
                    self._machineType = Machine.TYPE_LAPTOP
                elif r == "tablet":
                    self._machineType = Machine.TYPE_TABLET
                elif r == "handset":
                    self._machineType = Machine.TYPE_HANDSET
                elif r == "headless":
                    self._machineType = Machine.TYPE_HEADLESS
                else:
                    assert False

    @property
    def machine_type(self):
        return self._machineType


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


class Seat:

    def __init__(self, parent, name):
        self._parent = parent
        self._name = name

    @property
    def name(self):
        return self._name

    def get_monitor_layout(self):
        pass

    def get_peripheral_interfaces(self):
        pass

    def get_peripheral_devices(self):
        pass

    def match_config(self):
        # FIXME
        cfg = self._parent._seatCfgDict[self._name]
        return []


class Vendor:

    KNOWLEDGE_TYPE_PURCHASE = "purchase"
    KNOWLEDGE_TYPE_PURCHASE_SERVICE = "purchase-service"
    KNOWLEDGE_TYPE_OEM_REPAIR = "oem-repair"
    KNOWLEDGE_TYPE_SELF_REPAIR = "self-repair"
    KNOWLEDGE_TYPE_SELL = "sell"
    KNOWLEDGE_TYPE_DESTROY = "destroy"

    def __init__(self, internalHardwareVendor):
        self._i = internalHardwareVendor

    @property
    def id(self):
        return self._i.get_id()

    @property
    def name(self):
        return self._i.get_name()

    def get_all_products(self):
        return self._i.get_all_products()

    def query_service_for(self, model, block, serial_number):
        return self._i.query_service_for(model, block, serial_number)

    def query_knowledge_for(self, model, block, knowledge_type):
        # these knowledge is in text format, can show to user, can also feed to GPT
        assert knowledge_type in [
            self.KNOWLEDGE_TYPE_PURCHASE,
            self.KNOWLEDGE_TYPE_PURCHASE_SERVICE,
            self.KNOWLEDGE_TYPE_OEM_MAINTENANCE,
            self.KNOWLEDGE_TYPE_SELF_REPAIR,
            self.KNOWLEDGE_TYPE_SELL,
            self.KNOWLEDGE_TYPE_DESTROY,
        ]
        return self._i.get_knowledge(model, block, knowledge_type)

    def apply_oem_repair(self, model, block, serial_number):
        return self._i.apply_oem_repair(model, block, serial_number)


def get_machine():
    for vendorModName in Handy.getVendorModuleNames():
        vendorObj = Handy.getVendorModule(vendorModName)
        ret = vendorObj.machine_detect()
        if ret is not None:
            return BrandedMachine(vendorObj, *ret)
    return AssembledMachine()


def get_device(dev_path):
    for vendorModName in Handy.getVendorModuleNames():
        vendorObj = Handy.getVendorModule(vendorModName)
        ret = vendorObj.device_detect(dev_path)
        if ret is not None:
            return ret
    return None


def get_all_vendors():
    ret = []
    for vendorModName in Handy.getVendorModuleNames():
        vendorObj = Handy.getVendorModule(vendorModName)
        ret.append(Vendor(vendorObj))
    return ret


def get_vendor(vendor_id):
    for vendorModName in Handy.getVendorModuleNames():
        vendorObj = Handy.getVendorModule(vendorModName)
        if vendor_id == vendorObj.get_id():
            return Vendor(vendorObj)
    return None
