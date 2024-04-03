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
import json
import pathlib
import functools
import atomicwrites
from .types import MachineType, PersistWhenOffline, OfflineReason
from .errors import ConfigError
from .match import MatchMachine, MatchComponent, MatchDevice, MatchConnector


class Handy:

    @functools.cache
    @staticmethod
    def getVendorNames():
        selfDir = os.path.dirname(os.path.realpath(__file__))
        vendorsDir = os.path.join(selfDir, "vendors")
        ret = [x for x in os.listdir(vendorsDir) if not x.startswith("__")]
        assert all([os.path.isdir(os.path.join(vendorsDir, x)) for x in ret])
        ret.sort()
        return ret

    @classmethod
    def getVendorPlugins(cls):
        return [cls.getVendorPlugin(x) for x in Handy.getVendorNames()]

    @functools.cache
    @staticmethod
    def getVendorPlugin(vendorName):
        selfDir = os.path.dirname(os.path.realpath(__file__))
        vendorDir = os.path.join(selfDir, "vendors", vendorName)

        indexDict = None
        with open(os.path.join(vendorDir, "__index__.json")) as f:
            indexDict = json.load(f)

        if indexDict["vendor_type"] == "standard":
            from .vendor_plugin_standard import VendorPluginStandard
            return VendorPluginStandard(vendorDir, indexDict)
        elif indexDict["vendor_type"] == "custom":
            try:
                exec("from .vendors.%s import VendorPluginImpl" % (vendorName))
                return eval("VendorPluginImpl()")
            except ModuleNotFoundError:
                assert False
        else:
            assert False

    @staticmethod
    def getComponent(self, vendor, model, block):
        return Handy.getVendorPlugin(vendor).get_component(model, block)

    @staticmethod
    def getDevice(self, vendor, model, block):
        return Handy.getVendorPlugin(vendor).get_device(model, block)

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

    @classmethod
    def machineHasDuplicateIds(cls, obj):
        return False
        # return cls._hasDuplicateX(obj,
        #                           lambda m: (None, None),
        #                           lambda c: (c.get_type(), c.get_id()),
        #                           lambda d: (d._parent, d.get_type(), d.get_id()),
        #                           lambda x: x[1] is not None)

    @classmethod
    def machineHasDuplicateNames(cls, obj):
        return False
        # return cls._hasDuplicateX(obj,
        #                           lambda m: m.get_name(),
        #                           lambda c: c.get_name(),
        #                           lambda d: d.get_name(),
        #                           lambda x: x is not None)

    @classmethod
    def machineHasDuplicateLocations(cls, obj):
        return False
        # return cls._hasDuplicateX(obj,
        #                           lambda m: m.get_name(),
        #                           lambda c: c.get_name(),
        #                           lambda d: d.get_name(),
        #                           lambda x: x is not None)

    @staticmethod
    def _hasDuplicateX(obj, machineFunc, componentFunc, deviceFunc, validTestFunc):

        def _getForMachine(obj):
            tlist = [machineFunc(obj)]
            for c in obj._components:
                tlist.append(componentFunc(c))
                for d in c._getDevices():
                    tlist.append(deviceFunc(d))
            for d in obj._devices:
                tlist.append(deviceFunc(d))
            return tlist

        def _getForComponent(obj):
            tlist = []
            tlist.append(componentFunc(obj))
            for d in obj._devices:
                tlist.append(deviceFunc(obj))
            return tlist

        if isinstance(obj, Machine):
            tlist = _getForMachine(obj)
        elif isinstance(obj, Component):
            if obj._parent is not None:
                tlist = _getForMachine(obj._parent)
            else:
                tlist = _getForComponent(obj)
        elif isinstance(obj, Device):
            if obj._parent is not None:
                if obj._parent._parent is not None:
                    tlist = _getForMachine(obj._parent._parent)
                else:
                    tlist = _getForComponent(obj._parent)
            else:
                return False
        else:
            assert False

        tlist = [x for x in tlist if validTestFunc(x)]
        return len(set(tlist)) == len(tlist)


class MachineInfoFile:

    PATH = "/etc/machine-info"

    # cache for getMachineInfo()
    _machineInfo = None

    @staticmethod
    def checkMachineName(machine_name):
        if machine_name is None:
            return False
        return True

    @classmethod
    def getMachineInfo(cls):
        if cls._machineInfo is not None:
            return cls._machineInfo

        ret = dict()
        if os.path.exists(cls.PATH):
            with open(cls.PATH, "r") as f:
                for line in f.read().split("\n"):
                    if line.startswith("#"):
                        continue
                    m = re.fullmatch("(.*?)=(.*)", line)
                    if m is None:
                        continue
                    ret[m.group(1)] = m.group(2).strip("\"")

        cls._machineInfo = ret
        return ret

    @classmethod
    def getChassisType(cls):
        value = cls.getMachineInfo().get("CHASSIS", None)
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

    @classmethod
    def getMachineName(cls):
        return cls.getMachineInfo().get("PRETTY_HOSTNAME", None)

    @classmethod
    def saveMachineInfo(cls, data):
        with open(cls.PATH, 'r') as f:
            lines = f.readlines()

        for key, value in data:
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

        with atomicwrites.atomic_write(cls.PATH, overwrite=True) as f:
            f.writelines(lines)

        cls._machineInfo = None

    @classmethod
    def saveChassisType(cls, chassis_type):
        _valueDict = {
            MachineType.COMPUTER: "computer",
            MachineType.LAPTOP: "laptop",
            MachineType.TABLET: "tablet",
            MachineType.HANDSET: "handset",
            MachineType.SERVER: "server",
            MachineType.VM: "vm",
        }

        with open(cls.PATH, 'r') as f:
            lines = f.readlines()

        bFound = False
        for i, line in enumerate(lines):
            if line.startswith('CHASSIS='):
                lines[i] = 'CHASSIS=' + _valueDict[chassis_type] + '\n'
                bFound = True
                break
        if not bFound:
            lines.append('CHASSIS=' + _valueDict[chassis_type] + '\n')

        with atomicwrites.atomic_write(cls.PATH, overwrite=True) as f:
            f.writelines(lines)

        cls._machineInfo = None

    @classmethod
    def saveMachineName(cls, machine_name):
        return cls.saveMachineInfo({
            "PRETTY_HOSTNAME", machine_name
        })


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
        components, devices = cls._read()

        for item in components:
            ret = Handy.findComponentsByItem(machine._components, item)

            if len(ret) > 1:
                raise ConfigError("invalid component found in file %s" % (cls._FULLFN))

            if len(ret) == 1:
                if "component_id" in item:
                    ret[0].set_persist_when_offline(PersistWhenOffline.PERSIST_WITH_ID)
                else:
                    ret[0].set_persist_when_offline(PersistWhenOffline.PERSIST_WITHOUT_ID)
                continue

            if len(ret) == 0:
                if "vendor" in item:
                    c = Handy.getVendorPlugin(item["vendor"]).get_component(item["model"], None)
                else:
                    from .machine import Component
                    c = Component(None, None, None, item["component_type"])
                if "component_id" in item:
                    c.set_id(item.get("component_id", None))
                    c.set_persist_when_offline(PersistWhenOffline.PERSIST_WITH_ID)
                else:
                    c.set_persist_when_offline(PersistWhenOffline.PERSIST_WITHOUT_ID)
                machine.add_component(ComponentDeviceConnectorPropertiesFile.modify_component(c))
                continue

            assert False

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

        for c in machine._components:
            item = dict()
            if c.get_vendor() is not None:
                item["vendor"] = c.get_vendor()
                item["model"] = c.get_model()
            item["component_type"] = c.get_type()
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
            "match_component": "xxx",
            "serial": "xxx",
            "is_dumb": true,
            "default_offline_reason": "xxx",
            "name": "xxx",
        }
        {
            "match_device": "xxx",
            "name": "xxx"
        }
        {
            "match_connector": "xxx",
            "peer_connector_matcher": "xxx",
            "name": "xxx",
        }
    """

    _FULLFN = "/etc/udev/component-device-connector-properties.json"
    _DATA_MAP = None

    @classmethod
    def modify_component(cls, component):
        cls._read()

        m = MatchComponent()
        for item in cls._DATA_MAP["component"]:
            m.add_expression(item["mactcher"], functools.partial(cls._modifyComponent, item))
        m.evaluate(component)

        return component

    @classmethod
    def modify_device(cls, device):
        cls._read()

        m = MatchDevice()
        for item in cls._DATA_MAP["device"]:
            m.add_expression(item["mactcher"], functools.partial(cls._modifyDevice, item))
        m.evaluate(device)

        return device

    @classmethod
    def modify_connector(cls, connector):
        cls._read()

        m = MatchConnector()
        for item in cls._DATA_MAP["connector"]:
            m.add_expression(item["mactcher"], functools.partial(cls._modifyConnector, item))
        m.evaluate(connector)

        return connector

    @classmethod
    def add_properties_to_components_devices_connectors(cls, machine):
        cls._read()

        m = MatchMachine()
        for item in cls._DATA_MAP["component"]:
            m.add_expression("component", item["mactcher"], functools.partial(cls._addPropertiesForComponent, item))
        for item in cls._DATA_MAP["device"]:
            m.add_expression("device", item["mactcher"], functools.partial(cls._addPropertiesForDevice, item))
        for item in cls._DATA_MAP["connector"]:
            m.add_expression("connector", item["mactcher"], functools.partial(cls._addPropertiesForConnector, item))
        m.evaluate(machine)

    @classmethod
    def _read(cls):
        if cls._DATA_MAP is not None:
            return

        cls._DATA_MAP = {
            "component": [],
            "device": [],
            "connector": []
        }

        if not os.path.exists(cls._FULLFN):
            return

        lines = pathlib.Path(cls._FULLFN).read_text().split("\n")
        objStr = None
        for i in range(0, len(lines)):
            line = lines[i].strip()

            if line == "{":
                if objStr is not None:
                    raise ConfigError("invalid line %d in file %s" % (i, cls._FULLFN))
                objStr = line + "\n"
                continue

            if line == "}":
                if objStr is None:
                    raise ConfigError("invalid line %d in file %s" % (i, cls._FULLFN))
                objStr += line + "\n"
                obj = json.loads(objStr)
                if "match_component" in obj:
                    obj["match"] = obj.pop("match_component")
                    cls._DATA_MAP["component"].append(obj)
                elif "match_device" in obj:
                    obj["match"] = obj.pop("match_device")
                    cls._DATA_MAP["device"].append(obj)
                elif "match_connector" in obj:
                    obj["match"] = obj.pop("match_connector")
                    cls._DATA_MAP["connector"].append(obj)
                else:
                    raise ConfigError("invalid line %d in file %s" % (i, cls._FULLFN))
                objStr = None
                continue

            if objStr is None:
                if line == "" or line.startswith("#"):
                    continue
                else:
                    raise ConfigError("invalid line %d in file %s" % (i, cls._FULLFN))

            objStr += line + "\n"

        if objStr is not None:
            raise ConfigError("invalid content in file %s" % (cls._FULLFN))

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
    def _addPropertiesForComponent(cls, item, component):
        if "serial" in item:
            component.set_serial(item["serial"], pre_ready_call=True)
        if "name" in item:
            component.set_name(item["name"], pre_ready_call=True)

    @staticmethod
    def _addPropertiesForDevice(item, device):
        if "name" in item:
            device.set_name(item["name"], pre_ready_call=True)

    @classmethod
    def _addPropertiesForConnector(cls, item, connector):
        if "name" in item:
            connector.set_name(item["name"], pre_ready_call=True)
