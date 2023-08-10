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
import copy
import json
import pyudev
import pathlib
import functools
import subprocess
import multiprocessing
from .const import MachineType, ComponentType
from .errors import ConfigError
from .machine import Component, ParentManagedDevice


class Handy:

    @functools.cache
    @staticmethod
    def getVendorNames():
        selfDir = os.path.dirname(os.path.realpath(__file__))
        vendorsDir = os.path.join(selfDir, "vendors")
        ret = os.listdir(vendorsDir)
        assert all([os.path.isdir(os.path.join(vendorsDir, x)) for x in ret])
        return sorted(ret)

    @functools.cache
    @staticmethod
    def getVendorModuleNames():
        return ["vendors.%s" % (x) for x in Handy.getVendorNames()]

    @staticmethod
    def getVendorModule(vendorName):
        try:
            exec("from . import vendors.%s" % (vendorName))
            return eval("vendors.%s.VendorPluginImpl" % (vendorName))
        except ModuleNotFoundError:
            assert False

    @staticmethod
    def doNothing(msg):
        pass

    @staticmethod
    def compareUdevDevAndComponent(udevDevice, component):
        for k, v in component.get_udev_match():
            if k not in udevDevice:
                return False
            if udevDevice[k] != v:
                return False
        return True

    @staticmethod
    def compareUdevDevAndDevice(udevDevice, device):
        for k, v in device.get_udev_match():
            if k not in udevDevice:
                return False
            if udevDevice[k] != v:
                return False
        return True

    @staticmethod
    def findComponentFromComponentListByUdevDev(componentList, udevDev):
        for c in componentList:
            if Handy.compareUdevDevAndComponent(udevDev, c):
                return c
        return None

    @staticmethod
    def findComponentFromComponentListByUdevMatch(componentList, udevMatch):
        ret = None
        for c in componentList:
            if c.get_udev_match() == udevMatch:
                assert ret is None
                ret = c
        return ret

    @staticmethod
    def findDeviceFromDeviceListByUdevDev(deviceList, udevDev):
        for d in deviceList:
            if Handy.compareUdevDevAndDevice(udevDev, d):
                return d
        return None

    @staticmethod
    def findDeviceFromDeviceListByUdevMatch(deviceList, udevMatch):
        ret = None
        for d in deviceList:
            if d.get_udev_match() == udevMatch:
                assert ret is None
                ret = d
        return ret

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
        def __init__(self, name, mac_address):
            self.name = name
            self.mac_address = mac_address
            self.used = False

    def __init__(self):
        # data
        self._kernelConfig = None                                       # FIXME

        # data
        self._kernelCmdline = None
        self._kernelCmdlineParsed = None
        if True:
            self._kernelCmdline = pathlib.Path("/proc/cmdline")
        if True:
            self._kernelCmdlineParsed = self._kernelCmdline.split(" ")      # FIXME

        # data
        self._procCpuInfoParsed = []
        try:
            for line in pathlib.Path("/proc/cpuinfo").read_text().split("\n"):
                m = re.fullmatch(r"(.*?)\s+:\s+(.*)", line)
                if m is not None:
                    if m.group(1) == "processor":
                        i = int(m.group(2))
                        assert i == str(len(self._procCpuInfoParsed))
                        self._procCpuInfoParsed.append(self.CpuCore(i))
                        continue
                    else:
                        self._procCpuInfoParsed[-1].properties[m.group(1)] = m.group(2)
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
        if os.path.exists("/usr/bin/bluetoothctl"):
            for line in subprocess.check_output(["bluetoothctl", "devices"]).split("\n"):
                if re.fullmatch("Device (.*) (\\S+)", line):
                    self._bluetoothDevices.append(self.BluetoothDevice(m.group(2), m.group(1)))

    def get_kernel_config(self):
        return self._kernelConfig

    def get_kernel_cmdline(self, bParsed=False):
        if not bParsed:
            return self._kernelCmdline
        else:
            return self._kernelCmdlineParsed

    def get_cpu_cores(self):
        return self._procCpuInfoParsed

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

    def get_all_sub_udev_devices(self, dev):
        ret = []
        for d in self._udevDevices:
            if not d.udevDev["DEVPATH"].startswith(dev.udevDev["DEVPATH"] + "/"):
                continue
            assert not d.used
            ret.append(d)
        return ret

    def use_all_sub_udev_devices(self, d):
        ret = self.get_all_sub_udev_devices(d)
        for d in ret:
            d.used = True
        return ret

    def get_udev_device_tree(self, dev):
        assert not dev.used
        return [dev] + self.get_all_sub_udev_devices(dev)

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
    def readRuleFileAndUpdateComponentsAndDevices(cls, seatName, components, devices):
        assert seatName == "seat-main"

        fullfn = cls._fullfn(seatName)

        retPeripheralDict = dict()

        section = None
        preEnd = False
        for line in pathlib.Path(fullfn).read_text().split("\n"):
            if section is None:
                if line == "# seat":
                    section = "seat"                  # seat section
                elif line == "# component":
                    section = "component"             # component section
                elif line == "# device":
                    section = "device"                # device section
                else:
                    pass
                continue
            else:
                if line == "":
                    if not preEnd:
                        preEnd = True
                    else:
                        section = None          # exit section after two consecutive \n
                        preEnd = False
                    continue

            if section == "seat":
                continue

            if section == "component":
                if "ENV{ID_COMPONENT_" in line:
                    udevMatch = Util.udevRuleGetMatchPart(line)
                    if Handy.findComponentFromComponentListByUdevMatch(udevMatch) is None:                   # don't update a exist component, should use runtime udev info
                        obj = None

                        m = re.search(r'ENV\{ID_COMPONENT_VENDOR\}="(.*?)", ENV\{ID_COMPONENT_MODEL\}="(.*?)"', line)
                        if m is not None:
                            obj = VendorUtil.getVendorModule(m.group(1)).component_get(m.group(2), None)
                            line = line.replace(m.group(0), "")
                        else:
                            m = re.search(r'ENV\{ID_COMPONENT_TYPE\}="(.*?)"', line)
                            if m is not None:
                                obj = Component(component_type=ComponentType(m.group(1)), udev_match=udevMatch)
                                line = line.replace(m.group(0), "")
                            else:
                                raise ConfigError("invalid content in %s" % (fullfn))

                        m = re.search(r'ENV\{ID_COMPONENT_NAME\}="(.*?)"', line)
                        if m is not None:
                            obj._setName(m.group(1))
                            line = line.replace(m.group(0), "")

                        m = re.search(r'ENV\{ID_COMPONENT_DISABLEABLE\}=(1|0)', line)
                        if m is not None:
                            if m.group(1) == "1":
                                obj._setDisableable(True)
                            elif m.group(1) == "0":
                                obj._setDisableable(False)
                            else:
                                assert False
                            line = line.replace(m.group(0), "")

                        m = re.search(r'ENV\{ID_COMPONENT_REMOVABLE\}=(1|0)', line)
                        if m is not None:
                            if m.group(1) == "1":
                                obj._setRemovable(True)
                            elif m.group(1) == "0":
                                obj._setRemovable(False)
                            else:
                                assert False
                            line = line.replace(m.group(0), "")

                        m = re.search(r'ENV\{ID_COMPONENT_PERIPHERAL\}=(1|0)', line)
                        if m is not None:
                            if m.group(1) == "1":
                                obj._setPeripheral(True)
                            elif m.group(1) == "0":
                                obj._setPeripheral(False)
                            else:
                                assert False
                            line = line.replace(m.group(0), "")

                        # no redundant should exist
                        if "ENV{ID_COMPONENT_" in line:
                            raise ConfigError("invalid content in %s" % (fullfn))

                        components.append(obj)

                continue

            if section == "device":
                # FIXME
                continue

    @classmethod
    def generateRuleFile(cls, seatName, components, devices):
        assert seatName == "seat-main"

        fullfn = cls._fullfn(seatName)

        buf = ""
        if True:
            buf += "# seat\n"
            buf += 'TAG=="seat", ENV{ID_SEAT}="%s"\n' % (seatName)
            buf += "\n"
            buf += "\n"

        if True:
            buf += "# component\n"
            for obj in components:
                buf += obj.get_udev_rule() + "\n"
            buf += "\n"
            buf += "\n"

        if True:
            buf += "# device\n"
            # FIXME
            buf += "\n"
            buf += "\n"

        return (fullfn, buf)

    @classmethod
    def writeRuleFile(cls, seatName, components, devices):
        fullfn, buf = cls.generateRuleFile(seatName, components, devices)
        with open(fullfn, "w") as f:
            f.write(buf)

    @staticmethod
    def _fullfn(seatName):
        return "/etc/udev/rules.d/72-%s.rules" % (seatName)


class ComponentDeviceConfigFile:

    """
    Example:
        [component]
        {
            "key_fields": ["vendor", "model"]
            "vendor": "xxx",
            "model": "yyy",
            "block": "zzz",
            "is_peripheral": true,
            "seat": "seat1",
            "name": "The big fan on desk",
            "is_dumb": true,
        }
        {
            "key_fields": ["component_type"]
            "component_type": "printer",
            "name": "Old printer",
        }
        
        [device]
        {
            "key_fields": ["device_type", "id"]
            "device_type": "pump",
            "id": "1",
            "name": "Main pump",
            "is_dumb": true,
        }
        {
            "key_fields": ["device_type", "id"]
            "device_type": "pump",
            "id": "2",
            "name": "Secondary pump",
            "is_dumb": true,
        }

        [component.device]
        vendor=="sony", model=="wh-1000xm3" : device_type="input" : is_dumb=true
        vendor=="amd", model=="radeon7" : device_type="male_connector_hdmi_1_4" : name="Main Display Port"

    """

    _FULLFN = "/etc/udev/component-device.json"

    @classmethod
    def supplement_components_and_devices(cls, machine):
        if not os.path.exists(cls._FULLFN):
            return

        components = []
        devices = []
        componentDeviceExprList = []

        lines = pathlib.Path(cls._FULLFN).read_text().split("\n")
        section = None
        objStr = None
        for i in range(0, len(lines)):
            line = lines[i]
            if line in ["[component]", "[device]", "[component.device]"]:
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
                    ret = cls._processComponent(machine, json.loads(objStr))
                    if ret is not None:
                        components.append(ret)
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
                    ret = cls._processDevice(machine, json.loads(objStr))
                    if ret is not None:
                        devices.append(ret)
                    continue
                if objStr is not None:
                    objStr += line + "\n"
                continue

            if section == "[component.device]":
                componentDeviceExprList.append(line)
                continue

        machine.add_components(components)
        machine.add_devices(devices)

    @classmethod
    def _processComponent(cls, machine, item):
        c2 = None
        isNew = True
        if True:
            keyFields = item.pop("key_fields")
            for c in machine.get_components(include_disabled=True, include_removed=True):
                if Handy.compareComponentOrDeviceByKeyFields(keyFields, c, item):
                    c2 = c
                    isNew = False
                    break
            if c2 is None:
                vendor = item.pop("vendor", None)
                model = item.pop("model", None)
                componentType = item.pop("component_type", None)
                if vendor is not None:
                    if model is not None:
                        if componentType is not None:
                            raise ConfigError("invalid component found in file %s" % (cls._FULLFN))
                        vendorPluginObj = Handy.getVendorModule(vendor)
                        c2 = vendorPluginObj.component_get(model, None)
                    else:
                        raise ConfigError("invalid component found in file %s" % (cls._FULLFN))
                else:
                    if model is not None:
                        raise ConfigError("invalid component found in file %s" % (cls._FULLFN))
                    else:
                        if componentType is None:
                            raise ConfigError("invalid component found in file %s" % (cls._FULLFN))
                        c2 = Component(None, None, None, componentType, None)

        if "serial" in item:
            c2.set_serial(item.pop("serial"))

        if "seat" in item:
            c2.set_seat(item.pop("seat"))

        if "is_peripheral" in item:
            c2.set_peripheral(item.pop("is_peripheral"))

        if "name" in item:
            c2.set_name(item.pop("name"))

        if "is_dumb" in item:
            c2.set_dumb(item.pop("is_dumb"))

        if "default_offline_reason" in item:
            c2.set_default_offline_reason(item.pop("default_offline_reason"))

        if isNew:
            return c2
        else:
            return None

    @classmethod
    def _processDevice(cls, machine, item):
        d2 = None
        isNew = True
        if True:
            keyFields = item.pop("key_fields")
            for d in machine.get_devices(include_disabled=True, include_removed=True):
                if Handy.compareComponentOrDeviceByKeyFields(keyFields, d, item):
                    d2 = d
                    isNew = False
                    break
            if d2 is None:
                vendor = item.pop("vendor", None)
                model = item.pop("model", None)
                deviceType = item.pop("device_type", None)
                if vendor is not None:
                    if model is not None:
                        if deviceType is not None:
                            raise ConfigError("invalid device found in file %s" % (cls._FULLFN))
                        vendorPluginObj = Handy.getVendorModule(vendor)
                        d2 = vendorPluginObj.device_get(model, None)
                    else:
                        raise ConfigError("invalid device found in file %s" % (cls._FULLFN))
                else:
                    if model is not None:
                        raise ConfigError("invalid device found in file %s" % (cls._FULLFN))
                    else:
                        if deviceType is None:
                            raise ConfigError("invalid device found in file %s" % (cls._FULLFN))
                        d2 = ParentManagedDevice(None, None, None, deviceType, None)

        if "name" in item:
            d2.set_name(item.pop("name"))

        if "has_set_dumb" in item:
            d2.set_dumb(item.pop("has_set_dumb"))

        if "default_offline_reason" in item:
            d2.set_default_offline_reason(item.pop("default_offline_reason"))

        if isNew:
            return d2
        else:
            return None

    @classmethod
    def generate(cls, machine):
        buf = ""
        for c in machine.get_components(include_disabled=True, include_removed=True):
            item = dict()
            if c.get_name() is not None:
                item["name"] = c._get_name()
            if c.is_peripheral():
                item["is_peripheral"] = True
            if c.has_set_dumb():
                item["is_dumb"] = True
            if c.has_set_id():
                item["component_id"] = True







    def write(cls, machine):


        # dumb-componnets
        buf += "[dumb-components]"
        for c in machine.get_components(include_disabled=True, include_removed=True):
            if c.is_dumb():
                data = dict()
                if c.get_vendor() is not None:
                    data["vendor"] = c.get_vendor()
                    data["model"] = c.get_model()
                    data["block"] = c.get_block()
                else:
                    data["component_type"] = c.get_component_type()
                if c.get_serial() is not None:
                    data["serial"] = c.get_serial()
                if c.get_seat() is not None:
                    data["seat"] = c.get_seat()
                if c.is_peripheral():
                    data["is_peripheral"] = True
                if c.get_name() is not None:
                    data["name"] = c.get_name()
                buf += json.dumps(data, indent=4)
        buf += "\n"

        # dumb-devices
        buf += "[dumb-devices]"
        for c in machine.get_devices(include_disabled=True):
            if c.is_dumb():
                data = dict()
                if c.get_vendor() is not None:
                    data["vendor"] = c.get_vendor()
                    data["model"] = c.get_model()
                    data["block"] = c.get_block()
                else:
                    data["device_type"] = c.get_device_type()
                if c.get_name() is not None:
                    data["name"] = c.get_name()
                buf += json.dumps(data, indent=4)
        buf += "\n"

        # save to file
        os.makedirs(os.path.dirname(cls._FULLFN))
        with open(cls._FULLFN, "w") as f:
            f.write(buf)


class _UtilHwDict:

    @staticmethod
    def get(hwSpec):
        if hwSpec is not None:
            ret = copy.deepcopy(hwSpec)
        else:
            ret = dict()

        _UtilHwDict._getCpuInfo(ret)
        _UtilHwDict._getMemInfo(ret)
        _UtilHwDict._getSensorInfo(ret)
        return ret

    @staticmethod
    def _getCpuInfo(ret):
        buf = pathlib.Path("/proc/cpuinfo").read_text()

        ret["cpu"] = dict()

        ret["cpu"]["vendor"] = "Unknown"
        if True:
            m = re.search(r'vendor_id\s*:\s*(\S+)', buf, re.M)
            if m is not None:
                if m.group(1) == "GenuineIntel":
                    ret["cpu"]["vendor"] = "Intel"
                if m.group(1) == "AuthenticAMD":
                    ret["cpu"]["vendor"] = "AMD"

        ret["cpu"]["model"] = "Unknown"
        if True:
            m = re.search(r'model name\s*:\s*(.*)', buf, re.M)
            if m is not None:
                # intel models
                if "i7-4600U" in m.group(1):
                    ret["cpu"]["model"] = "i7-4600U"

                # amd models
                if "Ryzen Threadripper 1920X" in m.group(1):
                    ret["cpu"]["model"] = "Ryzen Threadripper 1920X"
                if "Ryzen Threadripper 2990WX" in m.group(1):
                    ret["cpu"]["model"] = "Ryzen Threadripper 2990WX"

        ret["cpu"]["cores"] = multiprocessing.cpu_count()

    @staticmethod
    def _getMemInfo(ret):
        ret["memory"] = {
            "size": Util.getPhysicalMemorySize(),         # memory size in GiB
        }

    @staticmethod
    def _getSensorInfo(ret):
        ret["sensor"] = dict()


class DevHwCfgDb:

    @staticmethod
    def getDevHwCfg(vendorId, deviceId):
        ret = DevHwCfgDb._doGetDrm(vendorId, deviceId)
        if ret is not None:
            return ret

        return None

    @staticmethod
    def _doGetDrm(vendorId, deviceId):
        # returns: {
        #     "mem": 8,           # unit: GB
        #     "fp64": 760,        # unit: gflops
        #     "fp32": 13200,      # unit: gflops
        #     "fp16": 24500,      # unit: gflops
        # }

        if vendorId == 0x1002 and deviceId == 0x66af:
            # AMD Radeon VII, https://www.amd.com/en/products/graphics/amd-radeon-vii
            return {
                "mem": 16 * 1024 * 1024 * 1024,                # 16GiB
                "fp64": int(3.46 * 1024),                      # 3.46 TFLOPs
                "fp32": int(13.8 * 1024),                      # 13.8 TFLOPs
                "fp16": int(27.7 * 1024),                      # 27.7 TFLOPs
            }

        # unknown device
        return None










# class _PcDiy:

#     def info(self):
#         _tmpHwSpec = {
#             "fan": {
#                 "only-fan": {
#                     "model": "Embedded",
#                     "power": "strong",
#                 },
#             },
#         }

#         ret = ChassisPcAssembled()
#         ret.arch = "amd64"
#         ret.hwDict = _UtilHwDict.get(_tmpHwSpec)
#         ret.chassis_type = Chassis.COMPUTER              # FIXME
#         ret.kernelCfgRules = _Util.kernelCfgRules()
#         ret.useFlags = self._useFlags()
#         ret.grubExtraWaitTime = 0
#         return ret

#     def _useFlags(self):
#         ret = _Util.getUseFlags("amd64")
#         ret.update(_Util.getUseFlags2())
#         return ret

#     def getCase(self, lastUpdateTimeToBeUpdated):
#         return _Util.readHwCfgFile("CASE", lastUpdateTimeToBeUpdated)

#     def getPower(self, lastUpdateTimeToBeUpdated):
#         return _Util.readHwCfgFile("POWER", lastUpdateTimeToBeUpdated)

#     def getMobo(self, lastUpdateTimeToBeUpdated):
#         return None

#     def getCpu(self, lastUpdateTimeToBeUpdated):
#         buf = ""
#         with open("/proc/cpuinfo", "r") as f:
#             buf = f.read()
#         m = re.search("^model name *: (.*)$", buf, re.M)
#         if m is not None:
#             return [m.group(1)]
#         return _Util.readHwCfgFile("CPU", lastUpdateTimeToBeUpdated)

