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


class Chassis(abc.ABCS):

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

    @classmethod
    def get(cls):
        ret = BrandChassis.detect()
        if ret is not None:
            assert isinstance(ret, BrandChassis)
            return ret
        else:
            return AssembledChassis()

    def __init__(self):
        self._seatCfgDict = SeatHandy.readSeatCfg()

    @property
    @abc.abstractmethod
    def chassis_type(self):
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


class AssembledChassis(Chassis):

    def __init__(self):
        super().__init__()

        self._chassisType = None
        if True:
            r = Util.getMachineInfoWithCache("CHASSIS")
            if r is not None:
                if r == "computer":
                    self._chassisType = Chassis.COMPUTER
                elif r == "laptop":
                    self._chassisType = Chassis.LAPTOP
                elif r == "tablet":
                    self._chassisType = Chassis.TABLET
                elif r == "handset":
                    self._chassisType = Chassis.HANDSET
                elif r == "headless":
                    self._chassisType = Chassis.HEADLESS
                else:
                    assert False

    @property
    def chassis_type(self):
        return self._chassisType


class BrandChassis(Chassis):

    @staticmethod
    def detect():
        for vendorModName in Handy.getVendorModuleNames():
            vendorObj = None
            try:
                exec("from . import %s" % (vendorModName))
                vendorObj = eval("%s.HardwareVendorImpl" % (vendorModName))
            except ModuleNotFoundError:
                assert False

            if vendorObj is None:
                continue

            ret = vendorObj.detect_system()
            if ret is None:
                continue

            return BrandChassis(vendorObj, *ret)

        return None

    def __init__(self, vendorObj, model, block, serialNumber):
        super().__init__()

        self._vendorObj = vendorObj
        self._model = model
        self._block = block                     # can be None
        self._serialNumber = serialNumber       # can be None

    @property
    def chassis_type(self):
        return self._vendorObj.system_get_chassis_type(self._model, self._block)

    @property
    def vendor(self):
        return self._vendorObj.get_name()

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
        return self._vendorObj.system_get_device_tree_spec(self._model, self._blocks)

    def get_change_list(self):
        assert False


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

    def check_config_matchness(self):
        # FIXME
        cfg = self._parent._seatCfgDict[self._name]
        return []


class HardwareVendor:

    @abc.abstractmethod
    def get_id(self):
        pass

    @abc.abstractmethod
    def get_name(self):
        pass

    @abc.abstractmethod
    def system_detect(self):
        pass

    @abc.abstractmethod
    def system_get_chassis_type(self, model, block):
        assert False

    @abc.abstractmethod
    def system_get_device_tree_spec(self, model, block):
        assert False

    @abc.abstractmethod
    def device_detect(self, dev_path):
        pass
