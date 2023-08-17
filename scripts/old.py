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


    def remove_device(self, device, pre_ready_call=False):
        assert self.__readyCheck(pre_ready_call)

        # pre-remove check
        assert device.is_dumb() or not device.is_online()                     # only dumb or offline device can be removed

        # do remove
        device._parent = None
        self._devices.remove(device)

        # FIXME: how to identify which file should be write
        if not pre_ready_call:
            ComponentDeviceFile.write(self._components, self._devices)






    @classmethod
    def modify_device(cls, device):
        cls._read()

        ret = Handy.findItemsByDevice(cls._DEVICES, device)
        if len(ret) > 1:
            raise ConfigError("invalid device found in file %s" % (cls._FULLFN))
        elif len(ret) == 1:
            item = ret[0]
            if "is_dumb" in item:
                device.set_dumb(pre_ready_call=True)
            if "default_offline_reason" in item:
                device.set_default_offline_reason(OfflineReason(item["default_offline_reason"]), pre_ready_call=True)
            return device
        elif len(ret) == 0:
            return device
        else:
            assert False

    tlist = []
    for item in cls._DEVICES:
        ret = Handy.findDevicesByItem(machine._devices, item)
        if len(ret) > 1:
            raise ConfigError("invalid device found in file %s" % (cls._FULLFN))
        elif len(ret) == 1:
            pass
        elif len(ret) == 0:
            if "vendor" in item:
                ret = Handy.getVendorModule(item["vendor"]).device_get(item["model"], None)
            else:
                from .machine import Device
                ret = Device(None, None, None, item["device_type"])
            ret.set_id(item.get("device_id", None))
            if "is_dumb" in item:
                ret.set_dumb(pre_ready_call=True)
            if "default_offline_reason" in item:
                ret.set_default_offline_reason(OfflineReason(item["default_offline_reason"]), pre_ready_call=True)
            tlist.append(ret)
        else:
            assert False
    if len(tlist) > 0:
        machine._addDevices(tlist)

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
            cls._DEVICES.append(item)
            continue
        if objStr is not None:
            objStr += line + "\n"
        continue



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




        devices = []
        for item in cls._DEVICES:
            ret = Handy.findDevicesByItem(machine._devices, item)
            if len(ret) > 1:
                raise ConfigError("invalid device found in file %s" % (cls._FULLFN))
            elif len(ret) == 1:
                pass
            elif len(ret) == 0:
                if "vendor" in item:
                    ret = Handy.getVendorModule(item["vendor"]).device_get(item["model"], None)
                else:
                    from .machine import Device
                    ret = Device(None, None, None, item["device_type"])
                ret.set_id(item.get("device_id", None))
                devices.append(ret)
            else:
                assert False



    def add_components(self, components, pre_ready_call=False):
        assert self.__readyCheck(pre_ready_call)
        assert len(components) > 0

        # pre-add check
        for component in components:
            assert isinstance(component, Component)
            assert component._parent is None
            # assert component.get_seat() is None or component.get_seat() in self._seats

        # do add
        for component in components:
            self._components.append(component)
            component._parent = self
            component._callEvaluate()
            for d in component._getDevices():
                d._callEvaluate()

        # post-add check
        for component in components:
            assert component.is_dumb() or not component.is_online()                         # components that are not dumb nor offline should be auto detected, not added
        assert not MachineUtil.hasDuplicateIds(self)
        assert not MachineUtil.hasDuplicateNames(self)

        # write config file
        if not pre_ready_call:
            ComponentsFile.write(self._components, self._devices)






class MatchDeviceInComponent(Match):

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
    




    def set_manufacture_info(self, vendor, model, block, via_config_file=True, pre_ready_call=False):
        assert self.__readyCheck(pre_ready_call)
        if not via_config_file:
            assert pre_ready_call

        # pre-set check
        assert vendor is not None and model is not None
        if self._usingModifiedManufacureInfo:               # we only support self._usingModifiedManufacureInfo False -> True
            assert via_config_file

        # do set
        if not via_config_file:
            if vendor == self._vendor and model == self._model and block == self._block:
                return
        self._vendor = vendor
        self._model = model
        self._block = block
        self._usingModifiedManufacureInfo = via_config_file

        # post-set check
        if self._vendor is not None:
            assert self._vendor in Handy.getVendorNames()
            assert self._model is not None
        else:
            assert self._model is None
            assert self._block is None

        # write config file
        if via_config_file and not pre_ready_call:
            MachineInfo.saveToMachineInfo({
                "HARDWARE_VENDOR": self._vendor,
                "HARDWARE_MODEL": self._model,
            })

    def set_machine_type(self, machine_type, via_config_file=True, pre_ready_call=False):
        assert self.__readyCheck(pre_ready_call)
        if not via_config_file:
            assert pre_ready_call

        # pre-set check
        assert isinstance(machine_type, MachineType)
        if self._usingModifiedMachineType:                  # we only support self._usingModifiedManufacureInfo False -> True
            assert via_config_file

        # do set
        if not via_config_file:
            if machine_type == self._machineType:
                return
        self._machineType = machine_type

        # write config file
        if via_config_file and not pre_ready_call:
            MachineInfo.saveChassisTypeToConfig(machine_type)

    # FIXME: we can't change it at any moment for machine
    def set_devices_and_connectors(self, devices, connectors, pre_ready_call=False):
        assert self.__readyCheck(pre_ready_call)

        # do set
        assert devices is not None and connectors is not None
        self._devices = devices
        self._connectors = connectors

        # FIXME: write config file
        if not pre_ready_call:
            pass
