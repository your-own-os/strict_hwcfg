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
import pyudev
import pathlib
from .util import FakeObject, Expression, DictForExpression
from .handy import SavedComponentsFile, DumbComponentsFile


class SysSnapshot:

    def __init__(self):
        self._kernelObj = SysSnapshotKernel()
        self._cpuObj = SysSnapshotCpu()
        self._udevObj = SysSnapshotUdev()
        self._bluetoothObj = SysSnapshotBluetooth()
        self._localNetworkObj = SysSnapshotLocalNetwork()
        self._savedCompObj = SysSnapshotSavedComponents()
        self._dumbCompObj = SysSnapshotDumbComponents()

    @property
    def kernel(self):
        return self._kernelObj

    @property
    def cpu(self):
        return self._cpuObj

    @property
    def udev(self):
        return self._udevObj

    @property
    def bluetooth(self):
        return self._bluetoothObj

    @property
    def saved(self):
        return self._savedCompObj

    @property
    def dumb(self):
        return self._dumbCompObj


class SysSnapshotKernel:

    def __init__(self):
        self._kernelConfig = None
        if True:
            pass                                                            # FIXME

        self._kernelCmdline = None
        self._kernelCmdlineParsed = None
        if True:
            self._kernelCmdline = pathlib.Path("/proc/cmdline").read_text()
            self._kernelCmdlineParsed = self._kernelCmdline.split(" ")      # FIXME

    def get_config(self):
        return self._kernelConfig

    def get_cmdline(self, parsed=False):
        if not parsed:
            return self._kernelCmdline
        else:
            return self._kernelCmdlineParsed


class SysSnapshotCpu:

    class Core:

        def __init__(self, index):
            self.index = index
            self.properties = dict()
            self.used = False

    def __init__(self):
        self._cpuCores = []
        try:
            for line in pathlib.Path("/proc/cpuinfo").read_text().split("\n"):
                m = re.fullmatch(r"(.*?)\s+:\s+(.*)", line)
                if m is not None:
                    if m.group(1) == "processor":
                        i = int(m.group(2))
                        assert i == len(self._cpuCores)
                        self._cpuCores.append(self.Core(i))
                        continue
                    else:
                        self._cpuCores[-1].properties[m.group(1)] = m.group(2)
        except FileNotFoundError:
            raise SystemError("/proc/cpuinfo does not exist")
        except ValueError:
            raise SystemError("invalid content in /proc/cpuinfo")

    def get_all_cores(self):
        return self._cpuCores

    def query_cores(self, filter_functions=[]):
        ret = []
        for core in self._cpuCores:
            if not core.used and not _filteredOut(core, filter_functions):
                ret.append(core)
        return ret

    def use_cores(self, filter_functions=[]):
        ret = self.query_cores(filter_functions)
        for core in ret:
            core.used = True
        return ret

    def query_core_by_index(self, index):
        ret = self._cpuCores[index]
        assert not ret.used
        return ret

    def use_core_by_index(self, index):
        ret = self.query_core_by_index(index)
        ret.used = True
        return ret


class SysSnapshotUdev:

    class Device:

        def __init__(self, dev):
            self.dev = dev
            self.used = False

    def __init__(self):
        self._devs = [self.Device(x) for x in pyudev.Context().list_devices()]

    def get_all_devices(self):
        return self._devs

    def query_devices(self, filter_functions=[]):
        ret = []
        for d in self._devs:
            if not d.used and not _filteredOut(d, filter_functions):
                ret.append(d)
        return ret

    def use_devices(self, filter_functions=[]):
        ret = self.query_devices(filter_functions)
        for d in ret:
            d.used = True
        return ret

    def query_first_device(self, filter_functions=[]):
        for d in self._devs:
            if not d.used and not _filteredOut(d, filter_functions):
                return d
        return None

    def use_first_device(self, filter_functions=[]):
        d = self.query_first_device(filter_functions)
        if d is None:
            return None
        d.used = True
        return d

    def query_first_device_in_device_tree_by_dev(self, dev, filter_functions=[], include_root=True):
        ret = []
        if include_root:
            ret.append(dev)
            assert not dev.used
        for d in self._devs:
            if not d.dev["DEVPATH"].startswith(d.dev["DEVPATH"] + "/"):
                continue
            assert not d.used
            ret.append(d)

        for d in ret:
            if not d.used and not _filteredOut(d, filter_functions):
                return d
        return None

    def use_first_device_in_device_tree_by_dev(self, dev, filter_functions=[], include_root=True):
        d = self.query_first_device_in_device_tree(dev, filter_functions, include_root)
        if d is None:
            return None
        d.used = True
        return d

    def query_first_device_in_device_tree_by_devpath(self, devpath, filter_functions=[], include_root=True):
        ret = []
        if include_root:
            for d in self._devs:
                if d.dev["DEVPATH"] == devpath:
                    assert not d.used
                    ret.append(d)
            assert len(ret) == 1
        for d in self._devs:
            if d.dev["DEVPATH"].startswith(devpath + "/"):
                assert not d.used
                ret.append(d)

        for d in ret:
            if not d.used and not _filteredOut(d, filter_functions):
                return d
        return None

    def use_first_device_in_device_tree_by_devpath(self, devpath, filter_functions=[], include_root=True):
        d = self.query_first_device_in_device_tree(devpath, filter_functions, include_root)
        if d is None:
            return None
        d.used = True
        return d

    def query_device_by_devpath(self, devpath):
        for d in self._devs:
            if not d.used and d.dev["DEVPATH"] == devpath:
                return d
        return None

    def use_device_by_devpath(self, devpath):
        ret = self.query_device_by_devpath(devpath)
        if ret is None:
            return None
        ret.used = True
        return ret

    def query_device_tree_by_dev(self, dev, include_root=True):
        ret = []
        if include_root:
            ret.append(dev)
            assert not dev.used
        for d in self._devs:
            if not d.dev["DEVPATH"].startswith(d.dev["DEVPATH"] + "/"):
                continue
            assert not d.used
            ret.append(d)
        return ret

    def use_device_tree_by_dev(self, dev, include_root=True):
        ret = self.query_device_tree_by_dev(dev, include_root)
        for d in ret:
            d.used = True
        return ret

    def query_device_tree_by_devpath(self, devpath, include_root=True):
        ret = []
        if include_root:
            for d in self._devs:
                if d.dev["DEVPATH"] == devpath:
                    assert not d.used
                    ret.append(d)
            assert len(ret) == 1
        for d in self._devs:
            if d.dev["DEVPATH"].startswith(devpath + "/"):
                assert not d.used
                ret.append(d)
        return ret

    def use_device_tree_by_devpath(self, devpath, include_root=True):
        ret = self.query_device_tree_by_devpath(devpath, include_root)
        for d in ret:
            d.used = True
        return ret


class SysSnapshotBluetooth:

    class Device:

        def __init__(self, mac_address, connected, properties, profiles):
            self.mac_address = mac_address
            self.is_connected = connected
            self.properties = properties
            self.profiles = profiles
            self.used = False

    def __init__(self):
        self._devs = []

        bus = dbus.SystemBus()
        obj = bus.get_object('org.bluez', '/')
        if obj is not None:
            manager = dbus.Interface(obj, 'org.freedesktop.DBus.ObjectManager')
            for dev_path, dev_props in manager.GetManagedObjects().items():
                if 'org.bluez.Device1' not in dev_props.keys():
                    continue
                properties = dev_props['org.bluez.Device1']
                profiles = None
                if properties['Connected']:
                    device = dbus.Interface(bus.get_object('org.bluez', dev_path), 'org.bluez.Device1')
                    profiles = device.ListAssignedNumbers()
                dev = self.Device(properties['Address'], properties['Connected'], properties, profiles)
                self._devs.append(dev)

    def get_all_devices(self):
        return self._devs

    def query_devices(self, filter_functions=[]):
        ret = []
        for dev in self._devs:
            if not dev.used and not _filteredOut(dev, filter_functions):
                ret.append(dev)
        return ret

    def use_devices(self, filter_functions=[]):
        ret = self.query_devices(filter_functions)
        for dev in ret:
            dev.used = True
        return ret

    def query_first_device(self, filter_functions=[]):
        for dev in self._devs:
            if not dev.used and not _filteredOut(dev, filter_functions):
                return dev
        return None

    def use_first_device(self, filter_functions=[]):
        dev = self.query_first_device(filter_functions)
        if dev is not None:
            dev.used = True
        return dev

    def query_device_by_mac_address(self, mac_address):
        for dev in self._devs:
            if not dev.used and dev.mac_address == mac_address:
                return dev
        assert False

    def use_device_by_mac_address(self, mac_address):
        ret = self.query_device_by_mac_address(mac_address)
        ret.used = True
        return ret


class SysSnapshotLocalNetwork:

    class Service:

        def __init__(self):
            self.used = False

    def get_all_services(self):
        return self._services

    def query_services(self, filter_functions=[]):
        ret = []
        for dev in self._services:
            if not dev.used and not _filteredOut(dev, filter_functions):
                ret.append(dev)
        return ret

    def use_services(self, filter_functions=[]):
        ret = self.query_services(filter_functions)
        for dev in ret:
            dev.used = True
        return ret

    def query_first_service(self, filter_functions=[]):
        for dev in self._services:
            if not dev.used and not _filteredOut(dev, filter_functions):
                return dev
        return None

    def use_first_service(self, filter_functions=[]):
        dev = self.query_first_service(filter_functions)
        if dev is not None:
            dev.used = True
        return dev


class SysSnapshotSavedComponents:

    class Component:

        def __init__(self):
            self.used = False

    def __init__(self):
        self._components = SavedComponentsFile.read()

    def get_all_components(self):
        return self._components

    def query_components(self, filter_functions=[]):
        ret = []
        for c in self._components:
            if not c.used and not _filteredOut(c, filter_functions):
                ret.append(c)
        return ret

    def use_components(self, filter_functions=[]):
        ret = self.query_components(filter_functions)
        for c in ret:
            c.used = True
        return ret


class SysSnapshotDumbComponents:

    class Component:

        def __init__(self):
            self.used = False

    def __init__(self):
        self._components = DumbComponentsFile.read()

    def get_all_components(self):
        return self._components

    def query_components(self, filter_functions=[]):
        ret = []
        for c in self._components:
            if not c.used and not _filteredOut(c, filter_functions):
                ret.append(c)
        return ret

    def use_components(self, filter_functions=[]):
        ret = self.query_components(filter_functions)
        for c in ret:
            c.used = True
        return ret


def _filteredOut(item, filter_functions):
    assert len(filter_functions) > 0
    for func in filter_functions:
        if not func(item):
            return True
    return False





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
                ("udevDev", DictForExpression(obj.dev)),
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
