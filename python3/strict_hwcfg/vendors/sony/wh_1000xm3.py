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
        self._myDevices = [
            DumbDevice(None, None, None, DeviceType.LOUDSPEAKER),
            Microphone(None, None, None, DeviceType.MICROPHONE),
            TouchKey(None, None, None, DeviceType.INPUT),
            DumbDevice(None, None, None, DeviceType.MALE_CONNECTOR_BLUETOOTH_4_2, None),
        ]

        sysSnapshot = self.__getMachine()._sysSnapshot
        item = sysSnapshot.use_first_bluetooth_device([
                   lambda x: x.name == 'WH-1000XM3',
                   lambda x: Util.compareAndNoneForAll("bluetooth-" + x.macAddress, componentId),
               ])

        if item is None:
            # offline
            return (False, self._myDevices, componentId, defaultOfflineReason)

        componentId = "bluetooth-" + item.macAddress

        self._touchKeyUdevDev = None
        while True:
            ret = sysSnapshot.use_first_udev_device([
                      lambda x: x.udevDev["HID_NAME"] == 'WH-1000XM3 (AVRCP)',
                      lambda x: x.udevDev["HID_PHYS"] == componentId
                  ])
            if ret is None:
                # touch key device is offline
                break

            self._myDevices[2]._udevDev = ret.udevDev
            self._myDevices[2].set_offline_reason(None)
            break

        return (False, self._myDevices, componentId, None)

    def get_touch_key_udev_device(self):
        return self._myDevices[2].get_udev_device()


class Microphone(ParentManagedDevice):

    def __init__(self, *kargs):
        super().__init__(*kargs, offline_reason=OfflineReason.DISABLED_BY_USERSPACE_CONFIG)


class TouchKey(ParentManagedDevice):

    def __init__(self, *kargs):
        super().__init__(*kargs)
        self._udevDev = None

    def get_udev_device(self):
        return self._udevDev
