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
from .const import MachineType, OfflineReason
from .errors import ConfigError


class Handy:

    @staticmethod
    def doNothing(msg):
        pass

    @staticmethod
    def findItemsByComponent(items, component):
        retList = []

        for item in items:
            vendor = item.get("vendor", None)
            model = item.get("model", None)
            component_type = item.get("component_type", None)
            component_id = item.get("id", None)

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

            bFound = True
            for key in keyFields:
                if eval("component.get_%s()" % (key)) != eval("%s" % (key)):
                    bFound = False
            if bFound:
                retList.append(item)

        return retList

    @staticmethod
    def findComponentsByItem(components, item):
        vendor = item.get("vendor", None)
        model = item.get("model", None)
        component_type = item.get("component_type", None)
        component_id = item.get("id", None)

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
    def findItemsByDevice(items, device):
        retList = []

        for item in items:
            vendor = item.get("vendor", None)
            model = item.get("model", None)
            device_type = item.get("device_type", None)
            device_id = item.get("id", None)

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

            bFound = True
            for key in keyFields:
                if eval("device.get_%s()" % (key)) != eval("%s" % (key)):
                    bFound = False
            if bFound:
                retList.append(item)

        return retList

    @staticmethod
    def findDevicesByItem(devices, item):
        vendor = item.get("vendor", None)
        model = item.get("model", None)
        device_type = item.get("device_type", None)
        device_id = item.get("id", None)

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
                    bFound = True
                    break

            if value is not None:
                if bFound:
                    lines[i] = key + '=' + value + '\n'
                else:
                    lines.append(key + '=' + value + '\n')
            else:
                if bFound:
                    lines.pop(i)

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


class ComponentsFile:

    """
    Example:
        [component]
        {
            "vendor": "xxx",
            "model": "yyy",
            "block": "zzz",
            "id": "xxx",
        }
        {
            "vendor": "xxx",
            "model": "yyy",
            "block": "zzz",
        }
        {
            "component_type": "printer",
            "id": "xxx",
        }
        {
            "component_type": "printer",
        }
    """

    _FULLFN = "/etc/udev/components.json"

    @classmethod
    def supplement_components(cls, machine):
        cls._read()

        components = []
        for item in components:
            ret = Handy.findComponentsByItem(machine._components, item)
            if len(ret) > 1:
                raise ConfigError("invalid component found in file %s" % (cls._FULLFN))
            elif len(ret) == 1:
                pass
            elif len(ret) == 0:
                if "vendor" in item:
                    ret = Handy.getVendorModule(item["vendor"]).component_get(item["model"], None)
                else:
                    from .machine import Component
                    ret = Component(None, None, None, item["component_type"])
                ret.set_id(item.get("component_id", None))
                components.append(ret)
            else:
                assert False

        if len(components) > 0:
            for c in components:
                machine.add_component(ComponentDeviceConnectorPropertiesFile.modify_component(c))

    @classmethod
    def _read(cls):
        components = []
        devices = []

        if not os.path.exists(cls._FULLFN):
            return (components, devices)

        def __checkComponent(item):
            vendor = item.get("vendor", None)
            model = item.get("model", None)
            componentType = item.get("component_type", None)

            if vendor is not None:
                if model is not None:
                    if componentType is not None:
                        raise ConfigError("invalid component found in file %s" % (cls._FULLFN))
                else:
                    raise ConfigError("invalid component found in file %s" % (cls._FULLFN))
            else:
                if model is not None:
                    raise ConfigError("invalid component found in file %s" % (cls._FULLFN))
                else:
                    if componentType is None:
                        raise ConfigError("invalid component found in file %s" % (cls._FULLFN))

            if "is_dumb" in item:
                if not item["is_dumb"]:
                    raise ConfigError("invalid component found in file %s" % (cls._FULLFN))

            if "default_offline_reason" in item:
                if not isinstance(item["default_offline_reason"], OfflineReason):
                    raise ConfigError("invalid component found in file %s" % (cls._FULLFN))

        def __checkDevice(item):
            vendor = item.get("vendor", None)
            model = item.get("model", None)
            deviceType = item.get("device_type", None)

            if vendor is not None:
                if model is not None:
                    if deviceType is not None:
                        raise ConfigError("invalid device found in file %s" % (cls._FULLFN))
                else:
                    raise ConfigError("invalid device found in file %s" % (cls._FULLFN))
            else:
                if model is not None:
                    raise ConfigError("invalid device found in file %s" % (cls._FULLFN))
                else:
                    if deviceType is None:
                        raise ConfigError("invalid device found in file %s" % (cls._FULLFN))

            if "is_dumb" in item:
                if not item["is_dumb"]:
                    raise ConfigError("invalid device found in file %s" % (cls._FULLFN))

            if "default_offline_reason" in item:
                if not isinstance(item["default_offline_reason"], OfflineReason):
                    raise ConfigError("invalid device found in file %s" % (cls._FULLFN))

        lines = pathlib.Path(cls._FULLFN).read_text().split("\n")
        section = None
        objStr = None
        for i in range(0, len(lines)):
            line = lines[i]
            if line in ["[component]", "[device]"]:
                section = line
                continue
            if line == "":
                section = None
                continue

            if section == "[component]":
                if line == "{":
                    if objStr is not None:
                        raise ConfigError("invalid line %d in file %s" % (i, cls._FULLFN))
                    objStr = line + "\n"
                    continue
                if line == "}":
                    if objStr is None:
                        raise ConfigError("invalid line %d in file %s" % (i, cls._FULLFN))
                    objStr += line + "\n"
                    item = json.loads(objStr)
                    __checkComponent(item)
                    components.append(item)
                    continue
                if objStr is not None:
                    objStr += line + "\n"
                continue

            if section == "[device]":
                if line == "{":
                    if objStr is not None:
                        raise ConfigError("invalid line %d in file %s" % (i, cls._FULLFN))
                    objStr = line + "\n"
                    continue
                if line == "}":
                    if objStr is None:
                        raise ConfigError("invalid line %d in file %s" % (i, cls._FULLFN))
                    objStr += line + "\n"
                    item = json.loads(objStr)
                    __checkDevice(item)
                    devices.append(item)
                    continue
                if objStr is not None:
                    objStr += line + "\n"
                continue

        return (components, devices)

    @classmethod
    def generate(cls, machine):
        buf = ""

        buf += "[component]\n"
        for c in machine._components:
            item = dict()
            if c.get_vendor() is not None:
                item["vendor"] = c.get_vendor()
                item["model"] = c.get_model()
            else:
                item["component_type"] = c.get_component_type()
            if c.get_id() is not None:
                item["id"] = c.get_id()
            buf += json.dumps(item, indent=4)
            buf += "\n"
        buf += "\n"

        buf += "[device]\n"
        for c in machine._devices:
            item = dict()
            if c.get_vendor() is not None:
                item["vendor"] = c.get_vendor()
                item["model"] = c.get_model()
            else:
                item["device_type"] = c.get_device_type()
            if c.get_id() is not None:
                item["id"] = c.get_id()
            buf += json.dumps(item, indent=4)
            buf += "\n"
        buf += "\n"

        return (cls._FULLFN, buf)

    @classmethod
    def write(cls, machine):
        fullfn, buf = cls.generate(machine)
        os.makedirs(os.path.dirname(fullfn), exist_ok=True)
        with open(fullfn, "w") as f:
            f.write(buf)


class ComponentDeviceConnectorPropertiesFile:

    """
    Example:
        [component]
        {
            "matcher": "xxx",
            "serial": "xxx",
            "is_dumb": true,
            "default_offline_reason": "xxx",
            "name": "xxx",
            "is_peripheral": true
        }

        [device]
        {
            "matcher": "xxx",
            "name": "xxx"
        }

        [connector]
        {
            "matcher": "xxx",
            "peer_connector_matcher": "xxx",
            "name": "xxx",
            "is_peripheral_connector": true
        }
    """

    _FULLFN = "/etc/udev/component-device-connector-properties.json"
    _DATA_MAP = None
    _MODIFY_COMPONENT_MATCHER = None
    _MODIFY_DEVICE_MATCHER = None
    _MODIFY_CONNECTOR_MATCHER = None

    @classmethod
    def modify_component(cls, component):
        cls._read()
        cls._MODIFY_COMPONENT_MATCHER.evaluate(component)
        return component

    @classmethod
    def modify_device(cls, device):
        cls._read()
        cls._MODIFY_DEVICE_MATCHER.evaluate(device)
        return device

    @classmethod
    def modify_connector(cls, connector):
        cls._read()
        cls._MODIFY_CONNECTOR_MATCHER.evaluate(connector)
        return connector

    @classmethod
    def add_properties_to_components_devices_connectors(cls, machine):
        cls._read()

        cMatcher = MatchComponentInMachine(machine)
        for item in cls._DATA_MAP["component"]:
            cMatcher.add_expression(item["mactcher"], functools.partial(cls._processComponent, item))
        cMatcher.evaluate()

        dMatcher = MatchDeviceInMachine(machine)
        for item in cls._DATA_MAP["device"]:
            cMatcher.add_expression(item["mactcher"], functools.partial(cls._processDevice, item))
        dMatcher.evaluate()

        xMatcher = MatchConnectorInMachine(machine)
        for item in cls._DATA_MAP["connector"]:
            cMatcher.add_expression(item["mactcher"], functools.partial(cls._processConnector, item))
        xMatcher.evaluate()

    @classmethod
    def _read(cls):
        if cls._DATA_MAP is not None:
            return

        ret = {}
        ret["component"] = []
        ret["device"] = []
        ret["connector"] = []

        if os.path.exists(cls._FULLFN):
            lines = pathlib.Path(cls._FULLFN).read_text().split("\n")
            sections = ["[%s]" % x for x in ret.keys()]
            section = None
            objStr = None
            for i in range(0, len(lines)):
                line = lines[i]
                if line in sections:
                    section = line[1:-1]
                    continue
                if line == "":
                    section = None
                    continue

                if section == "component":
                    if line == "{":
                        if objStr is not None:
                            raise ConfigError("invalid line %d in file %s" % (i, cls._FULLFN))
                        objStr = line + "\n"
                        continue
                    if line == "}":
                        if objStr is None:
                            raise ConfigError("invalid line %d in file %s" % (i, cls._FULLFN))
                        objStr += line + "\n"
                        ret["component"].append(json.loads(objStr))
                        continue
                    if objStr is not None:
                        objStr += line + "\n"
                    continue

                if section == "device":
                    if line == "{":
                        if objStr is not None:
                            raise ConfigError("invalid line %d in file %s" % (i, cls._FULLFN))
                        objStr = line + "\n"
                        continue
                    if line == "}":
                        if objStr is None:
                            raise ConfigError("invalid line %d in file %s" % (i, cls._FULLFN))
                        objStr += line + "\n"
                        ret["device"].append(json.loads(objStr))
                        continue
                    if objStr is not None:
                        objStr += line + "\n"
                    continue

                if section == "connector":
                    if line == "{":
                        if objStr is not None:
                            raise ConfigError("invalid line %d in file %s" % (i, cls._FULLFN))
                        objStr = line + "\n"
                        continue
                    if line == "}":
                        if objStr is None:
                            raise ConfigError("invalid line %d in file %s" % (i, cls._FULLFN))
                        objStr += line + "\n"
                        ret["connector"].append(json.loads(objStr))
                        continue
                    if objStr is not None:
                        objStr += line + "\n"
                    continue

        cls._DATA_MAP = ret

        cls._MODIFY_COMPONENT_MATCHER = MatchComponent()
        for item in ret["component"]:
            cls._MODIFY_COMPONENT_MATCHER.add_expression(item["mactcher"], functools.partial(cls._modifyComponent, item))

        cls._MODIFY_DEVICE_MATCHER = MatchDevice()
        for item in ret["component"]:
            cls._MODIFY_DEVICE_MATCHER.add_expression(item["mactcher"], functools.partial(cls._modifyDevice, item))

        cls._MODIFY_CONNECTOR_MATCHER = MatchConnector()
        for item in ret["component"]:
            cls._MODIFY_CONNECTOR_MATCHER.add_expression(item["mactcher"], functools.partial(cls._modifyConnector, item))

    @classmethod
    def _modifyComponent(cls, item, component):
        if "is_dumb" in item:
            if not item["is_dumb"]:
                raise ConfigError("invalid component found in file %s" % (cls._FULLFN))
            component.set_dumb(pre_ready_call=True)

        if "default_offline_reason" in item:
            if not isinstance(item["default_offline_reason"], OfflineReason):
                raise ConfigError("invalid component found in file %s" % (cls._FULLFN))
            component.set_default_offline_reason(item["default_offline_reason"], pre_ready_call=True)

    @classmethod
    def _modifyDevice(cls, item, device):
        pass

    @classmethod
    def _modifyConnector(cls, item, connector):
        if "peer_connector_matcher" in item:
            connector.set_peer_connector_matcher(item["peer_connector_matcher"], pre_ready_call=True)

    @classmethod
    def _processComponent(cls, item, component):
        if "serial" in item:
            component.set_serial(item["serial"], pre_ready_call=True)
        if "name" in item:
            component.set_name(item["name"], pre_ready_call=True)
        if "is_peripheral" in item:
            if not item["is_peripheral"]:
                raise ConfigError("invalid component found in file %s" % (cls._FULLFN))
            component.set_peripheral(item["is_peripheral"], pre_ready_call=True)

    @staticmethod
    def _processDevice(item, device):
        if "name" in item:
            device.set_name(item["name"], pre_ready_call=True)

    @classmethod
    def _processConnector(cls, item, connector):
        if "name" in item:
            connector.set_name(item["name"], pre_ready_call=True)
        if "is_peripheral_connector" in item:
            if not item["is_peripheral_connector"]:
                raise ConfigError("invalid connector found in file %s" % (cls._FULLFN))
            connector.set_peripheral(item["is_peripheral_connector"], pre_ready_call=True)


class SysSnapshotProber:

    def __init__(self, sysSnapshot):
        self._sysSnapshot = sysSnapshot
        self._exprDict = dict()

    def add_expression(self, expression, func):
        assert expression not in self._exprDict
        self._exprDict[expression] = func

    def evaluate(self):
        for expr, func in self._exprDict.items():
            exprObj = Expression(expr)
            self._resetVariables()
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


class MatchComponent:
    
    def __init__(self):
        self._exprDict = dict()

    def add_expression(self, expression, func):
        assert expression not in self._exprDict
        self._exprDict[expression] = func

    def evaluate(self, component):
        self._component = component
        bOk = False
        for expr, func in self._exprDict.items():
            exprObj = Expression(expr)
            if exprObj.evaluate(self._getVariables()):
                assert not bOk
                func(self._component)
                bOk = True
        del self._component

    def _getVariables(self):
        return [
            ("component", self._component),
        ]


class MatchDevice:
    
    def __init__(self):
        self._exprDict = dict()

    def add_expression(self, expression, func):
        assert expression not in self._exprDict
        self._exprDict[expression] = func

    def evaluate(self, device):
        self._device = device
        bOk = False
        for expr, func in self._exprDict.items():
            exprObj = Expression(expr)
            if exprObj.evaluate(self._getVariables()):
                assert not bOk
                func(self._device)
                bOk = True
        del self._device

    def _getVariables(self):
        return [
            ("device", self._device),
        ]


class MatchConnector:
    
    def __init__(self):
        self._exprDict = dict()

    def add_expression(self, expression, func):
        assert expression not in self._exprDict
        self._exprDict[expression] = func

    def evaluate(self, connector):
        self._connector = connector
        bOk = False
        for expr, func in self._exprDict.items():
            exprObj = Expression(expr)
            if exprObj.evaluate(self._getVariables()):
                assert not bOk
                func(self._connector)
                bOk = True
        del self._connector

    def _getVariables(self):
        return [
            ("connector", self._connector),
        ]


class MatchComponentInMachine:

    def __init__(self, machine):
        self._machine = machine
        self._exprDict = dict()

    def add_expression(self, expression, func):
        assert expression not in self._exprDict
        self._exprDict[expression] = func

    def evaluate(self):
        for expr, func in self._exprDict.items():
            exprObj = Expression(expr)
            self._resetVariables()
            while not self._eof():
                if exprObj.evaluate(self._getVariables()):
                    func(self._machine._components[self._index])
                self._next()

    def _getVariables(self):
        return [
            ("component", self._machine._components[self._index]),
        ]

    def _resetVariables(self):
        self._index = -1
        self._next()

    def _next(self):
        self._index += 1

    def _eof(self):
        return self._index >= self._machine._components


class MatchDeviceInMachine:

    def __init__(self, machine):
        self._machine = machine
        self._exprDict = dict()

    def add_expression(self, expression, func):
        assert expression not in self._exprDict
        self._exprDict[expression] = func

    def evaluate(self):
        for expr, func in self._exprDict.items():
            exprObj = Expression(expr)
            self._resetVariables()
            while not self._eof():
                if exprObj.evaluate(self._getVariables()):
                    if self._componentIndex is not None:
                        func(self._machine._components[self._componentIndex]._getDevices()[self._index])
                    else:
                        func(self._machine._devices[self._index])
                self._next()

    def _getVariables(self):
        if self._componentIndex is not None:
            return [
                ("component", self._machine._components[self._componentIndex]),
                ("device", self._machine._components[self._componentIndex]._getDevices()[self._index])
            ]
        else:
            return [
                ("component", None),
                ("device", self._machine._devices[self._index])
            ]

    def _resetVariables(self):
        if len(self._machine._components) > 0:
            self._componentIndex = 0                # iterating component.device
        else:
            self._componentIndex = None             # iterating machine.device
        self._index = -1

    def _next(self):
        while True:
            if self._componentIndex is not None:
                if self._index < len(self._machine._components[self._componentIndex]._getDevices()) - 1:
                    self._index += 1
                    break
                else:
                    if self._componentIndex < len(self._machine._components) - 1:
                        self._componentIndex += 1
                        self._index = -1
                        continue
                    else:
                        self._componentIndex = None
                        self._index = -1
                        continue
            else:
                if self._index < len(self._machine._devices) - 1:
                    self._index += 1
                    break
                else:
                    self._index = None
                    break

    def _eof(self):
        return self._index is None


class MatchConnectorInMachine:

    def __init__(self, machine):
        self._machine = machine
        self._exprDict = dict()

    def add_expression(self, expression, func):
        assert expression not in self._exprDict
        self._exprDict[expression] = func

    def evaluate(self):
        for expr, func in self._exprDict.items():
            exprObj = Expression(expr)
            self._resetVariables()
            while not self._eof():
                if exprObj.evaluate(self._getVariables()):
                    if self._componentIndex is not None:
                        func(self._machine._components[self._componentIndex]._getConnectors()[self._index])
                    else:
                        func(self._machine._connectors[self._index])
                self._next()

    def _getVariables(self):
        if self._componentIndex is not None:
            return [
                ("component", self._machine._components[self._componentIndex]),
                ("connector", self._machine._components[self._componentIndex]._getConnectors()[self._index])
            ]
        else:
            return [
                ("component", None),
                ("connector", self._machine._connectors[self._index])
            ]

    def _resetVariables(self):
        if len(self._machine._components) > 0:
            self._componentIndex = 0                # iterating component.connector
        else:
            self._componentIndex = None             # iterating machine.connector
        self._index = -1

    def _next(self):
        while True:
            if self._componentIndex is not None:
                if self._index < len(self._machine._components[self._componentIndex]._getDevices()) - 1:
                    self._index += 1
                    break
                else:
                    if self._componentIndex < len(self._machine._components) - 1:
                        self._componentIndex += 1
                        self._index = -1
                        continue
                    else:
                        self._componentIndex = None
                        self._index = -1
                        continue
            else:
                if self._index < len(self._machine._connectors) - 1:
                    self._index += 1
                    break
                else:
                    self._index = None
                    break

    def _eof(self):
        return self._index is None


class MatchDeviceInComponent:

    def __init__(self, component):
        self._component = component
        self._exprDict = dict()

    def add_expression(self, expression, func):
        assert expression not in self._exprDict
        self._exprDict[expression] = func

    def evaluate(self):
        for expr, func in self._exprDict.items():
            exprObj = Expression(expr)
            self._resetVariables()
            while not self._eof():
                if exprObj.evaluate(self._getVariables()):
                    func(self._component.get_all_devices()[self._index])
                self._next()

    def _getVariables(self):
        return [
            ("device", self._component.get_all_devices()[self._index])
        ]

    def _resetVariables(self):
        self._index = -1

    def _next(self):
        while True:
            if self._index < len(self._component.get_all_devices()) - 1:
                self._index += 1
                break
            else:
                self._index = None
                break

    def _eof(self):
        return self._index is None


class MatchConnectorInComponent:

    def __init__(self, component):
        self._component = component
        self._exprDict = dict()

    def add_expression(self, expression, func):
        assert expression not in self._exprDict
        self._exprDict[expression] = func

    def evaluate(self):
        for expr, func in self._exprDict.items():
            exprObj = Expression(expr)
            self._resetVariables()
            while not self._eof():
                if exprObj.evaluate(self._getVariables()):
                    func(self._component.get_all_connectors()[self._index])
                self._next()

    def _getVariables(self):
        return [
            ("connector", self._component.get_all_connectors()[self._index])
        ]

    def _resetVariables(self):
        self._index = -1

    def _next(self):
        while True:
            if self._index < len(self._component.get_all_connectors()) - 1:
                self._index += 1
                break
            else:
                self._index = None
                break

    def _eof(self):
        return self._index is None