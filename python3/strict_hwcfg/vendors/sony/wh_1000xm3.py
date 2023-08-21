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
from ...types import DeviceType, ConnectorType, OfflineReason
from ...machine import Component, Device, DumbDevice, DumbConnector


class TheComponent(Component):

    def __init__(self, *kargs):
        devices = [
            DumbDevice(None, None, None, DeviceType.LOUDSPEAKER),
            Microphone(),
            TouchKey(),
        ]
        connectors = [
            DumbConnector(ConnectorType.MALE_CONNECTOR_BLUETOOTH_4_2),
        ]
        super().__init__(*kargs, devices, connectors)

    def _evaluate(self, component_id, location, is_dumb, default_offline_reason):
        if is_dumb:
            return (component_id, location, True, None)                              # dumb

        dev = self._getMachine()._sysSnapshot.use_first_bluetooth_device([
                   lambda x: x.properties['Name'] == 'WH-1000XM3',
                   lambda x: Util.compareAndNoneForAll(x.mac_address, component_id),
               ])
        if dev is None:
            return (component_id, location, False, default_offline_reason)           # offline

        return (dev.mac_address, location, False, None)               # online

    def get_touch_key(self):
        return self._devices[2]


class Microphone(Device):

    def __init__(self):
        super().__init__(None, None, None, DeviceType.MICROPHONE)

    def _evaluate(self, device_id, location):
        if self._parent.is_dumb():
            return (device_id, location, True, None)                                           # dumb

        return (device_id, location, False, OfflineReason.DISABLED_BY_USERSPACE_CONFIG)        # offline


class TouchKey(Device):

    def __init__(self):
        super().__init__(None, None, None, DeviceType.INPUT)

    def _evaluate(self, device_id, location):
        if self._parent.is_dumb():
            return (device_id, location, True, None)                                           # dumb

        if not self._parent.is_online():
            return (device_id, location, False, OfflineReason.UNKNOWN)                         # parent is offline

        dev = self._getMachine()._sysSnapshot.use_first_udev_device([
                    lambda x: x.udevDev['SUBSYSTEM'] == 'hid',
                    lambda x: x.udevDev["HID_NAME"] == 'WH-1000XM3 (AVRCP)',
                    lambda x: x.udevDev["HID_PHYS"] == self._parent.get_id(),
                ])
        if dev is None:
            return (device_id, location, False, OfflineReason.UNKNOWN)                         # i am offline

        self.__udevDev = dev.udevDev
        return (device_id, location, False, None)                                              # online

    def get_udev_device(self):
        return self.__udevDev
