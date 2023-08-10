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


from ...util import Util
from ...const import DeviceType, OfflineReason
from ...machine import Component, Device, DumbDevice, ParentManagedDevice


class TheComponent(Component):

    def _evaluate(self, componentId, defaultOfflineReason):
        devices = [
            DumbDevice(None, None, None, DeviceType.LOUDSPEAKER),
            ParentManagedDevice(None, None, None, DeviceType.MICROPHONE, OfflineReason.DISABLED_BY_USERSPACE_CONFIG),
            ParentManagedDevice(None, None, None, DeviceType.INPUT),
            DumbDevice(None, None, None, DeviceType.MALE_CONNECTOR_BLUETOOTH_4_2, None),
        ]

        sysSnapshot = self.__getMachine()._sysSnapshot
        item = sysSnapshot.getAndUseFirstDevice([
                    lambda x: isinstance(x, sysSnapshot.BluetoothDevice),
                    lambda x: x.name == 'WH-1000XM3',
                    lambda x: Util.compareWithNone("bluetooth-" + x.macAddress, componentId),
                ])
        if item is not None:
            # offline
            return (False, devices, componentId, defaultOfflineReason)

        # online
        componentId = "bluetooth-" + item.macAddress

        touchKeyItem = sysSnapshot.getAndUseFirstDevice([
                            lambda x: isinstance(x, sysSnapshot.UdevDevice),
                            lambda x: x.udevDev["HID_NAME"] == 'WH-1000XM3 (AVRCP)',
                            lambda x: x.udevDev["HID_PHYS"] == componentId,
                        ])
        assert touchKeyItem is not None
        self._touchKeyUdevDev = touchKeyItem.udevDev

        return (False, devices, componentId, None)

    def get_touch_key_udev_device(self):
        return self._touchKeyUdevDev


class TouchKey(ParentManagedDevice):

    def get_udev_device(self):
        return self._udevDev
