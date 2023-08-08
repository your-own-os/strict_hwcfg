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


from ...const import DeviceType, OfflineReason
from ...handy import SysSnapshot
from ...machine import Component, Device, DumbDevice


class TheComponent(Component):

    def __init__(self, context):
        super().__init__(context.vendor, context.model, context.block, context.component_type)
        self._cDevices = None           # list
        self._cId = None                # str
        self._cOnline = None            # bool
        self._cOfflineReason = None     # enum

    def _evaluate(self):
        if self._bDumb:
            return

        self._cDevices = [
            DumbDevice(None, None, None, DeviceType.LOUDSPEAKER, None),
            Microphone(),
            TouchKey(),
            DumbDevice(None, None, None, DeviceType.MALE_CONNECTOR_BLUETOOTH_4_2, None),
        ]

        self._cId = None
        self._cOnline = False
        self._cOfflineReason = self._defaultOfflineReason
        for item in self.__getMachine()._sysSnapshot.get_devices():
            if isinstance(item, SysSnapshot.BluetoothDevice) and not item.used:
                if item.name == 'WH-1000XM3':
                    if self._id is None or self._id == item.macAddress:
                        item.used = True
                        self._cId = item.macAddress
                        self._cOnline = True
                        self._cOfflineReason = None
                        break

    def _getDumb(self):
        return self._bDumb

    def _getDevices(self):
        assert not self._bDumb
        return self._cDevices

    def _getId(self):
        assert not self._bDumb
        return self._cId

    def _getOnline(self):
        assert not self._bDumb
        return (self._bOnline, self._offlineReason)


class Microphone(Device):

    def __init__(self):
        super().__init__(None, None, None, DeviceType.MICROPHONE)
        self._cOnline = False
        self._cOfflineReason = OfflineReason.DISABLED_BY_USERSPACE_CONFIG

    def _evaluate(self):
        pass

    def _getDumb(self):
        return self._bDumb

    def _getId(self):
        assert not self._bDumb
        return None

    def _getOnline(self):
        assert not self._bDumb
        return (self._cOnline, self._cOfflineReason)


class TouchKey(Device):

    def __init__(self):
        super().__init__(None, None, None, DeviceType.INPUT)
        self._cId = None                # str
        self._cOnline = None            # bool
        self._cOfflineReason = None     # enum
        self._cUdevDev = None           # udev device object

    def get_udev_device(self):
        return self._cUdevDev

    def _evaluate(self):
        if self._bDumb:
            return

        self._cId = self._parent._cId

        self._cOnline = False
        self._cOfflineReason = self._defaultOfflineReason
        self._cUdevDev = None
        for item in self.__getMachine()._sysSnapshot.get_devices():
            if isinstance(item, SysSnapshot.UdevDevice) and not item.used:
                if item.udevDev["NAME"] == 'WH-1000XM3 (AVRCP)' and item.udevDev["PHYS"] == self._cId:
                    item.used = True
                    self._cOnline = True
                    self._cOfflineReason = None
                    self._cUdevDev = item.udevDev
                    break
        assert self._cOnline == self._parent._cOnline

    def _getDumb(self):
        return self._bDumb

    def _getId(self):
        assert not self._bDumb
        return self._cId

    def _getOnline(self):
        assert not self._bDumb
        return (self._cOnline, self._cOfflineReason)
