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
import re
import dbus
import json
import pyudev
import pathlib
import functools
import subprocess
from .util import Expression
from .const import MachineType


class Handy:

    @staticmethod
    def doNothing(msg):
        pass

    @staticmethod
    def findComponents(components, vendor, model, block, component_type, component_id):
        if vendor is not None:
            assert model is not None
            assert component_type is None
            keyFields = ["vendor", "model"]
        else:
            assert model is None
            assert component_type is not None
            keyFields = ["component_type"]

        if component_id is not None:
            keyFields.append("id")

        objList = []
        for c in components:
            bGood = True
            for key in keyFields:
                if eval("c.get_%s()" % (key)) != eval("%s" % (key)):
                    bGood = False
                    break
            if bGood:
                objList.append(c)

        return objList

    @staticmethod
    def findDevices(devices, vendor, model, block, device_type, device_id):
        if vendor is not None:
            assert model is not None
            assert device_type is None
            keyFields = ["vendor", "model"]
        else:
            assert model is None
            assert device_type is not None
            keyFields = ["device_type"]

        if device_id is not None:
            keyFields.append("id")

        objList = []
        for d in devices:
            bGood = True
            for key in keyFields:
                if eval("d.get_%s()" % (key)) != eval("%s" % (key)):
                    bGood = False
                    break
            if bGood:
                objList.append(d)

        return objList

    @staticmethod
    def compareComponentOrDeviceByKeyFields(keyFields, componentOrDevice, dataDict):
        assert len(keyFields) > 0
        for key in keyFields:
            if key not in dataDict:
                return False
            if dataDict[key] is None:
                return False
            if eval("componentOrDevice.get_%s()" % (key)) is None:
                return False
            if dataDict[key] != eval("componentOrDevice.get_%s()" % (key)):
                return False
        return True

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
    def getVendorModuleNames():
        return ["vendors.%s" % (x) for x in Handy.getVendorNames()]

    @staticmethod
    def getVendorModule(vendorName):
        selfDir = os.path.dirname(os.path.realpath(__file__))
        vendorDir = os.path.join(selfDir, "vendors", vendorName)

        indexDict = None
        with open(os.path.join(vendorDir, "__index__.json")) as f:
            indexDict = json.load(f)

        if indexDict.get("vendor_type", None) == "type1":
            from .vendor import VendorPluginType1
            return VendorPluginType1(vendorDir, indexDict)
        else:
            try:
                exec("from .vendors.%s import VendorPluginImpl" % (vendorName))
                return eval("VendorPluginImpl()")
            except ModuleNotFoundError:
                assert False


class SysSnapshot:

    class CpuCore:
        def __init__(self, index):
            self.index = index
            self.properties = dict()

    class UdevDevice:
        def __init__(self, udevDev):
            self.udevDev = udevDev
            self.used = False

    class BluetoothDevice:
        def __init__(self, mac_address, connected, properties, profiles):
            self.mac_address = mac_address
            self.is_connected = connected
            self.properties = properties
            self.profiles = profiles
            self.used = False

    def __init__(self):
        # data
        self._kernelConfig = None                                       # FIXME

        # data
        self._kernelCmdline = None
        self._kernelCmdlineParsed = None
        if True:
            self._kernelCmdline = pathlib.Path("/proc/cmdline").read_text()
        if True:
            self._kernelCmdlineParsed = self._kernelCmdline.split(" ")      # FIXME

        # data
        self._cpuCores = []
        try:
            for line in pathlib.Path("/proc/cpuinfo").read_text().split("\n"):
                m = re.fullmatch(r"(.*?)\s+:\s+(.*)", line)
                if m is not None:
                    if m.group(1) == "processor":
                        i = int(m.group(2))
                        assert i == len(self._cpuCores)
                        self._cpuCores.append(self.CpuCore(i))
                        continue
                    else:
                        self._cpuCores[-1].properties[m.group(1)] = m.group(2)
        except FileNotFoundError:
            raise SystemError("/proc/cpuinfo does not exist")
        except ValueError:
            raise SystemError("invalid content in /proc/cpuinfo")

        # data
        self._udevDevices = []
        for udevDev in pyudev.Context().list_devices():
            self._udevDevices.append(self.UdevDevice(udevDev))

        # data
        self._bluetoothDevices = []
        if True:
            bus = dbus.SystemBus()
            manager = dbus.Interface(bus.get_object('org.bluez', '/'), 'org.freedesktop.DBus.ObjectManager')
            for dev_path, dev_props in manager.GetManagedObjects().items():
                if 'org.bluez.Device1' not in dev_props.keys():
                    continue
                properties = dev_props['org.bluez.Device1']
                profiles = None
                if properties['Connected']:
                    device = dbus.Interface(bus.get_object('org.bluez', dev_path), 'org.bluez.Device1')
                    profiles = device.ListAssignedNumbers()
                obj = self.BluetoothDevice(properties['Address'], properties['Connected'], properties, profiles)
                self._bluetoothDevices.append(obj)

    def get_kernel_config(self):
        return self._kernelConfig

    def get_kernel_cmdline(self, bParsed=False):
        if not bParsed:
            return self._kernelCmdline
        else:
            return self._kernelCmdlineParsed

    def get_all_cpu_cores(self):
        return self._cpuCores

    def get_all_udev_devices(self):
        return self._udevDevices

    def get_udev_devices(self, filter_functions):
        ret = []
        for dev in self._udevDevices:
            if not dev.used and self._filtered(dev, filter_functions):
                ret.append(dev)
        return ret

    def use_udev_devices(self, filter_functions):
        ret = self.get_udev_devices(filter_functions)
        for dev in ret:
            dev.used = True
        return ret

    def get_first_udev_device(self, filter_functions):
        for dev in self._udevDevices:
            if not dev.used and self._filtered(dev, filter_functions):
                return dev
        return None

    def use_first_udev_device(self, filter_functions):
        dev = self.get_first_udev_device(filter_functions)
        if dev is not None:
            dev.used = True
        return dev

    def get_sub_udev_devices(self, dev):
        ret = []
        for d in self._udevDevices:
            if not d.udevDev["DEVPATH"].startswith(dev.udevDev["DEVPATH"] + "/"):
                continue
            assert not d.used
            ret.append(d)
        return ret

    def use_sub_udev_devices(self, d):
        ret = self.get_sub_udev_devices(d)
        for d in ret:
            d.used = True
        return ret

    def get_udev_device_tree(self, dev):
        assert not dev.used
        return [dev] + self.get_sub_udev_devices(dev)

    def use_udev_device_tree(self, dev):
        ret = self.get_udev_device_tree(dev)
        for d in ret:
            d.used = True
        return ret

    def get_udev_device_tree_by_devpath(self, devpath):
        ret = []
        for d in self._udevDevices:
            if not (d.udevDev["DEVPATH"] == devpath or d.udevDev["DEVPATH"].startswith(devpath + "/")):
                continue
            assert not d.used
            ret.append(d)
        assert len(ret) > 0
        return ret

    def use_udev_device_tree_by_devpath(self, devpath):
        ret = self.get_udev_device_tree_by_devpath(devpath)
        for d in ret:
            d.used = True
        return ret

    def get_udev_device_by_devpath(self, devpath):
        for dev in self._udevDevices:
            if not dev.used and dev.udevDev["DEVPATH"] == devpath:
                return dev
        assert False

    def use_udev_device_by_devpath(self, devpath):
        ret = self.get_udev_device_by_devpath(devpath)
        ret.used = True
        return ret

    def get_all_bluetooth_devices(self):
        return self._bluetoothDevices

    def get_bluetooth_devices(self, filter_functions):
        ret = []
        for dev in self._bluetoothDevices:
            if not dev.used and self._filtered(dev, filter_functions):
                ret.append(dev)
        return ret

    def use_bluetooth_devices(self, filter_functions):
        ret = self.get_bluetooth_devices(filter_functions)
        for dev in ret:
            dev.used = True
        return ret

    def get_first_bluetooth_device(self, filter_functions):
        for dev in self._bluetoothDevices:
            if not dev.used and self._filtered(dev, filter_functions):
                return dev
        return None

    def use_first_bluetooth_device(self, filter_functions):
        dev = self.get_first_bluetooth_device(filter_functions)
        if dev is not None:
            dev.used = True
        return dev

    def get_bluetooth_device_by_mac_address(self, mac_address):
        for dev in self._bluetoothDevices:
            if not dev.used and dev.mac_address == mac_address:
                return dev
        assert False

    def use_bluetooth_device_by_mac_address(self, mac_address):
        ret = self.get_bluetooth_device_by_mac_address(mac_address)
        ret.used = True
        return ret

    def _filtered(self, dev, filter_functions):
        assert len(filter_functions) > 0
        for func in filter_functions:
            if not func(dev):
                return True
        return False


class MachineInfo:

    @staticmethod
    def readFromMachineInfo():
        ret = dict()
        if os.path.exists("/etc/machine-info"):
            with open("/etc/machine-info", "r") as f:
                for line in f.read().split("\n"):
                    if line.startswith("#"):
                        continue
                    m = re.fullmatch("(.*?)=(.*)", line)
                    if m is None:
                        continue
                    ret[m.group(1)] = m.group(2).strip("\"")
        return ret

    @staticmethod
    def saveToMachineInfo(dataDict):
        with open('/etc/machine-info', 'r') as f:
            lines = f.readlines()

        for key, value in dataDict:
            assert key in ["CHASSIS", "PRETTY_HOSTNAME", "HARDWARE_VENDOR", "HARDWARE_MODEL"]

            bFound = False
            for i, line in enumerate(lines):
                if line.startswith(key + '='):
                    lines[i] = key + '=' + value + '\n'
                    bFound = True
                    break
            if not bFound:
                lines.append(key + '=' + value + '\n')

        with open('/etc/machine-info.tmp', 'w') as f:
            f.writelines(lines)
        os.rename('/etc/machine-info.tmp', '/etc/machine-info')

    @staticmethod
    def checkMachineName(machine_name):
        if machine_name is None:
            return False
        return True

    @staticmethod
    def getChassisTypeFromMachineInfoDict(machineInfoDict):
        value = machineInfoDict.get("CHASSIS", None)
        if value is None:
            return None

        patternDict = {
            "computer": MachineType.COMPUTER,       # keys are regex patterns
            "laptop": MachineType.LAPTOP,
            "tablet": MachineType.TABLET,
            "handset": MachineType.HANDSET,
            "server": MachineType.SERVER,
            "vm": MachineType.VM,
            "container": MachineType.CONTAINER,
        }
        for pattern, chassisType in patternDict.items():
            if re.fullmatch(pattern, value):
                return chassisType
        return None

    @staticmethod
    def saveChassisTypeToConfig(chassis_type):
        _valueDict = {
            MachineType.COMPUTER: "computer",
            MachineType.LAPTOP: "laptop",
            MachineType.TABLET: "tablet",
            MachineType.HANDSET: "handset",
            MachineType.SERVER: "server",
            MachineType.VM: "vm",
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

        with open('/etc/machine-info.tmp', 'w') as f:
            f.writelines(lines)
        os.rename('/etc/machine-info.tmp', '/etc/machine-info')


class SeatUdevRule:

    @classmethod
    def generate(cls, seatName, components, devices):
        assert seatName == "seat-main"

        fullfn = cls._fullfn(seatName)

        buf = ""
        if True:
            buf += "# seat\n"
            buf += 'TAG=="seat", ENV{ID_SEAT}="%s"\n' % (seatName)
            buf += "\n"
            buf += "\n"

        return (fullfn, buf)

    @classmethod
    def write(cls, seatName, components, devices):
        fullfn, buf = cls.generate(seatName, components, devices)
        with open(fullfn, "w") as f:
            f.write(buf)

    @staticmethod
    def _fullfn(seatName):
        return "/etc/udev/rules.d/72-%s.rules" % (seatName)


class SysSnapshotProber:

    def __init__(self, sysSnapshot):
        self._sysSnapshot = sysSnapshot
        self._exprDict = dict()
        self._resetVariables()

    def add_expression(self, expression, func):
        assert expression not in self._exprDict
        self._exprDict[expression] = func

    def evaluate(self):
        for expr, func in self._exprDict.items():
            exprObj = Expression(expr)
            while not self._eof():
                if exprObj.evaluate(self._getVariables()):
                    func()
                self._next()

    def _getVariables(self):
        if self._stage == 0:
            return [
                ("cpuCore", self._sysSnapshot.get_all_cpu_cores()[self._cpuCoreIndex]),
                ("udevDev", None),
                ("bluetoothDev", None),
            ]
        elif self._stage == 1:
            return [
                ("cpuCore", None),
                ("udevDev", self._sysSnapshot.get_all_udev_devices()[self._udevDevIndex].udevDev),
                ("bluetoothDev", None),
            ]
        elif self._stage == 2:
            return [
                ("cpuCore", None),
                ("udevDev", None),
                ("bluetoothDev", self._sysSnapshot.get_all_bluetooth_devices()[self._bluetoothDevIndex]),
            ]
        else:
            assert False

    def _resetVariables(self):
        self._stage = 0
        self._cpuCoreIndex = -1
        self._udevDevIndex = -1
        self._bluetoothDevIndex = -1
        self._next()

    def _next(self):
        while not self._eof():
            if self._stage == 0:
                if len(self._sysSnapshot.get_all_cpu_cores()) > self._cpuCoreIndex + 1:
                    self._cpuCoreIndex += 1
                    break
                else:
                    self._cpuCoreIndex = None
                    self._stage += 1
                continue

            if self._stage == 1:
                if len(self._sysSnapshot.get_all_udev_devices()) > self._udevDevIndex + 1:
                    self._udevDevIndex += 1
                    if not self._sysSnapshot.get_all_udev_devices()[self._udevDevIndex].used:
                        break
                else:
                    self._udevDevIndex = None
                    self._stage += 1
                continue

            if self._stage == 2:
                if len(self._sysSnapshot.get_all_bluetooth_devices()) > self._bluetoothDevIndex + 1:
                    self._bluetoothDevIndex += 1
                    if not self._sysSnapshot.get_all_bluetooth_devices()[self._bluetoothDevIndex].used:
                        break
                else:
                    self._bluetoothDevIndex = None
                    self._stage += 1
                continue

            assert False

    def _eof(self):
        return self._stage > 2


class ComponentMatcher:
    pass


class DeviceMatcher:
    pass
