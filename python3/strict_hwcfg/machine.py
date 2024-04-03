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
import abc
import pathlib
from .util import Util, MachineIdFile
from .types import MachineType, ComponentType, DeviceType, PersistWhenOffline, OfflineReason
from .handy import Handy, MachineInfoFile, SeatUdevRule, ComponentDeviceConnectorPropertiesFile


class Machine(abc.ABC):

    def __init__(self, vendorPlugin, model, block, serial, machineType):
        # ready state
        self._ready = False

        # read:  self.get_vendor(), self.get_model(), self.get_block()
        # write: No way to change "manufacture of this machine"
        self._vendorPlugin = vendorPlugin
        self._model = model
        self._block = block
        self._serial = serial
        if self._vendorPlugin.get_id() != "unknown":
            assert self._model is not None
        else:
            assert self._model is None
            assert self._block is None
            assert self._serial is None

        # read:  self.get_type()
        # write: No way to change machine type
        self._machineType = machineType
        if self._machineType is not None:
            assert isinstance(self._machineType, MachineType)

        # read:  self.get_id()
        # write: No way to change machine id
        self._machineId = MachineIdFile.readMachineId()

        # read:      self.get_components(), self.get_devices(), self.get_connectors()
        # write:     No way to change "components, devices and connectors of this machine"
        # pre-ready: self._addComponents(), self._addDevices(), self._addConnectors()
        self._components = []
        self._devices = []
        self._connectors = []

        # read:      self.get_seats()
        # write:     self.add_seat(), self.remove_seat()
        # pre-ready: self._addSeat()
        self._seats = []

        # read:      self.get_name()
        # write:     self.set_name()
        # pre-ready: self._setName()
        self._name = None

    def get_vendor(self):
        return self._vendorPlugin.get_id()

    def get_model(self):
        return self._model

    def get_block(self):
        # block are sub-model that are not known to ordinal customers, it's optional
        return self._block

    def get_serial(self):
        return self._serial

    def get_type(self):
        return self._machineType

    def get_id(self):
        return self._machineId

    def get_components(self):
        return self._components

    def get_devices(self):
        return self._devices

    def get_connectors(self):
        return self._connectors

    def get_name(self):
        return self._name

    def set_ready(self):
        assert not self._ready

        # pre check
        pass

        # make ready
        if True:
            for d in self._devices:
                ComponentDeviceConnectorPropertiesFile.modify_device(d)
                d._callEvaluate(self)

            for x in self._connectors:
                ComponentDeviceConnectorPropertiesFile.modify_connector(x)
                x._callEvaluate(self)

            # calculate connectors
            pass

            # set flag
            self._ready = True

        # post check
        pass

    def set_name(self, name):
        assert self._ready

        # pre-set check
        if name is not None:
            assert MachineInfoFile.checkMachineName(name)

        # do set
        if name == self._name:
            return
        self._name = name

        # post-set check
        assert not Handy.machineHasDuplicateNames(self)

        # write config file
        MachineInfoFile.saveMachineName(name)

    def check(self, auto_fix=False, error_callback=None):
        assert self._ready

        errCb = error_callback if error_callback is not None else Util.doNothing

        if self._id is None:
            if auto_fix:
                self.generate_id()
            else:
                errCb("No machine id configured.")

        if self._name is None:
            errCb("No machine name configured.")

        machineInfoDict = MachineInfoFile.getMachineInfo()
        if "HARDWARE_VENDOR" in machineInfoDict:
            if self._vendorPlugin is None or self._vendorPlugin.get_id() != machineInfoDict["HARDWARE_VENDOR"]:
                errCb("invalid HARDWARE_VENDOR property in /etc/machine-info.")
        if "HARDWARE_MODEL" in machineInfoDict:
            if self._model != machineInfoDict["HARDWARE_MODEL"]:
                errCb("invalid HARDWARE_MODEL property in /etc/machine-info.")

        if self._machineType is None:
            errCb("No CHASSIS_TYPE property configured in /etc/machine-info.")

        # FIXME
        # fpemud-os: kill CONFIG_VT, use seat-main instead of seat0
        # should be removed after logind can use seat0
        if True:
            fullfn, buf = SeatUdevRule.generate()
            if not os.path.exists(fullfn) or pathlib.Path(fullfn).read_text() != buf:
                if auto_fix:
                    with open(fullfn, "w") as f:
                        f.write(buf)
                else:
                    errCb("Invalid content for %s." % (fullfn))

    def _addComponents(self, components):
        assert not self.__ready

        # pre-add check
        for component in components:
            assert isinstance(component, Component)
            assert component._parent is None
            # assert component.get_seat() is None or component.get_seat() in self._seats

        # do add
        for component in components:
            self._components.append(component)
            component._callEvaluate(self._sysSnapshot, self)

        # post-add check
        assert not Handy.machineHasDuplicateIds(self)
        assert not Handy.machineHasDuplicateNames(self)

    def _addDevices(self, devices):
        assert all([isinstance(x, Device) and x._parent is None for x in devices])

        self._devices += devices

    def _addConnectors(self, connectors):
        assert all([isinstance(x, Connector) and x._parent is None for x in connectors])

        self._connectors += connectors

    @abc.abstractmethod
    def _readMachineType(self):
        pass

    @abc.abstractmethod
    def _readSerial(self):
        pass


class Component(abc.ABC):

    def __init__(self, vendorPluginObj, model, block, componentType, deivices, connectors):
        # parent machine
        self._parent = None

        # read:  self.get_vendor(), self.get_model(), self.get_block()
        # write: No way to change "manufacture of this component"
        self._vendorObj = vendorPluginObj
        self._model = model
        self._block = block
        if self._vendorObj is not None:
            assert self._model is not None
        else:
            assert self._model is None
            assert self._block is None

        # read:  self.get_type()
        # write: No way to change "type of this component"
        self._componentType = componentType
        assert isinstance(self._componentType, ComponentType)

        # read:  self.get_devices(), self.get_connectors()
        # write: No way to change "devices and connectors of this component"
        self._devices = deivices
        self._connectors = connectors
        assert all([isinstance(x, Device) and x._parent is None for x in self._devices])
        assert all([isinstance(x, Connector) and x._parent is None for x in self._connectors])

        # read:  self.get_hint()
        # write: self.set_hint()
        #        Can do the above operation only when this component is NOT attached to machine
        #        User hints: location:str
        #                    need_offline_state:bool
        #                    is_online:bool
        #                    offline_reason:enum
        #        Inner hints:
        self._hint = dict()

        # read:  self.get_seat()
        # write: self.set_seat()
        self._seat = None

        # read:  self.get_serial()
        # write: self.set_serial()
        self._serial = None

        # read:  self.get_name()
        # write: self.set_name()
        self._name = None

        # read:  self.get_id(), self.get_location(), self.need_offline_state(), self.is_online(), self.is_disabled(), self.is_removed(), self.get_offline_reason()
        #        Can do the above operation only when this component is attached to machine
        # write: self._real* are set by self._evaluate() when attached to machine
        self._realId = None
        self._realLocation = None
        self._realPersistent = None
        self._realOfflineReason = None

    @property
    def parent(self):
        assert self._parent is not None
        return self._parent

    def get_vendor(self):
        return self._vendorObj.get_id()

    def get_model(self):
        return self._model

    def get_block(self):
        # block are sub-model that are not known to ordinal customers, it's optional
        return self._block

    def get_type(self):
        return self._componentType

    def get_devices(self):
        return self._devices

    def get_connectors(self):
        return self._connectors

    def get_hint(self, key):
        return self._hint[key]

    def get_serial(self):
        return self._serial

    def get_name(self):
        return self._name

    def get_id(self):
        assert self._parent is not None

        return self._realId

    def get_location(self):
        assert self._parent is not None

        return self._realLocation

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

    def set_hint(self, key, value):
        assert self._parent is None

        assert value is not None
        self._hint[key] = value

    def set_serial(self, serial, pre_ready_call=False):
        assert self._readyCheck(pre_ready_call)
        assert self._vendorObj is not None

        # do set
        if serial == self._serial:
            return
        self._serial = serial

        # save to config file
        if not pre_ready_call:
            # FIXME: record to file
            pass

    def set_name(self, name, pre_ready_call=False):
        assert self._readyCheck(pre_ready_call)

        # do set
        if name == self._name:
            return
        self._name = name

        # post-set check
        assert not Handy.machineHasDuplicateNames(self)

        # save to config file
        if not pre_ready_call:
            # FIXME: record to file
            pass

    @abc.abstractmethod
    def _evaluate(self, sys_snapshot, hint):
        pass

    def _after_devices_connectors_evaluated(self, sys_snapshot):
        pass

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

    def _getMachine(self):
        if self._parent is None:
            return None
        elif isinstance(self._parent, Machine):
            return self._parent
        else:
            assert False

    def _readyCheck(self, pre_ready_call):
        m = self._getMachine()
        return bool(pre_ready_call) == (m is not None and m._ready)


class Device(abc.ABC):

    def __init__(self, vendorPluginObj, model, block, deviceType):
        # parent machine or parent component
        self._parent = None

        # read:  self.get_vendor(), self.get_model(), self.get_block()
        # write: No way to change "manufacture of this device"
        self._vendorObj = vendorPluginObj
        self._model = model
        self._block = block
        if self._vendorObj is not None:
            assert self._model is not None
        else:
            assert self._model is None
            assert self._block is None

        # read:  self.get_type()
        # write: No way to change "type of this device"
        self._deviceType = deviceType
        assert isinstance(self._deviceType, DeviceType)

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

        # read:  self.get_name()
        # write: self.set_name()
        self._name = None

        # read:  self.get_id(), self.get_location(), self.is_online(), self.is_disabled(), self.get_offline_reason()
        #        Can do the above operation only when this device is attached to machine
        # write: self._real* are set by self._evaluate() when attached to machine
        self._realId = None
        self._realLocation = None
        self._realOfflineReason = None

    @property
    def parent(self):
        assert self._parent is not None
        return self._parent

    def get_vendor(self):
        return self._vendorObj.get_id()

    def get_model(self):
        return self._model

    def get_block(self):
        # block are sub-model that are not known to ordinal customers, it's optional
        return self._block

    def get_type(self):
        return self._deviceType

    def get_hint(self, key):
        return self._hint[key]

    def get_name(self):
        return self._name

    def get_id(self):
        assert self._parent is not None

        return self._realId

    def get_location(self):
        assert self._parent is not None

        return self._realLocation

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

    def set_name(self, name, pre_ready_call=False):
        assert self._readyCheck(pre_ready_call)

        # do set
        if name == self._name:
            return
        self._name = name

        # post set check
        assert not Handy.machineHasDuplicateNames(self)

        if not pre_ready_call:
            # FIXME: record to file
            pass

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

    def _getMachine(self):
        if self._parent is None:
            return None
        if isinstance(self._parent, Machine):
            return self._parent
        elif isinstance(self._parent, Component):
            if self._parent._parent is None:
                return None
            else:
                return self._parent._parent
        else:
            assert False

    def _readyCheck(self, pre_ready_call):
        m = self._getMachine()
        return bool(pre_ready_call) == (m is not None and m._ready)


class Connector:

    def __init__(self, connectorType):
        # parent machine or parent component
        self._parent = None

        # read:  self.get_type(), self.is_male_connector(), self.is_female_connector()
        # write: No way to change "type of this connector"
        self._connectorType = connectorType
        assert self._connectorType is not None

        # read:  self.get_hint()
        # write: self.set_hint()
        #        Can do the above operation only when this component is NOT attached to machine
        #        User hints: id:str
        #                    location:str
        #                    peer_connector_matchor:expr
        #                    is_online:bool
        #                    offline_reason:enum
        #        Inner hints: parent_is_on_line:bool
        #                     parent_offline_reason:enum
        self._hint = dict()

        # read:  self.get_name()
        # write: self.set_name()
        self._name = None

        # read:  self.get_id(), self.get_location(), self.get_peer_connector_matcher(), self.is_online(), self.is_disabled(), self.get_offline_reason(), self.get_peer_connector()
        #        Can do the above operation only when this connector is attached to machine
        # write: self._real* are set by self._evaluate() when attached to machine
        self._realId = None
        self._realLocation = None
        self._realPeerConnectorMatcher = None
        self._realOfflineReason = None

        # read:  self.get_peer_connector()
        #        Can do the above operation only when machine is ready
        # write: calculated when machine goes ready
        pass

    @property
    def parent(self):
        assert self._parent is not None
        return self._parent

    def get_type(self):
        return self._connectorType

    def is_male_connector(self):
        return self._connectorType.is_male_connector()

    def is_female_connector(self):
        return self._connectorType.is_female_connector()

    def get_hint(self, key):
        return self._hint[key]

    def get_name(self):
        return self._name

    def get_id(self):
        assert self._parent is not None

        return self._realId

    def get_location(self):
        assert self._parent is not None

        return self._realLocation

    def get_peer_connector_matcher(self):
        assert self._parent is not None

        return self._realPeerConnectorMatcher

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

    def get_peer_connector(self):
        assert self._readyCheck(False)

        # FIXME
        assert False

    def set_hint(self, key, value):
        assert self._parent is None

        assert value is not None
        self._hint[key] = value

    def set_location(self, location, pre_ready_call=False):
        assert pre_ready_call
        assert self._getMachine() is None

        # do set
        assert self._location is None
        self._location = location

    def set_peer_connector_matcher(self, peer_connector_matcher, pre_ready_call=False):
        assert pre_ready_call
        assert self._getMachine() is None

        # do set
        if peer_connector_matcher == self._peerConnectorMatcher:
            return
        self._peerConnectorMatcher = peer_connector_matcher

    def set_name(self, name, pre_ready_call=False):
        assert self._readyCheck(pre_ready_call)

        # do set
        if name == self._name:
            return
        self._name = name

        # post set check
        assert not Handy.machineHasDuplicateNames(self)

        if not pre_ready_call:
            # FIXME: record to file
            pass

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

    def _getMachine(self):
        if self._parent is None:
            return None
        if isinstance(self._parent, Machine):
            return self._parent
        elif isinstance(self._parent, Component):
            if self._parent._parent is None:
                return None
            else:
                return self._parent._parent
        else:
            assert False

    def _readyCheck(self, pre_ready_call):
        m = self._getMachine()
        return bool(pre_ready_call) == (m is not None and m._ready)


class DumbComponent(Component):

    def _evaluate(self, hint):
        return (
            hint.get("id", None),             # realId
            hint.get("location", None),       # realLocation
            None                              # realOfflineReason
        )


class DumbDevice(Device):

    def __init__(self, *kargs, real_id=None, real_location=None):
        super().__init__(*kargs)
        self.__realId = real_id
        self.__realLocation = real_location

    def _evaluate(self, hint):
        device_id = hint.get("id", self.__realId)
        location = hint.get("location", self.__realLocation)
        return (
            device_id,   # realId
            location,    # realLocation
            None         # realOfflineReason
        )


class DumbConnector(Connector):

    def __init__(self, *kargs, real_id=None, real_location=None):
        super().__init__(*kargs)
        self.__realId = real_id
        self.__realLocation = real_location

    def _evaluate(self, hint):
        connector_id = hint.get("id", self.__realId)
        location = hint.get("location", self.__realLocation)
        return (
            connector_id,   # realId
            location,       # realLocation
            None,           # peerConnectorMatcher
            None            # realOfflineReason
        )
