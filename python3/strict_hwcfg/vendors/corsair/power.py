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
from ...types import DeviceType, OfflineReason
from ...machine import Component, Device


class TheComponent(Component):

    def __init__(self, *kargs):
        devices = [
            HwmonDevice(),
        ]
        connectors = [
        ]
        super().__init__(*kargs, devices, connectors)

    def _evaluate(self, component_id, location, is_dumb, default_offline_reason):
        if is_dumb:
            return (component_id, location, True, None)                              # dumb

        dev = self._getMachine()._sysSnapshot.get_first_udev_device([
                    lambda x: x.udevDev.get("ID_VENDOR_FROM_DATABASE", "") == 'Corsair',
                    lambda x: x.udevDev.get("ID_MODEL_FROM_DATABASE", "") == 'HX1200i Power Supply',
                ])
        if dev is None:
            return (component_id, location, False, default_offline_reason)           # offline

        assert Util.sysDevPathGetMain("usb-device", dev.udevDev["DEVPATH"]) == dev.udevDev["DEVPATH"]
        self._mainDev = dev
        return (component_id, location, False, None)                                 # online

    def _after_devices_connectors_evaluated(self):
        if self.is_dumb() or not self.is_online():
            return
        self._getMachine()._sysSnapshot.use_udev_device_tree(self._mainDev)
        del self._mainDev

    def get_hwmon_device(self):
        return self._devices[0]


class HwmonDevice(Device):

    def __init__(self):
        super().__init__(None, None, None, DeviceType.HWMON)

    def _evaluate(self, device_id, location):
        if self._parent.is_dumb():
            return (device_id, location, True, None)                                                    # dumb

        if not self._parent.is_online():
            return (device_id, location, False, OfflineReason.UNKONWN)                                  # parent is offline

        dev = None
        for d in self._getMachine()._sysSnapshot.get_sub_udev_devices(self._parent._mainDev):
            if d.udevDev["SUBSYSTEM"] == "hwmon":
                dev = d
                break
        if dev is None:
            return (device_id, location, False, OfflineReason.UNKONWN)                                  # i am offline

        self.__udevDev = dev.udevDev
        return (device_id, location, False, None)                                                       # online

    def get_udev_device(self):
        return self.__udevDev
