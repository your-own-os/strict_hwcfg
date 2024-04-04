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
from ...vendor_plugin_standard import VendorPluginStandardComponent


# FIXME: should change to realtek bluetooth chip device
class TheComponent(VendorPluginStandardComponent):

    def __init__(self, model, block, componentType, sysSnapshot, privateData):
        # probe
        udevDevice = sysSnapshot.udev.use_first_device([
                   lambda x: x.dev.get('ID_MODEL', '') == 'Bluetooth_Radio',
                   lambda x: x.dev.get('ID_VENDOR_FROM_DATABASE', '') == 'Realtek Semiconductor Corp.',
               ])
        if udevDevice is None:
            raise self.ProbeFailed()

        # create object
        super().__init__(model, block, None, componentType,
                         sysSnapshot,
                         udevDevice.dev['DEVPATH'],   # runId
                         None,                        # saveId, FIXME?
                         privateData)



                   lambda x: 'ID_USB_SERIAL_SHORT' in x.dev and Util.compareAndNoneForAll(x.dev['ID_USB_SERIAL_SHORT'], component_id),


        devices = [
            DumbDevice(None, None, None, DeviceType.BLUETOOTH_HOST_CONTROLLER),
            DumbDevice(None, None, None, DeviceType.RFKILL),
        ]
        connectors = [
            DumbConnector(ConnectorType.FEMALE_CONNECTOR_BLUETOOTH_5_0),
            DumbConnector(ConnectorType.MALE_CONNECTOR_USB_2_0),
        ]
        super().__init__(*kargs, devices, connectors)

    def _evaluate(self, component_id, location, is_dumb, default_offline_reason):
        if is_dumb:
            return (component_id, location, True, None)                              # dumb

        dev = self._getMachine()._sysSnapshot.use_first_udev_device([
                   lambda x: x.dev.get('ID_MODEL', '') == 'Bluetooth_Radio',
                   lambda x: x.dev.get('ID_VENDOR_FROM_DATABASE', '') == 'Realtek Semiconductor Corp.',
                   lambda x: 'ID_USB_SERIAL_SHORT' in x.dev and Util.compareAndNoneForAll(x.dev['ID_USB_SERIAL_SHORT'], component_id),
               ])
        if dev is None:
            return (component_id, location, False, default_offline_reason)           # offline

        self._getMachine()._sysSnapshot.use_sub_udev_devices(dev)
        return (dev.dev['ID_USB_SERIAL_SHORT'], location, False, None)           # online
