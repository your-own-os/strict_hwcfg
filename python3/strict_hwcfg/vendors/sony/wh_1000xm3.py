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
from ...types import OfflineReason
from ...vendor_plugin_standard import VendorPluginStandardComponent
from ...vendor_plugin_standard import VendorPluginStandardSavedComponent


class HeadsetComponent(VendorPluginStandardComponent):

    def __init__(self, sysSnapshot, vendorPlugin, componentInfo):
        # probe
        btDev = sysSnapshot.bluetooth.query_first_device([
                    lambda x: x.properties['Name'] == 'WH-1000XM3',
                ])
        if btDev is None:
            raise self.ProbeFailed()

        if btDev.is_connected:
            # probe
            touchKeyDev = sysSnapshot.udev.query_first_device([
                        lambda x: x.dev["SUBSYSTEM"] == "input",
                        lambda x: x.dev.get("NAME", "") == "WH-1000XM3 (AVRCP)",
                        lambda x: x.dev.get("PHYS", "") == btDev.mac_address,
                    ])
            if touchKeyDev is None:
                # FIXME: sometimes PHYS is assigned the mac-address of bluetooth-dongle, udev bug or bluetooth bug?
                touchKeyDevList = sysSnapshot.udev.query_devices([
                            lambda x: x.dev["SUBSYSTEM"] == "input",
                            lambda x: x.dev.get("NAME", "") == "WH-1000XM3 (AVRCP)",
                        ])
                if len(touchKeyDevList) == 0:
                    raise self.ProbeFailed()
                if len(touchKeyDevList) > 1:        # we only supports one headset if this udev bug or bluetooth bug exists
                    raise self.ProbeFailed()
                touchKeyDev = touchKeyDevList[0]

            # create online object
            super().__init__(sysSnapshot, vendorPlugin, componentInfo,
                             None,               # serial
                             btDev.mac_address,  # id
                             None,               # offlineReason
                             None)               # saveInfo
            self.__touchKeyDev = touchKeyDev

            # use
            sysSnapshot.udev.use_device(touchKeyDev)
        else:
            # create offline object
            super().__init__(sysSnapshot, vendorPlugin, componentInfo,
                             None,                                # serial
                             btDev.mac_address,                   # id
                             OfflineReason.REMOVED,               # offlineReason
                             None)                                # saveInfo

        # use
        sysSnapshot.bluetooth.use_device(btDev)

    def get_mac_address(self):
        return self.get_id()

    def get_touch_key_udev_device(self):
        return self.__touchKeyDev

    def __getattr__(self, name):
        if name == "get_touch_key_udev_device" and not self.is_online():
            # ugly, from PEP-562, a string which is same as system error message
            raise AttributeError(f"module {__name__} has no attribute {name}")

        return getattr(self, name)


class SavedComponent(VendorPluginStandardSavedComponent):

    def __init__(self, vendorPlugin, componentInfo, savedComponentData):

        # create object
        super().__init__(vendorPlugin, componentInfo, savedComponentData,
                         OfflineReason.UNKNOWN)         # offlineReason


# FIXME: get profile
