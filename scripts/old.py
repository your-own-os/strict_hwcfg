        # use udev to recognize vendor and model
        if vendor is None:
            ret = udevContext.list_devices(path="/devices/virtual/dmi/id")
            if len(ret) > 0:
                assert len(ret) == 1
                ret = ret[0]
                vendor = ret.properties("ID_VENDOR")
                model = ret.properties("ID_MODEL")



    # def get_monitor_layout(self):
    #     pass

    # def get_loudspeaker_layout(self):
    #     pass




        if os.path.exists("/usr/bin/bluetoothctl"):
            for line in subprocess.check_output(["bluetoothctl", "devices"], universal_newlines=True).split("\n"):
                m = re.fullmatch(r"Device (.*) (\S+)", line)
                if m is not None:
                    self._bluetoothDevices.append(self.BluetoothDevice(m.group(2), m.group(1)))


    def get_kernel_config(self, operation):
        assert self.__ready()
        assert not self.is_dumb()
        if operation == KernelConfigType.DISABLE:
            return None

    def get_kernel_cmdline_paramter(self, operation):
        assert self.__ready()
        assert not self.is_dumb()
        if operation == KernelCmdlineParameterType.DISABLE:
            return None
        else:
            assert False

    def get_lmsensors_config_file(self):
        assert self.__ready()
        # FIXME



        # read:  self.get_kernel_config(), self.get_kernel_cmdline_paramter(), self.get_lmsensors_config_file()
        #        Runtime properties, only "attached Device object" can do the above operations
        # write: Runtime properties, not writable
        pass
    






        # match rules duplication check
        if not component.is_dumb():
            if component.name is not None:
                for c in self._components:
                    if Handy.compareMatchRules(component.get_match_rules(), c.get_match_rules()):
                        assert False
                for c in self._components:
                    for d in c._devices:
                        if Handy.compareMatchRules(component.get_match_rules(), d.get_match_rules()):
                            assert False
                for d in self._devices:
                    if Handy.compareMatchRules(component.get_match_rules(), d.get_match_rules()):
                        assert False
            else:
                for c in self._components:
                    if c.get_name() is not None:
                        if Handy.compareMatchRules(component.get_match_rules(), c.get_match_rules()):
                            assert False
                for c in self._components:
                    for d in c._devices:
                        if d.get_name() is not None:
                            if Handy.compareMatchRules(component.get_match_rules(), d.get_match_rules()):
                                assert False
                for d in self._devices:
                    if d.get_name() is not None:
                        if Handy.compareMatchRules(component.get_match_rules(), d.get_match_rules()):
                            assert False
            for device in component._devices:
                if not device.is_dumb():
                    if device.get_name() is not None:
                        for c in self._components:
                            if Handy.compareMatchRules(device.get_match_rules(), c.get_match_rules()):
                                assert False
                        for c in self._components:
                            for d in c._devices:
                                if Handy.compareMatchRules(device.get_match_rules(), d.get_match_rules()):
                                    assert False
                        for d in self._devices:
                            if Handy.compareMatchRules(device.get_match_rules(), d.get_match_rules()):
                                assert False
                    else:
                        for c in self._components:
                            if c.get_name() is not None:
                                if Handy.compareMatchRules(device.get_match_rules(), c.get_match_rules()):
                                    assert False
                        for c in self._components:
                            for d in c._devices:
                                if d.get_name() is not None:
                                    if Handy.compareMatchRules(device.get_match_rules(), d.get_match_rules()):
                                        assert False
                        for d in self._devices:
                            if d.get_name() is not None:
                                if Handy.compareMatchRules(device.get_match_rules(), d.get_match_rules()):
                                    assert False


    @abc.abstractmethod
    def device_detect(self, device):
        pass



        # supplement by udev devices
        for udevDev in udevContext.list_devices():
            # supplement component by udev devices
            if True:
                obj = Handy.findComponentFromComponentListByUdevDev(ret._components, udevDev)
                if obj is None:
                    componentVendor = udevDev.get("ID_COMPONENT_VENDOR", None)
                    componentModel = udevDev.get("ID_COMPONENT_MODEL", None)
                    componentType = udevDev.get("ID_COMPONENT_TYPE", None)
                    if componentVendor is not None:
                        if componentModel is None:
                            raise ConfigError("no ID_COMPONENT_MODEL property found for udev device %s" % (udevDev.path))
                        if componentType is not None:
                            raise ConfigError("redundant ID_COMPONENT_TYPE property found for udev device %s" % (udevDev.path))
                        obj = Handy.getVendorModule(componentVendor).component_get(componentModel, None)
                    elif componentModel is not None:
                        raise ConfigError("no ID_COMPONENT_VENDOR property found for udev device %s" % (udevDev.path))
                    elif componentType is not None:
                        obj = Component(component_type=componentType)
                    else:
                        raise ConfigError("invalid udev device %s" % (udevDev.path))
                    obj._parent = ret
                    ret._components.append(obj)

                if obj is not None:
                    obj._setName(udevDev.get("ID_COMPONENT_NAME", None))
                    if "ID_COMPONENT_DISABLEABLE" in udevDev:
                        if udevDev["ID_COMPONENT_DISABLEABLE"] == 1:
                            obj._setDisableable(True)         # may override vendor-plugin value
                        elif udevDev["ID_COMPONENT_DISABLEABLE"] == 0:
                            obj._setDisableable(False)        # may override vendor-plugin value
                        else:
                            raise ConfigError("invalid ID_COMPONENT_DISABLEABLE property found for udev device %s" % (udevDev.path))
                    if "ID_COMPONENT_REMOVABLE" in udevDev:
                        if udevDev["ID_COMPONENT_REMOVABLE"] == 1:
                            obj._setRemovable(True)           # may override vendor-plugin value
                        elif udevDev["ID_COMPONENT_REMOVABLE"] == 0:
                            obj._setRemovable(False)          # may override vendor-plugin value
                        else:
                            raise ConfigError("invalid ID_COMPONENT_REMOVABLE property found for udev device %s" % (udevDev.path))
                    if "ID_COMPONENT_PERIPHERAL" in udevDev:
                        if udevDev["ID_COMPONENT_PERIPHERAL"] == 1:
                            obj._setPeripheral(True)          # may override vendor-plugin value
                        elif udevDev["ID_COMPONENT_PERIPHERAL"] == 0:
                            obj._setPeripheral(False)         # may override vendor-plugin value
                        else:
                            raise ConfigError("invalid ID_COMPONENT_PERIPHERAL property found for udev device %s" % (udevDev.path))
                    continue

            # FIXME: supplement device by udev devices
            pass


        [component]
        component_type=="headset" : name="My HeadSet"
        vendor=="sony", model=="wh-1000xm3" : name="My Sony HeadSet"
        vendor=="canon", model=="g5080" : name="My Printer", default_offline_reason="power_off", is_peripheral=true

        [device]
        vendor=="sony", model=="wh-1000xm3" : name="My Sony HeadSet"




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



    
        # FIXME: for lm-sensors plugin
        # check sensor.conf is good
        # check the result of sensor-detect is same as sensor.conf



class MatchFuncName(enum.Enum):
    BUS = "MatchBus"
    VID = "MatchVendorId"
    PID = "MatchProductId"
    VERSION = "MatchVersion"
    DMI = "MatchDMIModalias"
    UDEV_TYPE = "MatchUdevType"
    UDEV_ENV = "MatchUdevEnv"
    DT = "MatchDeviceTree"


#    NAME = "MatchName"

class Matcher:
    pass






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










class ComponentDevicePropertiesFile:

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
            for c in machine._components:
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
            for d in machine._devices:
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
                        d2 = Device(None, None, None, deviceType, None)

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

        buf += "[component]\n"
        for c in machine._components:
            item = dict()
            item["key_fields"] = c.get_key_fields()
            for kf in item["key_fields"]:
                item[kf] = eval("c.get_%s()" % (kf))
            if c.get_name() is not None:
                item["name"] = c._get_name()
            if c.is_peripheral():
                item["is_peripheral"] = True
            if c.has_set_dumb():
                item["is_dumb"] = True
            buf += json.dumps(item, indent=4)
            buf += "\n"

        buf += "\n"

        buf += "[device]\n"
        for c in machine._devices:
            item = dict()
            item["key_fields"] = c.get_key_fields()
            for kf in item["key_fields"]:
                item[kf] = eval("c.get_%s()" % (kf))
            if c.get_name() is not None:
                item["name"] = c._get_name()
            if c.has_set_dumb():
                item["is_dumb"] = True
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

