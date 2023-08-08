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

from ...const import DeviceType
from ...handy import SysSnapshot
from ...machine import Component, Device, DumbDevice


class TheComponent(Component):

    def __init__(self, context, id):
        super().__init__(context.vendor, context.model, context.block, context.component_type, id)

    def _evaluate(self):
        if self._bDumb:
            return

        self._bOnline = False
        for item in self.__getMachine()._sysSnapshot.get_devices():
            if isinstance(item, SysSnapshot.BluetoothDevice) and not item.used:
                if item.name == 'WH-1000XM3':
                    if self._id is None or self._id == item.macAddress:
                        item.used = True
                        self._bOnline = True
                        break

        self._devices = [
            DumbDevice(None, None, None, DeviceType.LOUDSPEAKER, None),
            DumbDevice(None, None, None, DeviceType.MICROPHONE, None),
            TouchKey(self),
            DumbDevice(None, None, None, DeviceType.MALE_CONNECTOR_BLUETOOTH_4_2, None),
        ]

        if self._bOnline:
            self._offlineReason = None
        else:
            self._offlineReason = self._defaultOfflineReason

    def _getDumb(self):
        return False

    def _getId(self):
        

    def _getDevices(self):
        return self._devices

    def _getOnline(self):
        return (self._bOnline, self._offlineReason)


class TouchKey(Device):

    def __init__(self, parent):
        super().__init__(None, None, None, DeviceType.INPUT, parent.get_id())

    def get_udev_device(self):
        return self._udevDev

    def _evaluate(self):




        self._bOnline = False
        for item in self.__getMachine()._sysSnapshot.get_devices():
            if isinstance(item, SysSnapshot.UdevDevice) and not item.used:
                if item.udevDev["NAME"] == 'WH-1000XM3 (AVRCP)':
                    if self._parent._id is None or self._parent._id == item.udevDev["PHYS"]:
                        item.used = True
                        self._udevDev = item.udevDev
                        self._bOnline = True
                        break
        assert self._bOnline == self._parent._bOnline

        self._offlineReason = None

    def _getDumb(self):
        return False

    def _getOnline(self):
        return (self._bOnline, self._offlineReason)
