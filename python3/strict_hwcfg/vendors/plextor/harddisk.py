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
from ...types import DeviceType
from ...machine import Component, DumbDevice


class TheComponent(Component):

    def __init__(self, *kargs):
        devices = [
            # E: DEVPATH=/devices/pci0000:40/0000:40:01.1/0000:41:00.0/nvme/nvme0/hwmon0
            DumbDevice(None, None, None, DeviceType.SENSOR_TEMPERATURE),
        ]
        connectors = [
        ]
        super().__init__(*kargs, devices, connectors)

    def _evaluate(self, component_id, is_dumb, default_offline_reason):
        if is_dumb:
            return (component_id, True, None)                              # dumb

        dev = self._getMachine()._sysSnapshot.get_first_udev_device([
                    lambda x: x.udevDev.get("DEVTYPE", "") == 'disk',
                    lambda x: x.udevDev.get("ID_SERIAL", "") == 'PLEXTOR_PX-512M9PeGN',
                    lambda x: Util.compareAndNoneForAll(x.udevDev["ID_SERIAL_SHORT"], component_id),
                ])
        if dev is None:
            return (component_id, False, default_offline_reason)           # offline

        mainDevPath = Util.sysDevPathGetMain("pci-slot-r", dev.udevDev["DEVPATH"])    # /devices/pci0000:40/0000:40:01.1/0000:41:00.0/nvme/nvme0/nvme0n1 -> /devices/pci0000:40/0000:40:01.1/0000:41:00.0

        self.set_serial(dev.udevDev["ID_SERIAL_SHORT"])

        self.__udevDev = self._getMachine()._sysSnapshot.get_udev_device_by_devpath(mainDevPath).udevDev

        self._getMachine()._sysSnapshot.use_udev_device_tree_by_devpath(mainDevPath)

        return (dev.udevDev["ID_SERIAL_SHORT"], False, None)               # online

    def get_udev_device(self):
        return self.__udevDev
