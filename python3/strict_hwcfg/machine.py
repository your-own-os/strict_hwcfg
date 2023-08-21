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
from .util import Util, MachineId
from .types import MachineType, ComponentType, DeviceType, PersistWhenOffline, OfflineReason
from .handy import MachineInfo, SeatUdevRule, ComponentsFile, ComponentDeviceConnectorPropertiesFile
from .snapshot import SysSnapshot


class Machine:

    def __init__(self, sysSnapshot, vendorPluginObj, model, block, machineType, deivices, connectors):
        # hardware snapshot
        self._sysSnapshot = sysSnapshot
        assert isinstance(self._sysSnapshot, SysSnapshot)

        # ready state
        self._ready = False

        # read:  self.get_vendor(), self.get_model(), self.get_block()
        # write: No way to change "manufacture of this machine"
        self._vendorObj = vendorPluginObj
        self._model = model
        self._block = block
        if self._vendorObj is not None:
            assert self._model is not None
        else:
            assert self._model is None
            assert self._block is None

        # read:  self.get_type()
        # write: No way to change "type of this machine"
        self._machineType = machineType
        if self._machineType is not None:
            assert isinstance(self._machineType, MachineType)

        # read:  self.get_devices(), self.get_connectors()
        # write: No way to change "devices and connectors of this machine"
        self._devices = deivices
        self._connectors = connectors
        assert all([isinstance(x, Device) and x._parent is None for x in self._devices])
        assert all([isinstance(x, Connector) and x._parent is None for x in self._connectors])

        # read:  self.get_id()
        # write: self.set_id(), self.generate_id()
        #        Can do the above operation only when this machine is NOT ready
        self._id = None

        # read:  self.get_location()
        # write: self.set_location()
        #        Can do the above operation only when this machine is NOT ready
        self._location = None

        # read:  self.get_seats()
        # write: self.add_seat(), self.remove_seat()
        self._seats = []

        # read:  self.get_components()
        # write: self.add_component(), self.remove_component()
        self._components = []

        # read:  self.get_serial()
        # write: self.set_serial()
        self._serial = None

        # read:  self.get_name()
        # write: self.set_name()
        self._name = None

    def get_vendor(self):
        return self._vendorObj.get_id()

    def get_model(self):
        return self._model

    def get_block(self):
        # block are sub-model that are not known to ordinal customers, it's optional
        return self._block

    def get_type(self):
        return self._machineType

    def get_id(self):
        return self._id

    def get_location(self):
        return self._location

    def get_devices(self):
        return self._devices

    def get_connectors(self):
        return self._connectors

    def get_components(self):
        return self._components

    def get_serial(self):
        return self._serial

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

        # save to file
        if True:
            MachineId.saveMachineId(self._id)

            if self._name is not None:
                MachineInfo.saveToMachineInfo({
                    "PRETTY_HOSTNAME", self._name
                })

    def set_id(self, machine_id, pre_ready_call=False):
        assert pre_ready_call
        assert not self._ready

        # pre-set check
        if machine_id is not None:
            assert MachineId.checkMachineId(machine_id)

        # do set
        if machine_id == self._id:
            return
        self._id = machine_id

        # write config file
        if not pre_ready_call:
            MachineId.saveMachineId(self._id)

    def generate_id(self, pre_ready_call=False):
        assert pre_ready_call
        assert not self._ready

        # do set
        for i in range(0, 3):
            machine_id = MachineId.generateMachineId()
            if machine_id != self._id:
                break
        assert machine_id != self._id
        self._id = machine_id

        # write config file
        if not pre_ready_call:
            MachineId.saveMachineId(self._id)

    def set_location(self, location, pre_ready_call=False):
        assert pre_ready_call
        assert not self._ready

        # do set
        if location == self._location:
            return
        self._location = location

        if not pre_ready_call:
            # FIXME: record to file
            pass

    def add_component(self, component, pre_ready_call=False):
        assert self.__readyCheck(pre_ready_call)

        # pre-add check
        assert isinstance(component, Component)
        assert component._parent is None
        # assert component.get_seat() is None or component.get_seat() in self._seats

        # do add
        self._components.append(component)
        component._callEvaluate(self)

        # post-add check
        assert not MachineUtil.hasDuplicateIds(self)
        assert not MachineUtil.hasDuplicateNames(self)

        # write config file
        if not pre_ready_call:
            ComponentsFile.write(self)

    def remove_component(self, component, pre_ready_call=False):
        assert self.__readyCheck(pre_ready_call)

        # pre-remove check
        assert component.is_dumb() or not component.is_online()               # only dumb or offline component can be removed

        # do remove
        component._parent = None
        self._components.remove(component)

        # FIXME: how to identify which file should be write
        if not pre_ready_call:
            ComponentsFile.write(self._components, self._devices)

    def set_serial(self, serial, pre_ready_call=False):
        assert self.__readyCheck(pre_ready_call)

        # do set
        if serial == self._serial:
            return
        self._serial = serial

        if not pre_ready_call:
            # FIXME: record to file
            pass

    def set_name(self, name, pre_ready_call=False):
        assert self.__readyCheck(pre_ready_call)

        # pre-set check
        if name is not None:
            assert MachineInfo.checkMachineName(name)

        # do set
        if name == self._name:
            return
        self._name = name

        # post-set check
        assert not MachineUtil.hasDuplicateNames(self)

        # write config file
        if not pre_ready_call:
            MachineInfo.saveToMachineInfo({
                "PRETTY_HOSTNAME", name
            })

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

        machineInfoDict = MachineInfo.readFromMachineInfo()
        if "HARDWARE_VENDOR" in machineInfoDict:
            if self._vendorObj is None or self._vendorObj.get_id() != machineInfoDict["HARDWARE_VENDOR"]:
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

    def __readyCheck(self, pre_ready_call):
        return (not pre_ready_call) == self._ready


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

        # read:  self.has_set_id(), self.has_set_dumb(), self.get_default_offline_reason()
        # write: self.set_id(), self.set_location(), self.set_dumb(), self.set_default_offline_reason()
        #        Can do the above operation only when this component is NOT attached to machine
        self._id = None
        self._location = None
        self._bDumb = False
        self._defaultOfflineReason = OfflineReason.REMOVED

        # read:  self.get_persist_when_offline()
        # write: self.set_persist_when_offline()
        self._persistWhenOffline = PersistWhenOffline.DISABLED

        # read:  self.get_seat()
        # write: self.set_seat()
        self._seat = None

        # read:  self.get_serial()
        # write: self.set_serial()
        self._serial = None

        # read:  self.get_name()
        # write: self.set_name()
        self._name = None

        # read:  self.get_id(), self.get_location(), self.is_dumb(), self.is_online(), self.is_disabled(), self.is_removed(), self.get_offline_reason()
        #        Can do the above operation only when this component is attached to machine
        # write: self._real* are set by self._evaluate() when attached to machine
        self._realId = None
        self._realLocation = None
        self._realDumb = None
        self._realOfflineReason = None

        # read:  self.get_peer_machine_connector()
        #        Can do the above operation only when machine is ready
        # write: calculated when machine goes ready
        pass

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

    def has_set_id(self):
        return self._id is not None

    def has_set_dumb(self):
        return self._bDumb

    def get_default_offline_reason(self):
        return self._defaultOfflineReason

    def get_persist_when_offline(self):
        return self._persistWhenOffline

    def get_serial(self):
        return self._serial

    def get_name(self):
        return self._name

    def get_id(self):
        assert self._getMachine() is not None

        return self._realId

    def get_location(self):
        assert self._getMachine() is not None

        return self._realLocation

    def is_dumb(self):
        assert self._getMachine() is not None

        return self._realDumb

    def is_online(self):
        assert self._getMachine() is not None

        if self._realDumb:
            return True
        else:
            return (self._realOfflineReason is None)

    def is_disabled(self):
        assert self._getMachine() is not None

        if self._realDumb:
            return False
        else:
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
        assert self._getMachine() is not None

        if self._realDumb:
            return False
        else:
            if self._realOfflineReason is None:
                return False
            else:
                return self._realOfflineReason == OfflineReason.REMOVED

    def get_offline_reason(self):
        assert self._getMachine() is not None

        if self._realDumb:
            assert False
        else:
            if self._realOfflineReason is None:
                assert False
            else:
                return self._realOfflineReason

    def get_peer_machine_connector(self):
        assert self._readyCheck(False)

        if self._realDumb:
            assert False
        else:
            if self._realOfflineReason is None:
                # FIXME
                return None
            else:
                assert False

    def set_id(self, component_id, pre_ready_call=False):
        assert pre_ready_call
        assert self._getMachine() is None

        # do set
        assert self._id is None
        self._id = component_id

    def set_location(self, location, pre_ready_call=False):
        assert pre_ready_call
        assert self._getMachine() is None

        # do set
        assert self._location is None
        self._location = location

    def set_dumb(self, value, pre_ready_call=False):
        assert pre_ready_call
        assert self._getMachine() is None

        # do set
        assert value
        assert not self._bDumb
        self._bDumb = value

    def set_default_offline_reason(self, offline_reason, pre_ready_call=False):
        assert pre_ready_call
        assert self._getMachine() is None

        # do set
        assert isinstance(offline_reason, OfflineReason)
        self._defaultOfflineReason = offline_reason

    def set_persist_when_offline(self, value, pre_ready_call=False):
        assert self._readyCheck(pre_ready_call)

        # do set
        assert isinstance(value, PersistWhenOffline)
        if value == self._persistWhenOffline:
            return
        self._persistWhenOffline = value

        # save to config file
        if not pre_ready_call:
            ComponentsFile.write(self._getMachine())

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
        assert not MachineUtil.hasDuplicateNames(self)

        # save to config file
        if not pre_ready_call:
            # FIXME: record to file
            pass

    @abc.abstractmethod
    def _evaluate(self, component_id, location, is_dumb, default_offline_reason):
        pass

    def _after_devices_connectors_evaluated(self):
        pass

    def _callEvaluate(self, parent):
        assert self._parent is None
        self._parent = parent

        self._realId, self._realLocation, self._realDumb, self._realOfflineReason = self._evaluate(self._id, self._location, self._bDumb, self._defaultOfflineReason if not self._bDumb else None)

        if self._id is not None:
            assert self._realId == self._id

        if self._location is not None:
            assert self._realLocation == self._location

        if self._bDumb:
            assert self._realDumb

        if self._realDumb:
            assert self._realOfflineReason is None
        else:
            if self._realOfflineReason is not None:
                assert isinstance(self._realOfflineReason, OfflineReason)

        for d in self._devices:
            ComponentDeviceConnectorPropertiesFile.modify_device(d)
            d._callEvaluate(self)

        for x in self._connectors:
            ComponentDeviceConnectorPropertiesFile.modify_connector(x)
            x._callEvaluate(self)

        self._after_devices_connectors_evaluated()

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

        # read:  self.has_set_id()
        # write: self.set_id(), self.set_location()
        #        Can do the above operation only when this device is NOT attached to machine
        self._id = None
        self._location = None

        # read:  self.get_name()
        # write: self.set_name()
        self._name = None

        # read:  self.get_id(), self.get_location(), self.is_dumb(), self.is_online(), self.is_disabled(), self.get_offline_reason()
        #        Can do the above operation only when this device is attached to machine
        # write: self._real* are set by self._evaluate() when attached to machine
        self._realId = None
        self._realLocation = None
        self._realDumb = None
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

    def has_set_id(self):
        return self._id is not None

    def get_name(self):
        return self._name

    def get_id(self):
        assert self._getMachine() is not None

        return self._realId

    def get_location(self):
        assert self._getMachine() is not None

        return self._realLocation

    def is_dumb(self):
        assert self._getMachine() is not None

        return self._realDumb

    def is_online(self):
        assert self._getMachine() is not None
        if isinstance(self._parent, Component):
            assert self._parent.is_online()

        if self._realDumb:
            return True
        else:
            return (self._realOfflineReason is None)

    def is_disabled(self):
        assert self._getMachine() is not None
        if isinstance(self._parent, Component):
            assert self._parent.is_online()

        if self._realDumb:
            return False
        else:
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
        assert self._getMachine() is not None
        if isinstance(self._parent, Component):
            assert self._parent.is_online()

        if self._realDumb:
            assert False
        else:
            if self._realOfflineReason is None:
                assert False
            else:
                return self._realOfflineReason

    def set_id(self, device_id, pre_ready_call=False):
        assert pre_ready_call
        assert self._getMachine() is None

        # do set
        assert self._id is None
        self._id = device_id

    def set_location(self, location, pre_ready_call=False):
        assert pre_ready_call
        assert self._getMachine() is None

        # do set
        assert self._location is None
        self._location = location

    def set_name(self, name, pre_ready_call=False):
        assert self._readyCheck(pre_ready_call)

        # do set
        if name == self._name:
            return
        self._name = name

        # post set check
        assert not MachineUtil.hasDuplicateNames(self)

        if not pre_ready_call:
            # FIXME: record to file
            pass

    @abc.abstractmethod
    def _evaluate(self, device_id, location, is_dumb):
        pass

    def _callEvaluate(self, parent):
        assert self._parent is None
        self._parent = parent

        self._realId, self._realLocation, self._realDumb, self._realOfflineReason = self._evaluate(self._id, self._location)

        if self._id is not None:
            assert self._realId == self._id

        if self._location is not None:
            assert self._realLocation == self._location

        if self._parent.is_dumb():
            assert self._realDumb

        if self._realDumb:
            assert self._realOfflineReason is None
        else:
            if self._realOfflineReason is not None:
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

        # read:  self.has_set_id()
        # write: self.set_id(), self.set_location(), self.set_peer_connector_matcher()
        #        Can do the above operation only when this connector is NOT attached to machine
        self._id = None
        self._location = None
        self._peerConnectorMatcher = None

        # read:  self.get_name()
        # write: self.set_name()
        self._name = None

        # read:  self.get_id(), self.get_location(), self.get_peer_connector_matcher(), self.is_dumb(), self.is_online(), self.is_disabled(), self.get_offline_reason(), self.get_peer_connector()
        #        Can do the above operation only when this connector is attached to machine
        # write: self._real* are set by self._evaluate() when attached to machine
        self._realId = None
        self._realLocation = None
        self._realPeerConnectorMatcher = None
        self._realDumb = None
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

    def has_set_id(self):
        return self._id is not None

    def get_name(self):
        return self._name

    def get_id(self):
        assert self._getMachine() is not None

        return self._realId

    def get_location(self):
        assert self._getMachine() is not None

        return self._realLocation

    def get_peer_connector_matcher(self):
        assert self._getMachine() is not None

        return self._realPeerConnectorMatcher

    def is_dumb(self):
        assert self._getMachine() is not None

        return self._realDumb

    def is_online(self):
        assert self._getMachine() is not None
        if isinstance(self._parent, Component):
            assert self._parent.is_online()

        if self._realDumb:
            return True
        else:
            return (self._realOfflineReason is None)

    def is_disabled(self):
        assert self._getMachine() is not None
        if isinstance(self._parent, Component):
            assert self._parent.is_online()

        if self._realDumb:
            return False
        else:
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
        assert self._getMachine() is not None
        if isinstance(self._parent, Component):
            assert self._parent.is_online()

        if self._realDumb:
            assert False
        else:
            if self._realOfflineReason is None:
                assert False
            else:
                return self._realOfflineReason

    def get_peer_connector(self):
        assert self._readyCheck(False)

        # FIXME
        assert False

    def set_id(self, device_id, pre_ready_call=False):
        assert pre_ready_call
        assert self._getMachine() is None

        # do set
        assert self._id is None
        self._id = device_id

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
        assert not MachineUtil.hasDuplicateNames(self)

        if not pre_ready_call:
            # FIXME: record to file
            pass

    @abc.abstractmethod
    def _evaluate(self, device_id, peer_connector_matcher):
        pass

    def _callEvaluate(self, parent):
        assert self._parent is None
        self._parent = parent

        self._realId, self._realLocation, self._realPeerConnectorMatcher, self._realDumb, self._realOfflineReason = self._evaluate(self._id, self._location, self._peerConnectorMatcher)

        if self._id is not None:
            assert self._realId == self._id

        if self._location is not None:
            assert self._realLocation == self._location

        if self._peerConnectorMatcher is not None:
            assert self._realPeerConnectorMatcher == self._peerConnectorMatcher

        if self._parent.is_dumb():
            assert self._realDumb

        if self._realDumb:
            assert self._realOfflineReason is None
        else:
            if self._realOfflineReason is not None:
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

    def _evaluate(self, component_id, location, is_dumb, default_offline_reason):
        return (
            component_id,   # realId
            location,       # realLocation
            True,           # realDumb
            None            # realOfflineReason
        )


class DumbDevice(Device):

    def __init__(self, *kargs, real_id=None, real_location=None):
        super().__init__(*kargs)
        self.__realId = real_id
        self.__realLocation = real_location

    def _evaluate(self, device_id, location):
        if device_id is None:
            device_id = self.__realId
        if location is None:
            location = self.__realLocation
        return (
            device_id,   # realId
            location,    # realLocation
            True,        # realDumb
            None         # realOfflineReason
        )


class DumbConnector(Connector):

    def __init__(self, *kargs, real_id=None, real_location=None):
        super().__init__(*kargs)
        self.__realId = real_id
        self.__realLocation = real_location

    def _evaluate(self, connector_id, location, peer_connector_matcher):
        if connector_id is None:
            connector_id = self.__realId
        if location is None:
            location = self.__realLocation
        return (
            connector_id,   # realId
            location,       # realLocation
            None,           # peerConnectorMatcher
            True,           # realDumb
            None            # realOfflineReason
        )


class MachineUtil:

    # FIXME
    def check_peer_connector_matcher():
        pass

    @classmethod
    def hasDuplicateIds(cls, obj):
        return False
        # return cls._hasDuplicateX(obj,
        #                           lambda m: (None, None),
        #                           lambda c: (c.get_type(), c.get_id()),
        #                           lambda d: (d._parent, d.get_type(), d.get_id()),
        #                           lambda x: x[1] is not None)

    @classmethod
    def hasDuplicateNames(cls, obj):
        return False
        # return cls._hasDuplicateX(obj,
        #                           lambda m: m.get_name(),
        #                           lambda c: c.get_name(),
        #                           lambda d: d.get_name(),
        #                           lambda x: x is not None)

    @classmethod
    def hasDuplicateLocations(cls, obj):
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
