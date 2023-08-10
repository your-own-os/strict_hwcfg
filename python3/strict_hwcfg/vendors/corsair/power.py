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
from ...const import DeviceType
from ...machine import Component, ParentManagedDevice


class TheComponent(Component):

    def _evaluate(self, componentId, defaultOfflineReason):
        self._myDevices = [
            HwmonDevice(None, None, None, DeviceType.HWMON),
        ]

        sysSnapshot = self.__getMachine()._sysSnapshot
        dev = sysSnapshot.get_first_udev_device([
                    lambda x: x.udevDev["ID_VENDOR_FROM_DATABASE"] == 'Corsair',
                    lambda x: x.udevDev["ID_MODEL_FROM_DATABASE"] == 'HX1200i Power Supply',
                ])
        if dev is None:
            # offline
            return (False, self._myDevices, componentId, defaultOfflineReason)

        assert Util.sysDevPathGetMain("usb-device", dev.udevDev["DEVPATH"]) == dev.udevDev["DEVPATH"]

        for d in sysSnapshot.get_all_sub_udev_devices(dev):
            if d.udevDev["SUBSYSTEM"] == "hwmon":
                self._myDevices[0]._udevDev = d.udevDev
                self._myDevices[0].set_real_offline_reason(None)
                break

        sysSnapshot.use_udev_device_tree(dev)

        return (False, self._myDevices, None, None)

    def get_hwmon_udev_device(self):
        return self._myDevices[0].get_udev_device()


class HwmonDevice(ParentManagedDevice):

    def __init__(self, *kargs):
        super().__init__(*kargs)
        self._udevDev = None

    def get_udev_device(self):
        return self._udevDev




P: /devices/pci0000:00/0000:00:01.1/0000:01:00.0/usb1/1-11/1-11:1.0/0003:1B1C:1C08.0001/hwmon/hwmon7
M: hwmon7
R: 7
U: hwmon
E: DEVPATH=/devices/pci0000:00/0000:00:01.1/0000:01:00.0/usb1/1-11/1-11:1.0/0003:1B1C:1C08.0001/hwmon/hwmon7
E: SUBSYSTEM=hwmon
E: USEC_INITIALIZED=13868626
E: ID_SEAT=seat-main
E: TAGS=:seat-main:
E: CURRENT_TAGS=:seat-main:
