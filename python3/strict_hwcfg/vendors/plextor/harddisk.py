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
import re
from ...util import Util
from ...const import DeviceType
from ...machine import Component, DumbDevice


class TheComponent(Component):

    def _evaluate(self, componentId, defaultOfflineReason):
        devices = [
            # E: DEVPATH=/devices/pci0000:40/0000:40:01.1/0000:41:00.0/nvme/nvme0/hwmon0
            DumbDevice(None, None, None, DeviceType.SENSOR_TEMPERATURE),
        ]

        sysSnapshot = self.__getMachine()._sysSnapshot
        item = sysSnapshot.getFirstDevice([
                    lambda x: isinstance(x, sysSnapshot.UdevDevice),
                    lambda x: x.udevDev["DEVTYPE"] == 'disk',
                    lambda x: x.udevDev["ID_SERIAL"] == 'PLEXTOR_PX-512M9PeGN',
                    lambda x: Util.compareWithNone(x.udevDev["ID_SERIAL_SHORT"], componentId),
                    lambda x: re.fullmatch(".*/nvme[0-9]+n[0-9]+", x.udevDev["DEVPATH"]) is not None,
                ])
        if item is not None:
            self.set_serial(item.udevDev["ID_SERIAL_SHORT"])
            pciLocation = os.path.dirname(os.path.dirname(os.path.dirname(item.udevDev["DEVPATH"])))    # /devices/pci0000:40/0000:40:01.1/0000:41:00.0/nvme/nvme0/nvme0n1 -> /devices/pci0000:40/0000:40:01.1/0000:41:00.0
            self._udevDev = sysSnapshot.getAndUseFirstDevice([
                                    lambda x: isinstance(x, sysSnapshot.UdevDevice),
                                    lambda x: x.udevDev["DEVPATH"] == pciLocation,
                                ])
            sysSnapshot.useDevices([
                lambda x: isinstance(x, sysSnapshot.UdevDevice),
                lambda x: x.udevDev["DEVPATH"].startswith(pciLocation + "/"),
            ])
            return (False, devices, item.udevDev["ID_SERIAL_SHORT"], None)       # online
        else:
            return (False, devices, componentId, defaultOfflineReason)           # offline

    def get_udev_device(self):
        return self._udevDev
