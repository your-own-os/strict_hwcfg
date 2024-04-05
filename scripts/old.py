
    def is_online(self):
        assert self._parent is not None

        return (self._realOfflineReason is None)

    def is_disabled(self):
        assert self._parent is not None

        if self._realOfflineReason is None:
            return False
        else:
            return self._realOfflineReason in [
                OfflineReason.DISABLED_BY_HARDWARE,
                OfflineReason.DISABLED_BY_BIOS,
                OfflineReason.DISABLED_BY_KERNEL_CONFIG,
                OfflineReason.DISABLED_BY_KERNEL_CMDLINE_PARAMETER,
                OfflineReason.DISABLED_BY_USERSPACE_CONFIG
            ]

    def get_offline_reason(self):
        assert self._parent is not None

        if self._realOfflineReason is None:
            assert False
        else:
            return self._realOfflineReason

    @abc.abstractmethod
    def _evaluate(self, sys_snapshot, hint):
        pass

    def _callEvaluate(self, sys_snapshot, parent):
        assert self._parent is None

        hint = self._hint.copy()
        assert "parent_is_online" not in hint
        assert "parent_offline_reason" not in hint
        if isinstance(parent, Machine):
            self._hint["parent_is_online"] = True
        elif isinstance(parent, Component):
            self._hint["parent_is_online"] = self._parent.is_online()
            if self._parent.is_online():
                self._hint["parent_offline_reason"] = self._parent.get_offline_reason()
        else:
            assert False

        self._realId, self._realLocation, self._realPeerConnectorMatcher, self._realOfflineReason = self._evaluate(sys_snapshot, self._hint)
        self._parent = parent

        if "location" in self._hint:
            assert self._realLocation == self._hint["location"]

        if "peer_connector_matcher" in self._hint:
            assert self._realPeerConnectorMatcher == self._hint["peer_connector_matcher"]

        if "is_online" in self._hint:
            if self._hint["is_online"]:
                assert self._realOfflineReason is None
            else:
                assert isinstance(self._realOfflineReason, OfflineReason)
                assert self._realOfflineReason not in [OfflineReason.POWER_OFF, OfflineReason.REMOVED]


    def set_peer_connector_matcher(self, peer_connector_matcher, pre_ready_call=False):
        assert pre_ready_call
        assert self._getMachine() is None

        # do set
        if peer_connector_matcher == self._peerConnectorMatcher:
            return
        self._peerConnectorMatcher = peer_connector_matcher


    @abc.abstractmethod
    def _evaluate(self, sys_snapshot, hint):
        pass

    def _callEvaluate(self, sys_snapshot, parent):
        assert self._parent is None

        hint = self._hint.copy()
        assert "parent_id" not in hint
        assert "parent_is_online" not in hint
        assert "parent_offline_reason" not in hint
        if isinstance(parent, Machine):
            self._hint["parent_id"] = None
            self._hint["parent_is_online"] = True
        elif isinstance(parent, Component):
            self._hint["parent_id"] = parent.get_id()
            self._hint["parent_is_online"] = self._parent.is_online()
            if self._parent.is_online():
                self._hint["parent_offline_reason"] = self._parent.get_offline_reason()
        else:
            assert False

        self._realId, self._realLocation, self._realOfflineReason = self._evaluate(sys_snapshot, self._hint)
        self._parent = parent

        if "location" in self._hint:
            assert self._realLocation == self._hint["location"]

        if "is_online" in self._hint:
            if self._hint["is_online"]:
                assert self._realOfflineReason is None
            else:
                assert isinstance(self._realOfflineReason, OfflineReason)
                assert self._realOfflineReason not in [OfflineReason.POWER_OFF, OfflineReason.REMOVED]



    def is_online(self):
        assert self._parent is not None

        return (self._realOfflineReason is None)

    def is_disabled(self):
        assert self._parent is not None

        if self._realOfflineReason is None:
            return False
        else:
            return self._realOfflineReason in [
                OfflineReason.DISABLED_BY_HARDWARE,
                OfflineReason.DISABLED_BY_BIOS,
                OfflineReason.DISABLED_BY_KERNEL_CONFIG,
                OfflineReason.DISABLED_BY_KERNEL_CMDLINE_PARAMETER,
                OfflineReason.DISABLED_BY_USERSPACE_CONFIG
            ]

    def get_offline_reason(self):
        assert self._parent is not None

        if self._realOfflineReason is None:
            assert False
        else:
            return self._realOfflineReason

    def set_hint(self, key, value):
        assert self._parent is None

        assert value is not None
        self._hint[key] = value

        # read:  self.get_hint()
        # write: self.set_hint()
        #        Can do the above operation only when this component is NOT attached to machine
        #        User hints: location:str
        #                    need_offline_state:bool
        #                    is_online:bool
        #                    offline_reason:enum
        #        Inner hints:
        self._hint = dict()

        # read:  self.get_id(), self.get_location(), self.need_offline_state(), self.is_online(), self.is_disabled(), self.is_removed(), self.get_offline_reason()
        #        Can do the above operation only when this component is attached to machine
        # write: self._real* are set by self._evaluate() when attached to machine
        self._realId = None
        self._realLocation = None
        self._realPersistent = None
        self._realOfflineReason = None

        # read:  self.get_id(), self.get_location(), self.is_online(), self.is_disabled(), self.get_offline_reason()
        #        Can do the above operation only when this device is attached to machine
        # write: self._real* are set by self._evaluate() when attached to machine
        self._realId = None
        self._realLocation = None
        self._realOfflineReason = None




        # read:  self.get_hint()
        # write: self.set_hint()
        #        Can do the above operation only when this component is NOT attached to machine
        #        User hints: id:str
        #                    location:str
        #                    is_online:bool
        #                    offline_reason:enum
        #        Inner hints: parent_is_on_line:bool
        #                     parent_offline_reason:enum
        self._hint = dict()



    def need_offline_state(self):
        assert self._parent is not None

        return self._realPersistent

    def is_online(self):
        assert self._parent is not None

        return (self._realOfflineReason is None)

    def is_disabled(self):
        assert self._parent is not None

        if self._realOfflineReason is None:
            return False
        else:
            return self._realOfflineReason in [
                OfflineReason.DISABLED_BY_HARDWARE,
                OfflineReason.DISABLED_BY_BIOS,
                OfflineReason.DISABLED_BY_KERNEL_CONFIG,
                OfflineReason.DISABLED_BY_KERNEL_CMDLINE_PARAMETER,
                OfflineReason.DISABLED_BY_USERSPACE_CONFIG
            ]

    def is_removed(self):
        assert self._parent is not None

        if self._realOfflineReason is None:
            return False
        else:
            return self._realOfflineReason == OfflineReason.REMOVED

    def get_offline_reason(self):
        assert self._parent is not None

        if self._realOfflineReason is None:
            assert False
        else:
            return self._realOfflineReason

    def _callEvaluate(self, sys_snapshot, parent):
        assert self._parent is None

        self._realId, self._realLocation, self._realPersistent, self._realOfflineReason = self._evaluate(sys_snapshot, self._hint)
        self._parent = parent

        if "location" in self._hint:
            assert self._realLocation == self._hint["location"]

        if "need_offline_state" in self._hint:
            assert self._realPersistent == self._hint["need_offline_state"]

        if "is_online" in self._hint:
            if self._hint["is_online"]:
                assert self._realOfflineReason is None
            else:
                assert isinstance(self._realOfflineReason, OfflineReason)

        for d in self._devices:
            ComponentDeviceConnectorPropertiesFile.modify_device(d)
            d._callEvaluate(sys_snapshot, self)

        for x in self._connectors:
            ComponentDeviceConnectorPropertiesFile.modify_connector(x)
            x._callEvaluate(sys_snapshot, self)

        self._after_devices_connectors_evaluated(sys_snapshot)



assert all([isinstance(x, Device) and x._parent is None for x in self._devices])
assert all([isinstance(x, Connector) and x._parent is None for x in self._connectors])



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
                    c = VendorUtil.getVendorPlugin(item["vendor"]).get_component(item["model"], None)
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



    def supplement_components(self, machine):
        prober = SysSnapshotProber()
        for k, data in self._products["components"].items():
            if "prober" not in data:
                continue
            model, block = k
            print(k)
            prober.add_expression(data["prober"], lambda m=model, b=block: machine.add_component(ComponentDeviceConnectorPropertiesFile.modify_component(self.get_component(m, b)), pre_ready_call=True))
        prober.evaluate(machine._sysSnapshot)



    def _removeComponent(self, component):
        assert self.__readyCheck(True)

        # pre-remove check
        assert not component.is_online()               # only offline component can be removed

        # do remove
        component._parent = None
        self._components.remove(component)

        # write config file
        if not pre_ready_call:
            ComponentsFile.write(self)
        # FIXME: how to identify which file should be write
        if not pre_ready_call:
            ComponentsFile.write(self._components, self._devices)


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
                ret = Handy.getVendorPlugin(item["vendor"]).get_device(item["model"], None)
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
            item["device_type"] = c.get_type()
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
                    ret = Handy.getVendorPlugin(item["vendor"]).get_device(item["model"], None)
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
        assert not Handy.machineHasDuplicateIds(self)
        assert not Handy.machineHasDuplicateNames(self)

        # write config file
        if not pre_ready_call:
            ComponentsFile.write(self._components, self._devices)












    def is_category(self, category):
        assert False

class ConnectorCategory(enum.Enum):

    TRS = "trs"
    PCI = "pci"
    SATA = "sata"
    USB = "usb"
    HDMI = "hdmi"
    DP = "dp"
    BLUETOOTH = "bluetooth"
    WIFI = "wifi"
    ETHERNET = "ethernet"


class Machine(PluginComponent):

    def get_all_peripherals(self):
        assert self._ready

        ret = []
        for c in self._components:
            if not c.is_peripheral():
                continue
            ret.append(c)
        return ret

    def get_peripherals(self):
        return [x for x in self.get_all_peripherals() if not x.is_disabled() and not c.is_removed()]
