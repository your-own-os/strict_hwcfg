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
import glob
import pyudev
import pathlib
from .util_edid import EdidUtil
from .handy import MaybeOfflineComponentsFile
from .handy import DumbComponentsFile


class SysSnapshot:

    def __init__(self):
        self._kernelObj = SysSnapshotKernel()
        self._cpuObj = SysSnapshotCpu()
        self._udevObj = SysSnapshotUdev()
        self._monitorObj = SysSnapshotMonitor()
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
    def monitor(self):
        return self._monitorObj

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

    def query_cores(self, filter_functions=[]):
        ret = []
        for core in self._cpuCores:
            if not core.used and not _filteredOut(core, filter_functions):
                ret.append(core)
        return ret

    def query_core_by_index(self, index):
        ret = self._cpuCores[index]
        if not ret.used:
            return ret
        return None

    def use_cores(self, cores, strict=True):
        _useMultiple(cores, strict)

    def use_core(self, core):
        _useSingle(core)


class SysSnapshotUdev:

    class Device:

        def __init__(self, dev):
            self.dev = dev
            self.used = False

    def __init__(self):
        self._devs = [self.Device(x) for x in pyudev.Context().list_devices()]

    def query_devices(self, filter_functions=[]):
        ret = []
        for d in self._devs:
            if not d.used and not _filteredOut(d, filter_functions):
                ret.append(d)
        return ret

    def query_first_device(self, filter_functions=[]):
        for d in self._devs:
            if not d.used and not _filteredOut(d, filter_functions):
                return d
        return None

    def query_first_device_in_devices(self, devices, filter_functions=[]):
        for d in devices:
            if not d.used and not _filteredOut(d, filter_functions):
                return d
        return None

    def query_device_tree_by_dev(self, device, include_root=True):
        ret = []
        if include_root:
            ret.append(device)
            assert not device.used
        for d in self._devs:
            if not d.dev["DEVPATH"].startswith(d.dev["DEVPATH"] + "/"):
                continue
            assert not d.used
            ret.append(d)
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

    def query_first_device_in_device_tree_by_dev(self, device, filter_functions=[], include_root=True):
        ret = []
        if include_root:
            ret.append(device)
            assert not device.used
        for d in self._devs:
            if not d.dev["DEVPATH"].startswith(d.dev["DEVPATH"] + "/"):
                continue
            assert not d.used
            ret.append(d)

        for d in ret:
            if not d.used and not _filteredOut(d, filter_functions):
                return d
        return None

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

    def query_device_by_devpath(self, devpath):
        for d in self._devs:
            if not d.used and d.dev["DEVPATH"] == devpath:
                return d
        return None

    def use_devices(self, devices, strict=True):
        _useMultiple(devices, strict)

    def use_device(self, device):
        _useSingle(device)


class SysSnapshotMonitor:

    class Device:

        def __init__(self, connector, edid):
            self.connector = connector
            self.edid = edid
            self.used = False

    def __init__(self):
        # FIXME: change to python-drm?
        self._devs = []
        for fullfn in glob.glob("/sys/class/drm/card*/card*/status"):
            if pathlib.Path(fullfn).read_text() == "connected":
                connectorDir = os.path.dirname(fullfn)
                connector = os.path.basename(connectorDir)
                edidFullfn = os.path.join(connectorDir, "edid")
                edidBuf = pathlib.Path(connector, edidFullfn).read_bytes()
                edid = EdidUtil.parse_edid(edidBuf)
                self._devs.append(self.Device(connector, edid))

    def query_devices(self, filter_functions=[]):
        ret = []
        for d in self._devs:
            if not d.used and not _filteredOut(d, filter_functions):
                ret.append(d)
        return ret

    def query_first_device(self, filter_functions=[]):
        for d in self._devs:
            if not d.used and not _filteredOut(d, filter_functions):
                return d
        return None

    def use_devices(self, devices, strict=True):
        _useMultiple(devices, strict)

    def use_device(self, device):
        _useSingle(device)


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

    def query_devices(self, filter_functions=[]):
        ret = []
        for dev in self._devs:
            if not dev.used and not _filteredOut(dev, filter_functions):
                ret.append(dev)
        return ret

    def query_first_device(self, filter_functions=[]):
        for dev in self._devs:
            if not dev.used and not _filteredOut(dev, filter_functions):
                return dev
        return None

    def query_device_by_mac_address(self, mac_address):
        for dev in self._devs:
            if not dev.used and dev.mac_address == mac_address:
                return dev
        assert False

    def use_devices(self, devices, strict=True):
        _useMultiple(devices, strict)

    def use_device(self, device):
        _useSingle(device)


class SysSnapshotLocalNetwork:

    class Service:

        def __init__(self):
            self.used = False

    def query_services(self, filter_functions=[]):
        ret = []
        for dev in self._services:
            if not dev.used and not _filteredOut(dev, filter_functions):
                ret.append(dev)
        return ret

    def query_first_service(self, filter_functions=[]):
        for dev in self._services:
            if not dev.used and not _filteredOut(dev, filter_functions):
                return dev
        return None

    def use_services(self, services, strict=True):
        _useMultiple(services, strict)

    def use_service(self, service):
        _useSingle(service)


class SysSnapshotSavedComponents:

    class Component:

        def __init__(self, vendor, model, serial, id, save_id):
            self.vendor = vendor
            self.model = model
            self.serial = serial
            self.id = id
            self.save_id = save_id
            self.used = False

    def __init__(self):
        self._components = []
        for c in MaybeOfflineComponentsFile.read():
            obj = self.Component(c["vendor"], c["model"], c.get("serial", None), c["id"], c["save_id"])
            self._components.append(obj)

    def query_components(self, filter_functions=[]):
        ret = []
        for c in self._components:
            if not c.used and not _filteredOut(c, filter_functions):
                ret.append(c)
        return ret

    def query_component_by_save_id(self, save_id):
        ret = None
        for c in self._components:
            if not c.used and c.save_id == save_id:
                assert ret is None
                ret = c
        return ret

    def use_components(self, components, strict=True):
        _useMultiple(components, strict)

    def use_component(self, component):
        _useSingle(component)


class SysSnapshotDumbComponents:

    class Component:

        def __init__(self, vendor, model, serial, id, save_id):
            self.vendor = vendor
            self.model = model
            self.serial = serial
            self.id = id
            self.save_id = save_id
            self.used = False

    def __init__(self):
        self._components = []
        for c in DumbComponentsFile.read():
            obj = self.Component(c["vendor"], c["model"], c.get("serial", None), c["id"], c["save_id"])
            self._components.append(obj)

    def query_components(self, filter_functions=[]):
        ret = []
        for c in self._components:
            if not c.used and not _filteredOut(c, filter_functions):
                ret.append(c)
        return ret

    def query_component_by_save_id(self, save_id):
        ret = None
        for c in self._components:
            if not c.used and c.save_id == save_id:
                assert ret is None
                ret = c
        return ret

    def use_components(self, components, strict=True):
        _useMultiple(components, strict)

    def use_component(self, component):
        _useSingle(component)


def _filteredOut(item, filter_functions):
    assert len(filter_functions) > 0
    for func in filter_functions:
        if not func(item):
            return True
    return False


def _useMultiple(itemList, strict):
    for item in itemList:
        if strict:
            assert not item.used
        item.used = True


def _useSingle(item):
    assert not item.used
    item.used = True
