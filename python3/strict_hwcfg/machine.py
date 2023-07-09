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


def get_machine():
    for vendorModName in VendorUtil.getVendorModuleNames():
        vendorObj = VendorUtil.getVendorModule(vendorModName)
        ret = vendorObj.machine_detect()
        if ret is not None:
            return BrandedMachine(vendorObj, *ret)
    return AssembledMachine()


class Machine(abc.ABC):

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

    def get_system_devices(self):
        pass

    def get_peripheral_interfaces(self):
        pass

    def get_peripheral_devices(self, with_offline=False):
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



class SystemdMachineInfo:

    def __init__(self):
        self._getMachineInfoCache = dict()

    def get(self, key):
        if self._getMachineInfoCache is not None:
            return self._getMachineInfoCache.get(key, None)

        self._getMachineInfoCache = dict()
        if os.path.exists("/etc/machine-info"):
            with open("/etc/machine-info", "r") as f:
                for line in f.read().split("\n"):
                    if line.startswith("#"):
                        continue
                    m = re.fullmatch("(.*?)=(.*)", line)
                    if m is None:
                        continue
                    self._getMachineInfoCache[m.group(1)] = m.group(2).strip("\"")
        return self._getMachineInfoCache.get(key, None)


class MachineInfo:

    def __init__(self):
        pass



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
