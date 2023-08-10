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


class SeatHandy:

    MONITOR_LAYOUT_TYPE_HEADLESS = "headless"
    MONITOR_LAYOUT_TYPE_SINGLE_MONITOR = "single-monitor"

    @classmethod
    def readSeatCfg(cls):
        cfgFile = "/etc/seat.cfg"

        cfgDict = dict()
        if not os.path.exists(cfgFile):
            cfgDict["seat-main"] = {
                "monitor-layout": {
                    "type": cls.MONITOR_LAYOUT_TYPE_SINGLE_MONITOR,
                },
                "peripheral-interface-wildcards": [
                    "*",
                ],
                "peripheral-device-wildcards": [
                    "*",
                ],
            }
        else:
            with open(cfgFile) as f:
                cfgDict = json.load(f)

        # FIXME: should check and raise ConfigError
        pass

        return cfgDict







    # change prefix
    def get_udev_rule(self):
        assert self.__ready()
        assert self._udevMatch is not None

        buf += '%s' % (self._udevMatch)

        if self._vendor is not None:
            assert self._model is not None
            buf += ', ENV{ID_COMPONENT_VENDOR}="%s", ENV{ID_COMPONENT_MODEL}="%s"' % (self._vendor, self._model)
        else:
            buf += ', ENV{ID_COMPONENT_TYPE}="%s"' % (self._type.value)

        if self._name is not None:
            buf += ', ENV{ID_COMPONENT_NAME}="%s"' % (self._name)

        # FIXME: should consider override
        if self._bDisableable:
            buf += ', ENV{ID_COMPONENT_DISABLEABLE}=1'

        # FIXME: should consider override
        if self._bRemovable:
            buf += ', ENV{ID_COMPONENT_REMOVABLE}=1'

        # FIXME: should consider override
        if self._bPeripheral:
            buf += ', ENV{ID_COMPONENT_PERIPHERAL}=1'

        return buf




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
                        obj = VendorUtil.getVendorModule(componentVendor).component_get(componentModel, None)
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

