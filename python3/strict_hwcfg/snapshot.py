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


import re
import dbus
import copy
import pyudev
import pathlib
from .util import FakeObject, Expression, DictForExpression


class SysSnapshot:

    def __init__(self):
        # data
        self._kernelConfig = None                                       # FIXME

        # data
        self._kernelCmdline = None
        self._kernelCmdlineParsed = None
        if True:
            self._kernelCmdline = pathlib.Path("/proc/cmdline").read_text()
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
                        self._cpuCores.append(SysSnapshotCpuCore(i))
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
            self._udevDevices.append(SysSnapshotUdevDevice(udevDev))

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
                obj = SysSnapshotBluetoothDevice(properties['Address'], properties['Connected'], properties, profiles)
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

    def get_cpu_core(self, index):
        return self._cpuCores[index]

    def use_cpu_core(self, index):
        assert not self._cpuCores[index].used
        self._cpuCores[index].used = True
        return self._cpuCores[index]

    def get_all_udev_devices(self):
        return self._udevDevices

    def get_udev_devices(self, filter_functions):
        ret = []
        for dev in self._udevDevices:
            if not dev.used and not self._filteredOut(dev, filter_functions):
                ret.append(dev)
        return ret

    def use_udev_devices(self, filter_functions):
        ret = self.get_udev_devices(filter_functions)
        for dev in ret:
            dev.used = True
        return ret

    def get_first_udev_device(self, filter_functions):
        for dev in self._udevDevices:
            if not dev.used and not self._filteredOut(dev, filter_functions):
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
        # FIXME: filter by used?
        return self._bluetoothDevices

    def use_all_bluetooth_devices(self):
        for dev in self._bluetoothDevices:
            dev.used = True
        return self._bluetoothDevices

    def get_bluetooth_devices(self, filter_functions):
        ret = []
        for dev in self._bluetoothDevices:
            if not dev.used and not self._filteredOut(dev, filter_functions):
                ret.append(dev)
        return ret

    def use_bluetooth_devices(self, filter_functions):
        ret = self.get_bluetooth_devices(filter_functions)
        for dev in ret:
            dev.used = True
        return ret

    def get_first_bluetooth_device(self, filter_functions):
        for dev in self._bluetoothDevices:
            if not dev.used and not self._filteredOut(dev, filter_functions):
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

    def _filteredOut(self, dev, filter_functions):
        assert len(filter_functions) > 0
        for func in filter_functions:
            if not func(dev):
                return True
        return False


class SysSnapshotCpuCore:

    def __init__(self, index):
        self.index = index
        self.properties = dict()
        self.used = False


class SysSnapshotUdevDevice:

    def __init__(self, udevDev):
        self.udevDev = udevDev
        self.used = False


class SysSnapshotBluetoothDevice:

    def __init__(self, mac_address, connected, properties, profiles):
        self.mac_address = mac_address
        self.is_connected = connected
        self.properties = properties
        self.profiles = profiles
        self.used = False


class SysSnapshotProber:

    def __init__(self):
        self._exprDict = dict()

    def add_expression(self, expression, func):
        assert expression not in self._exprDict
        self._exprDict[expression] = func

    def evaluate(self, sysSnapshot):
        self._sysSnapshot = sysSnapshot
        for expr, func in self._exprDict.items():
            exprObj = Expression(expr)
            self._resetVariables()
            while not self._eof():
                if exprObj.evaluate(self._getVariables()):
                    func()
                self._next()
        del self._sysSnapshot

    def _getVariables(self):
        if self._stage == 0:
            obj = self._sysSnapshot.get_all_cpu_cores()[self._cpuCoreIndex]
            v = FakeObject()
            v.index = obj.index
            v.properties = DictForExpression(obj.properties)
            return [
                ("cpuCore", v),
                ("udevDev", None),
                ("bluetoothDev", None),
            ]
        elif self._stage == 1:
            obj = self._sysSnapshot.get_all_udev_devices()[self._udevDevIndex]
            return [
                ("cpuCore", None),
                ("udevDev", DictForExpression(obj.udevDev)),
                ("bluetoothDev", None),
            ]
        elif self._stage == 2:
            obj = self._sysSnapshot.get_all_bluetooth_devices()[self._bluetoothDevIndex]
            v = FakeObject()
            v.mac_address = self.mac_address
            return [
                ("cpuCore", None),
                ("udevDev", None),
                ("bluetoothDev", v),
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
                    if not self._sysSnapshot.get_all_cpu_cores()[self._cpuCoreIndex].used:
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
