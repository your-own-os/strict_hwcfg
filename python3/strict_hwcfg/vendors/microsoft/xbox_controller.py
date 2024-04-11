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


import re
from ...util import Util
from ...types import OfflineReason
from ...vendor_plugin_standard import VendorPluginStandardComponent
from ...vendor_plugin_standard import VendorPluginStandardSavedComponent


class Component(VendorPluginStandardComponent):

    def __init__(self, sysSnapshot, vendorPlugin, componentInfo):
        # probe
        usbDevice = sysSnapshot.udev.query_first_device([
                    lambda x: x.dev['SUBSYSTEM'] == 'usb',
                    lambda x: x.dev.get('ID_MODEL', '') == 'XBOX_ACC',
                ])
        if usbDevice is None:
            raise self.ProbeFailed()
        assert Util.sysDevPathGetMain("usb-device", usbDevice.dev["DEVPATH"]) == usbDevice.dev["DEVPATH"]
        mainDevTree = sysSnapshot.udev.query_device_tree_by_dev(usbDevice)

        # probe
        inputDev = sysSnapshot.udev.query_first_device_in_devices(mainDevTree, [
                        lambda x: re.fullmatch(".*/input[0-9]+$", x.dev["DEVPATH"]),
                    ])
        eventDev = sysSnapshot.udev.query_first_device_in_devices(mainDevTree, [
                        lambda x: re.fullmatch(".*/event[0-9]+$", x.dev["DEVPATH"]),
                    ])

        # create online object
        if inputDev is not None and eventDev is not None:
            super().__init__(sysSnapshot, vendorPlugin, componentInfo,
                             None,                      # serial
                             usbDevice.dev["DEVPATH"],  # componentId
                             None,                      # offlineReason
                             None)                      # componentSaveInfo
            self.__udevUsbDev = usbDevice.dev
            self.__udevInputDev = inputDev.dev
            self.__udevEventDev = eventDev.dev

            # use
            sysSnapshot.udev.use_devices(mainDevTree)
            return

        # create offline object
        if inputDev is None and eventDev is None:
            super().__init__(sysSnapshot, vendorPlugin, componentInfo,
                             None,                      # serial
                             usbDevice.dev["DEVPATH"],  # componentId
                             OfflineReason.REMOVED,     # offlineReason
                             None)                      # componentSaveInfo

            self.__udevUsbDev = usbDevice.dev
            self.__udevInputDev = None
            self.__udevEventDev = None

            # use
            sysSnapshot.udev.use_devices(mainDevTree)
            return

        # error
        assert False

    def get_udev_usb_dongle_device(self):
        return self._udevUsbDev

    def get_udev_input_device(self):
        return self.__udevInputDev

    def get_udev_event_device(self):
        return self.__udevEventDev


class SavedComponent(VendorPluginStandardSavedComponent):

    def __init__(self, vendorPlugin, componentInfo, savedComponentData):

        # create object
        super().__init__(vendorPlugin, componentInfo, savedComponentData,
                         OfflineReason.UNKNOWN)         # offlineReason
