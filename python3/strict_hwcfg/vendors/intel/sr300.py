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
from ...machine import Component, ParentManagedDevice, DumbDevice


class TheComponent(Component):

    def _evaluate(self, componentId, defaultOfflineReason):
        devices = [
            ParentManagedDevice(None, None, None, DeviceType.CAMERA),
            ParentManagedDevice(None, None, None, DeviceType.TREE_DIMENSION_SENSOR),
            DumbDevice(None, None, None, DeviceType.MICROPHONE),
            DumbDevice(None, None, None, DeviceType.MALE_CONNECTOR_USB_3),
        ]

        sysSnapshot = super().__getMachine()._sysSnapshot
        dev = sysSnapshot.get_first_udev_device([
                    lambda x: x.udevDev["DEVTYPE"] == 'disk',
                    lambda x: x.udevDev["ID_MODEL_FROM_DATABASE"] == 'RealSense SR300',
                    lambda x: Util.compareAndNoneForAll(x.udevDev["ID_SERIAL_SHORT"], componentId),
                ])
        if dev is None:
            # offline
            return (False, devices, componentId, defaultOfflineReason)

        self.set_serial(dev.udevDev["ID_SERIAL_SHORT"])
        assert Util.sysDevPathGetMain("usb-device", dev.udevDev["DEVPATH"]) == dev.udevDev["DEVPATH"]

        sysSnapshot.use_udev_device_tree(dev)

        return (False, devices, dev.udevDev["ID_SERIAL_SHORT"], None)
