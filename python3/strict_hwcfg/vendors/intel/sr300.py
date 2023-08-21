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
from ...types import DeviceType, ConnectorType
from ...machine import Component, DumbDevice, DumbConnector


class TheComponent(Component):

    def __init__(self, *kargs):
        devices = [
            DumbDevice(None, None, None, DeviceType.CAMERA),
            DumbDevice(None, None, None, DeviceType.TREE_DIMENSION_SENSOR),
            DumbDevice(None, None, None, DeviceType.MICROPHONE),
        ]
        connectors = [
            DumbConnector(ConnectorType.MALE_CONNECTOR_USB_3_0),
        ]
        super().__init__(*kargs, devices, connectors)

    def _evaluate(self, component_id, location, is_dumb, default_offline_reason):
        if is_dumb:
            return (component_id, location, True, None)                              # dumb

        dev = self._getMachine()._sysSnapshot.get_first_udev_device([
                    lambda x: x.udevDev.get("DEVTYPE", "") == 'usb_device',
                    lambda x: x.udevDev.get("ID_MODEL_FROM_DATABASE", "") == 'RealSense SR300',
                    lambda x: Util.compareAndNoneForAll(x.udevDev["ID_SERIAL_SHORT"], component_id),
                ])
        if dev is None:
            return (component_id, location, False, default_offline_reason)           # offline

        self.set_serial(dev.udevDev["ID_SERIAL_SHORT"])
        assert Util.sysDevPathGetMain("usb-device", dev.udevDev["DEVPATH"]) == dev.udevDev["DEVPATH"]

        self._getMachine()._sysSnapshot.use_udev_device_tree(dev)

        return (dev.udevDev["ID_SERIAL_SHORT"], location, False, None)               # online

    def get_camera_device(self):
        return self._devices[0]

    def get_3d_sensor_device(self):
        return self._devices[1]

    def get_microphone_device(self):
        return self._devices[2]
