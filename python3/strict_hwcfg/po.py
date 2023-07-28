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



class Machine:

    def __init__(self, **kwargs):
        kwargs = kwargs.copy()

        self._machineId = kwargs.pop("machine_id", None)

        self._type = kwargs.pop("machine_type")
        assert isinstance(self._type, MachineType)

        self._vendor = kwargs.pop("vendor", None)
        self._model = kwargs.pop("model", None)
        self._block = kwargs.pop("block", None)
        self._serialNumber = kwargs.pop("serial", None)
        if self._vendor is None:
            assert self._model is None and self._block is None and self._serialNumber is None
        elif self._model is None:
            assert self._vendor in VendorUtil.getVendorNames()
            assert self._block is None and self._serialNumber is None

        self._name = kwargs.pop("name", None)


        self._vendorPluginObj = vendorPluginObj
        self._context = pyudev.Context()

        self._model = model               # can be None
        self._block = block               # can be None
        self._serialNumber = serial       # can be None

        self._type = MachineInfo.getChassisTypeFromMachineInfoDict(machineInfoDict)
        if self._type is None:
            if self._vendorPluginObj is not None:
                self._type = self._vendorPluginObj.machine_get_type(self._model, self._block)

        self._componentDict = self._readRuleFile()
        self._dumbComponentDict = DumbComponentInfo.read()

        self._blacklistDict = dict()

    @property
    def name(self):
        return self._name

    @property
    def machine_type(self):
        return self._type

    @property
    def vendor(self):
        if self._vendorPluginObj is not None:
            return self._vendorPluginObj.get_id()
        else:
            return None

    @property
    def model(self):
        return self._model

    @property
    def block(self):
        # block are sub-model that are not known to ordinal customers, it's optional
        return self._block

    @property
    def serial(self):
        return self._serialNumber

    def get_blacklisted_devices(self):
        assert False

    def get_components(self):
        return self._componentDict.values()

    def get_connectors(self):
        pass

    def get_monitor_layout(self):
        pass

    def get_loudspeaker_layout(self):
        pass

    def refresh(self):
        for v in self._componentDict.values():
            v.refresh()

    def set_machine_id(self, machine_id):
        assert MachineId.checkMachineId(machine_id)

        if machine_id == self._machineId:
            return

        self._machineId = machine_id
        MachineId.saveMachineId(machine_id)

    def set_machine_name(self, machine_name):
        assert MachineInfo.checkMachineName(machine_name)

        if machine_name == self._name:
            return

        self._name = machine_name
        MachineInfo.saveToMachineInfo("PRETTY_HOSTNAME", machine_name)

    def set_machine_type(self, machine_type):
        assert isinstance(machine_type, MachineType)

        if machine_type == self._type:
            return

        self._type = machine_type
        MachineInfo.saveChassisTypeToConfig(machine_type)

    def add_component(self, name, vendor=None, model=None, block=None, serial=None, is_peripheral=False, is_removable=False, udev_match=None):
        assert all([name != v.name for v in self._componentDict.values()])
        assert all([name != k for k in self._dumbComponentDict.keys()])

        if vendor is None:
            assert model is None and block is None and serial is None
        elif model is None:
            assert block is None and serial is None

        if udev_match is None:
            self._componentDict[name] = Component(name, vendor, model, block, serial, is_peripheral, is_removable, udev_match)
            self._writeRuleFile()
        else:
            assert udev_match is None
            self._dumbComponentDict[name] = Component(name, vendor, model, block, serial, is_peripheral, is_removable, udev_match)
            DumbComponentInfo.write(self._dumbComponentDict)

    def add_component_by_udev_device(self, name, device, is_peripheral=False, is_removable=False):
        assert all([name != v.name for v in self._componentDict.values()])
        assert all([name != k for k in self._dumbComponentDict.keys()])
        assert isinstance(device, pyudev.Device)

        # FIXME: should auto detect or calculate vendor, model, block, serial, match_pattern
        assert False

    def remove_component(self, name):
        for m, obj in self._componentDict.items():
            if obj.name == name:
                assert obj.is_peripheral()
                del self._componentDict[m]
                self._writeRuleFile()
                return

        for k in self._dumbComponentDict.keys():
            if k == name:
                del self._dumbComponentDict[k]
                DumbComponentInfo.write(self._dumbComponentDict)
                return

        assert False

    def check(self, auto_fix=False, error_callback=None):
        errCb = error_callback if error_callback is not None else MyUtil.doNothing
        machineInfoDict = MachineInfo.readFromMachineInfo()

        if self._machineId is None:
            if auto_fix:
                self.set_machine_id(MachineId.generateMachineId())
            else:
                errCb("No machine id configured.")

        if self._name is None:
            errCb("No machine name configured.")

        if "HARDWARE_VENDOR" in machineInfoDict and (self._vendorPluginObj is None or self._vendorPluginObj.get_id() != machineInfoDict["HARDWARE_VENDOR"]):
            errCb("invalid HARDWARE_VENDOR property in /etc/machine-info.")

        if "HARDWARE_MODEL" in machineInfoDict and self._model != machineInfoDict["HARDWARE_MODEL"]:
            errCb("invalid HARDWARE_MODEL property in /etc/machine-info.")

        if self._type is None:
            errCb("No chassis type configured.")

        # FIXME
        # fpemud-os: kill CONFIG_VT, use seat-main instead of seat0
        # should be removed after logind can use seat0
        if True:
            fullfn, buf = self._generateRuleFile()
            if not os.path.exists(fullfn) or pathlib.Path(fullfn).read_text() != buf:
                if auto_fix:
                    with open(fullfn, "w") as f:
                        f.write(buf)
                else:
                    errCb("Invalid content for %s." % (fullfn))

    def _matchBlackListComponentOrDevice(self, udevMatch):
        if udevMatch is None:
            # there's no need nor no way to blacklist dumb component or device
            return False
        else:
            return udevMatch in self._blacklistDict.values()

    def _readRuleFile(self):
        fullfn = "/etc/udev/rules.d/72-seat-main.rules"

        retPeripheralDict = dict()

        section = None
        preEnd = False
        for line in pathlib.Path(fullfn).read_text().split("\n"):
            if section is None:
                if line == "# seat":
                    section = "seat"                  # seat section
                elif line == "# component":
                    section = "component"             # component section
                elif line == "# peripheral":
                    section = "peripheral"            # peripheral section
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
                # FIXME
                continue

            if section == "peripheral":
                m = re.search(r'(.*), ENV\{ID_COMPONENT_NAME\}="(.*?)"', line)
                if m is None:
                    continue
                pMatch = m.group(1)
                pName = m.group(2)

                m = re.search(r'ENV\{ID_COMPONENT_VENDOR\}="(.*?)"', line)
                if m is None:
                    pVendor = None
                else:
                    pVendor = m.group(1)

                m = re.search(r'ENV\{ID_COMPONENT_MODEL\}="(.*?)"', line)
                if m is None:
                    pModel = None
                else:
                    pModel = m.group(1)

                m = re.search(r'TAG+="peripheral"', line)
                if m is not None:
                    pRemovable = False
                else:
                    m = re.search(r'TAG+="removable-peripheral"', line)
                    if m is not None:
                        pRemovable = True
                    else:
                        raise ConfigError("invalid content in %s" % (fullfn))

                retPeripheralDict[pMatch] = Component(self, pName, pVendor, pModel, None, None, pRemovable)
                continue

            # ignore other section type
            pass

        return retPeripheralDict

    def _generateRuleFile(self):
        fullfn = "/etc/udev/rules.d/72-seat-main.rules"

        buf = ""
        if True:
            buf += "# seat\n"
            buf += 'TAG=="seat", ENV{ID_SEAT}="seat-main"\n'
            buf += "\n"
            buf += "\n"
        if True:
            buf += "# component\n"
            for m, obj in self._componentDict.items():
                buf += '%s, ENV{ID_COMPONENT_NAME}="%s"' % (m, obj.name)
                if obj.vendor is not None:
                    buf += ', ENV{ID_COMPONENT_VENDOR}="%s"' % (obj.vendor)
                if obj.model is not None:
                    buf += ', ENV{ID_COMPONENT_MODEL}="%s"' % (obj.model)
            buf += "\n"
            buf += "\n"
        if True:
            buf += "# peripheral\n"
            for m, obj in self._componentDict.items():
                if not obj.is_removable():
                    buf += '%s, TAG+="peripheral"\n' % (m)
                else:
                    buf += '%s, TAG+="removable-peripheral"\n' % (m)
            buf += "\n"
            buf += "\n"

        return (fullfn, buf)

    def _writeRuleFile(self):
        fullfn, buf = self._generateRuleFile()
        with open(fullfn, "w") as f:
            f.write(buf)


class Component:

    def __init__(self, parent, **kwargs):
        kwargs = kwargs.copy()

        self._parent = parent
        assert isinstance(self._parent, Machine)

        self._type = kwargs.pop("component_type")
        assert isinstance(self._type, ComponentType)

        self._vendor = kwargs.pop("vendor", None)
        self._model = kwargs.pop("model", None)
        self._block = kwargs.pop("block", None)
        self._serialNumber = kwargs.pop("serial", None)
        if self._vendor is None:
            assert self._model is None and self._block is None and self._serialNumber is None
        elif self._model is None:
            assert self._block is None and self._serialNumber is None

        self._name = kwargs.pop("name", None)

        self._udevMatch = kwargs.pop("udev_match", None)

        self._bPeripheral = kwargs.pop("is_peripheral", False)
        if self._bPeripheral:
            self._bRemovable = kwargs.pop("is_removable", False)
            self._connectedOn = kwargs.pop("connected_on", None)
        else:
            assert "is_removable" not in kwargs
            assert "connected_on" not in kwargs

        assert self._name is not None or self._udevMatch is not None or self._connectedOn is not None       # there must be some information to identify a component

        self._bDisabled = self._parent._matchBlackListComponentOrDevice(self._udevMatch)

        if self._udevMatch is not None and not self._bDisabled:
            # dumb component or blacklisted component should have no devices
            self._devices = kwargs.pop("devices", [])
            # FIXME: don't allow multiple no-name-same-type devices

        assert len(kwargs) == 0

    @property
    def component_type(self):
        return self._type

    @property
    def name(self):
        return self._name

    @property
    def vendor(self):
        return self._vendor

    @property
    def model(self):
        return self._model

    @property
    def block(self):
        # block are sub-model that are not known to ordinal customers, it's optional
        return self._block

    @property
    def serial(self):
        return self._serialNumber

    def is_peripheral(self):
        return self._bPeripheral

    def is_dumb(self):
        return self._udevMatch is None

    def is_removable(self):
        assert self._bPeripheral
        return self._bRemovable

    def is_disabled(self):
        return self._bDisabled

    def get_udev_match(self):
        assert self._udevMatch is not None
        return self._udevMatch

    def get_udev_rule(self):
        assert self._udevMatch is not None
        buf += '%s, ENV{ID_COMPONENT_NAME}="%s"' % (self._udevMatch, self._name)
        if self._vendor is not None:
            buf += ', ENV{ID_COMPONENT_VENDOR}="%s"' % (self._vendor)
        if self._model is not None:
            buf += ', ENV{ID_COMPONENT_MODEL}="%s"' % (self._model)
        if self._bPeripheral:
            if not self._bRemovable:
                buf += ', TAG+="peripheral"'
            else:
                buf += ', TAG+="removable-peripheral"'
        return buf

    def get_kernel_config(self, operation):
        if operation == KernelConfigType.DISABLE:
            return None

    def get_kernel_cmdline_paramter(self, operation):
        assert self._udevMatch is not None
        if operation == KernelCmdlineParameterType.DISABLE:
            return None
        else:
            assert False

    def get_devices(self):
        assert self._udevMatch is not None      # dumb component has no devices
        assert not self._bDisabled           # blacklisted component has no devices
        return self._devices


class Device:

    def __init__(self, parent, device_type, **kwargs):
        assert isinstance(parent, Component)
        assert isinstance(device_type, DeviceType)

        self._parent = parent
        self._type = device_type

        kwargs = kwargs.copy()

        self._vendor = kwargs.pop("vendor", None)
        self._model = kwargs.pop("model", None)
        self._block = kwargs.pop("block", None)
        if self._vendor is None:
            assert self._model is None and self._block is None
        elif self._model is None:
            assert self._block is None

        self._name = kwargs.pop("name", None)

        self._udevMatch = kwargs.pop("udev_match", None)

        self._bDisabled = self._parent._parent._matchBlackListComponentOrDevice(self._udevMatch)

        assert len(kwargs) == 0

    @property
    def device_type(self):
        return self._type

    @property
    def name(self):
        return self._name

    @property
    def vendor(self):
        return self._vendor

    @property
    def model(self):
        return self._model

    @property
    def block(self):
        # block are sub-model that are not known to ordinal customers, it's optional
        return self._block

    def is_disabled(self):
        return self._bDisabled

    def get_udev_match(self):
        return self._udevMatch

    def get_kernel_cmdline_paramter(self, operation):
        if operation == KernelCmdlineParameterType.BLACKLIST:
            return None
        else:
            assert False
