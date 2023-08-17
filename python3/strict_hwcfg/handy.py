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
import subprocess
from .types import MachineType, OfflineReason
from .errors import ConfigError
from .match import MatchMachine, MatchComponent, MatchDevice, MatchConnector


class Handy:

    @staticmethod
    def getComponent(self, vendor, model, block):
        return Handy.getVendorModule(vendor).component_get(model, block)

    @staticmethod
    def getDevice(self, vendor, model, block):
        return Handy.getVendorModule(vendor).device_get(model, block)

    @staticmethod
    def doNothing(msg):
        pass

    @staticmethod
    def modifyId(self, componentId, instance, pre_ready_call=True):
        xId = instance.get_id()
        if xId is not None and "%I" in xId:
            assert self._id is not None
            instance.set_id(xId.replace("%I", componentId), pre_ready_call=pre_ready_call)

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
        if "is_peripheral" in item:
            if not item["is_peripheral"]:
                raise ConfigError("invalid component found in file %s" % (cls._FULLFN))
            component.set_peripheral(item["is_peripheral"], pre_ready_call=True)

    @staticmethod
    def _addPropertiesForDevice(item, device):
        if "name" in item:
            device.set_name(item["name"], pre_ready_call=True)

    @classmethod
    def _addPropertiesForConnector(cls, item, connector):
        if "name" in item:
            connector.set_name(item["name"], pre_ready_call=True)
        if "is_peripheral_connector" in item:
            if not item["is_peripheral_connector"]:
                raise ConfigError("invalid connector found in file %s" % (cls._FULLFN))
            connector.set_peripheral(item["is_peripheral_connector"], pre_ready_call=True)


class DumbComponent(Component):

    def _evaluate(self, component_id, is_dumb, default_offline_reason):
        return (
            None,   # realId
            True,   # realDumb
            None    # realOfflineReason
        )


class DumbDevice(Device):

    def __init__(self, *kargs, real_id=None):
        super().__init__(*kargs)
        self.__realId = real_id

    def _evaluate(self, device_id):
        if device_id is None:
            device_id = self.__realId

        return (
            device_id,   # realId
            True,        # realDumb
            None         # realOfflineReason
        )


class DumbConnector(Connector):

    def __init__(self, *kargs, real_id=None):
        super().__init__(*kargs)
        self.__realId = real_id

    def _evaluate(self, connector_id):
        if connector_id is None:
            connector_id = self.__realId

        return (
            connector_id,   # realId
            True,           # realDumb
            None            # realOfflineReason
        )
