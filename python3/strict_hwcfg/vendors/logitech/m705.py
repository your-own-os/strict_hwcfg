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

    def _evaluate(self, component_id, is_dumb, default_offline_reason):
        devices = [
            DumbDevice(None, None, None, DeviceType.BATTERY, None),
            DumbDevice(None, None, None, DeviceType.MALE_CONNECTOR_USB_3_0, None),
        ]

        if is_dumb:
            return (component_id, devices, True, None)                             # dumb

        sysSnapshot = self._getMachine()._sysSnapshot
        item = sysSnapshot.use_first_udev_device([
                    lambda x: x.udevDev["HID_NAME"] == 'Logitech M705',
                    lambda x: Util.compareWithNone(x.udevDev["HID_PHYS"], component_id),
                ])
        if item is not None:
            return (item.udevDev["HID_PHYS"], devices, False, None)                # online
        else:
            return (component_id, devices, False, default_offline_reason)          # offline
