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


from ...vendor_plugin_standard import VendorPluginStandardComponent


class Component(VendorPluginStandardComponent):

    def __init__(self, sysSnapshot, vendorPlugin, componentInfo):
        # probe
        udevDevice = sysSnapshot.udev.query_first_device([
                    lambda x: x.dev.get('ID_MODEL', '') == 'Bluetooth_Radio',
                    lambda x: x.dev.get('ID_VENDOR_FROM_DATABASE', '') == 'Realtek Semiconductor Corp.',
                ])
        if udevDevice is None:
            raise self.ProbeFailed()

        # create object
        super().__init__(sysSnapshot, vendorPlugin, componentInfo,
                         None,                                          # serial
                         udevDevice.dev['DEVPATH'],                     # componentId
                         None,                                          # offlineReason
                         udevDevice.dev['ID_USB_SERIAL_SHORT'])         # componentSaveInfo
        self.__udevDev = udevDevice.dev

        # use
        sysSnapshot.udev.use_devices(sysSnapshot.udev.query_device_tree_by_dev(udevDevice))

    def get_udev_device(self):
        return self.__udevDev


# FIXME: should change to realtek bluetooth chip device
