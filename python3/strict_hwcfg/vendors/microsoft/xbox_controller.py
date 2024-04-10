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
from ...vendor_plugin_standard import VendorPluginStandardComponent


class Component(VendorPluginStandardComponent):

    def __init__(self, sysSnapshot, vendorPlugin, componentInfo):
        # probe
        usbDevice = sysSnapshot.udev.query_first_device([
                    lambda x: x.dev['SUBSYSTEM'] == 'usb',
                    lambda x: x.dev.get('ID_MODEL', '') == 'XBOX_ACC',
                ])
        if usbDevice is None:
            print("debug1")
            raise self.ProbeFailed()
        assert Util.sysDevPathGetMain("usb-device", usbDevice.dev["DEVPATH"]) == usbDevice.dev["DEVPATH"]
        print(usbDevice.dev["DEVPATH"])
        mainDevTree = sysSnapshot.udev.query_device_tree_by_dev(usbDevice)
        print("debug1")
        for dev in mainDevTree:
            print(dev.dev["DEVPATH"])
        print("debug1")
        for dev in sysSnapshot.udev.query_devices():
            print(dev.dev["DEVPATH"])

        # probe
        inputDev = sysSnapshot.udev.query_first_device_in_devices(mainDevTree, [
                        lambda x: re.fullmatch(".*/input[0-9]+$", x.dev["DEVPATH"]),
                    ])
        if inputDev is None:
            print("debug2")
            raise self.ProbeFailed()

        # probe
        eventDev = sysSnapshot.udev.query_first_device_in_devices(mainDevTree, [
                        lambda x: re.fullmatch(".*/event[0-9]+$", x.dev["DEVPATH"]),
                    ])
        if eventDev is None:
            print("debug3")
            raise self.ProbeFailed()

        # probe
        wakeupDev = sysSnapshot.udev.query_first_device_in_devices(mainDevTree, [
                    lambda x: x.dev["SUBSYSTEM"] == 'wakeup',
                ])
        if wakeupDev is None:
            print("debug4")
            raise self.ProbeFailed()

        # create object
        super().__init__(sysSnapshot, vendorPlugin, componentInfo,
                         None,                      # serial
                         usbDevice.dev["DEVPATH"],  # componentId
                         None)                      # componentSaveId
        self.__udevUsbDev = usbDevice.dev
        self.__udevInputDev = inputDev.dev
        self.__udevEventDev = eventDev.dev
        self.__udevWakeupDev = wakeupDev.dev

        # use
        sysSnapshot.udev.use_devices(mainDevTree)

    def get_udev_usb_dongle_device(self):
        return self._udevUsbDev

    def get_udev_input_device(self):
        return self.__udevInputDev

    def get_udev_event_device(self):
        return self.__udevEventDev

    def get_udev_wakeup_device(self):
        return self.__udevWakeupDev
