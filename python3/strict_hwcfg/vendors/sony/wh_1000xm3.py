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

    def _evaluate(self, bDumb, id, defaultOfflineReason):
        if bDumb:
            self._cDumb = True
            return

        self._cDumb = False

        self._cDevices = [
            DumbDevice(None, None, None, DeviceType.LOUDSPEAKER, None),
            Microphone(),
            TouchKey(),
            DumbDevice(None, None, None, DeviceType.MALE_CONNECTOR_BLUETOOTH_4_2, None),
        ]

        self._cId = id
        self._cOnline = False
        self._cOfflineReason = defaultOfflineReason
        item = self.__getMachine()._sysSnapshot.getAndUseFirstDevice(deviceType="bluetooth", filterFun=lambda x: x.name == 'WH-1000XM3' and (x.macAddress == self._cId) if self._cId is not None else True)
        if item is not None:
            item.used = True
            self._cId = item.macAddress
            self._cOnline = True
            self._cOfflineReason = None
            self._cUdevDev = item.udevDev

    def _getDumb(self):
        return self._cDumb

    def _getDevices(self):
        assert not self._cDumb
        return self._cDevices

    def _getId(self):
        assert not self._cDumb
        return self._cId

    def _getOnline(self):
        assert not self._cDumb
        return (self._bOnline, self._cOfflineReason)


class Microphone(Device):

    def __init__(self):
        super().__init__(None, None, None, DeviceType.MICROPHONE)

    def _evaluate(self, bDumb, id, defaultOfflineReason):
        self._cDumb = bDumb
        self._cOnline = False
        self._cOfflineReason = defaultOfflineReason if defaultOfflineReason is not None else OfflineReason.DISABLED_BY_USERSPACE_CONFIG

    def _getDumb(self):
        return self._cDumb

    def _getId(self):
        assert False

    def _getOnline(self):
        assert False


class TouchKey(Device):

    def __init__(self):
        super().__init__(None, None, None, DeviceType.INPUT)

    def _evaluate(self, bDumb, id, defaultOfflineReason):
        if bDumb:
            self._cDumb = True
            return

        self._cDumb = False

        self._cId = self._parent._cId

        self._cOnline = False
        self._cOfflineReason = self._defaultOfflineReason
        self._cUdevDev = None
        item = self.__getMachine()._sysSnapshot.getAndUseFirstDevice(deviceType="udev", filterFun=lambda x: x.udevDev["NAME"] == 'WH-1000XM3 (AVRCP)' and x.udevDev["PHYS"] == self._cId)
        if item is not None:
            item.used = True
            self._cOnline = True
            self._cOfflineReason = None
            self._cUdevDev = item.udevDev

    def _getDumb(self):
        return self._cDumb

    def _getId(self):
        assert not self._cDumb
        return self._cId

    def _getOnline(self):
        assert not self._cDumb
        return (self._cOnline, self._cOfflineReason)

    def get_udev_device(self):
        assert not self._cDumb
        return self._cUdevDev
