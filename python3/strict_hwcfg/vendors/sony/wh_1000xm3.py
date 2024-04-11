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


from ...types import DeviceType
from ...types import OfflineReason
from ...handy import Handy
from ...vendor_plugin_standard import VendorPluginStandardComponent
from ...vendor_plugin_standard import VendorPluginStandardComponentDevice
from ...vendor_plugin_standard import VendorPluginStandardSavedComponent


class HeadsetComponent(VendorPluginStandardComponent):

    def __init__(self, sysSnapshot, vendorPlugin, componentInfo):
        # probe
        btDev = sysSnapshot.bluetooth.query_first_device([
                    lambda x: x.properties['Name'] == 'WH-1000XM3',
                ])
        if btDev is None:
            raise self.ProbeFailed()

        # create online/offline object
        if btDev.is_connected:
            super().__init__(sysSnapshot, vendorPlugin, componentInfo,
                            None,               # serial
                            btDev.mac_address,  # id
                            None,               # offlineReason
                            None)               # saveInfo
            self.__touchKeyDev = Handy.componentGetDeviceByType(self, DeviceType.INPUT)
        else:
            super().__init__(sysSnapshot, vendorPlugin, componentInfo,
                            None,                                # serial
                            btDev.mac_address,                   # id
                            OfflineReason.REMOVED,               # offlineReason
                            None)                                # saveInfo
            self.__touchKeyDev = None

        # use
        sysSnapshot.bluetooth.use_device(btDev)

    def get_mac_address(self):
        return self.get_id()

    def get_touch_key_device(self):
        return self.__touchKeyDev


class TouchKeyDevice(VendorPluginStandardComponentDevice):

    def __init__(self, sysSnapshot, componentDeviceInfo, componentId, componentOfflineReason):
        # FIXME
        assert componentOfflineReason is None

        # probe
        udevDevice = sysSnapshot.udev.query_first_device([
                    lambda x: x.dev["SUBSYSTEM"] == "input",
                    lambda x: x.dev.get("NAME", "") == "WH-1000XM3 (AVRCP)",
                    lambda x: x.dev.get("PHYS", "") == componentId,
                ])
        if udevDevice is None:
            raise self.ProbeFailed()

        # create object
        super().__init__(sysSnapshot, componentDeviceInfo,
                         componentId,       # deviceId (same as componentId for this class)
                         None)              # offlineReason
        self.__udevDev = udevDevice.dev

        # use
        sysSnapshot.udev.use_device(udevDevice)

    def get_udev_device(self):
        return self.__udevDev


class SavedComponent(VendorPluginStandardSavedComponent):

    def __init__(self, vendorPlugin, componentInfo, savedComponentData):

        # create object
        super().__init__(vendorPlugin, componentInfo, savedComponentData,
                         OfflineReason.UNKNOWN)         # offlineReason


# FIXME: get profile
