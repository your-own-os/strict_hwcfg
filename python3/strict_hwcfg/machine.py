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
from .common import Util
from .common import SeatHandy
from .vendor import Vendor, VendorUtil


def get_machine():
    for vendorModName in VendorUtil.getVendorModuleNames():
        vendorObj = VendorUtil.getVendorModule(vendorModName)
        ret = vendorObj.machine_detect()
        if ret is not None:
            return BrandedMachine(vendorObj, *ret)
    return AssembledMachine()


class ChassisType(enum.Enum):

    COMPUTER = enum.auto()
    LAPTOP = enum.auto()
    TABLET = enum.auto()
    HANDSET = enum.auto()
    SERVER = enum.auto()
    VM = enum.auto()


class Machine(abc.ABC):


    def __init__(self):
        pass

    def get_machine_id(self):
        if not os.path.exists("/etc/machine-id"):
            # FIXME: ensure machine id must exists?
            return None

        return pathlib.Path("/etc/machine-id").read_text().strip("\n")

    def set_machine_id(self, machine_id):
        # FIXME: assert machine_id is valid

        # FIXME: should we use atomic write?
        with open("/etc/machine-id", "w") as f:
            f.write(machine_id + "\n")                      # FIXME: is \n needed in standard?

    def get_chassis_type(self):
        _patternDict = {
            "computer": ChassisType.COMPUTER,       # keys are regex patterns
            "laptop": ChassisType.LAPTOP,
            "tablet": ChassisType.TABLET,
            "handset": ChassisType.HANDSET,
            "server": ChassisType.SERVER,
            "vm": ChassisType.VM,
        }

        if not os.path.exists("/etc/machine-info"):
            # FIXME: ensure chassis type must exists?
            return None

        with open('/etc/machine-info') as f:
            for line in f:
                if line.startswith('CHASSIS='):
                    value = line.split('=')[1].strip()
                    for pattern, chassisType in _patternDict.items():
                        if re.fullmatch(pattern, value):
                            return chassisType
                    assert False

        # FIXME: ensure chassis type must exists?
        return None

    def set_chassis_type(self, chassis_type):
        _valueDict = {
            ChassisType.COMPUTER: "computer",
            ChassisType.LAPTOP: "laptop",
            ChassisType.TABLET: "tablet",
            ChassisType.HANDSET: "handset",
            ChassisType.SERVER: "server",
            ChassisType.VM: "vm",
        }
        with open('/etc/machine-info', 'r') as f:
            lines = f.readlines()

        bFound = False
        for i, line in enumerate(lines):
            if line.startswith('CHASSIS='):
                lines[i] = 'CHASSIS=' + _valueDict[chassis_type] + '\n'
                bFound = True
                break
        if not bFound:
            lines.append('CHASSIS=' + _valueDict[chassis_type] + '\n')

        # FIXME: should we use atomic write?
        with open('/etc/machine-info', 'w') as f:
            f.writelines(lines)

    @property
    def description(self):
        pass

    def get_system_devices(self):
        pass

    def get_peripheral_interfaces(self):
        pass

    def get_peripheral_devices(self, including_offline=False):
        pass

    # FIXME?
    def get_device_tree(self):
        pass

    def get_seat_names(self):
        # we use seat order in config
        return self._seatCfgDict.keys()

    def get_seat(self, seat_name):
        return self._seatCfgDict[seat_name]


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
