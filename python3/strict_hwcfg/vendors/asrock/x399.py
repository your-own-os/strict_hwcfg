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


import os
from ...util import Util
from ...types import DeviceType, OfflineReason
from ...handy import Handy
from ...machine import Component, Device, DumbDevice, DumbConnector
from ...vendor_plugin_standard import VendorPluginStandardComponent, VendorPluginStandardDevice


class TheComponent(VendorPluginStandardComponent):

    def __init__(self, model, block, componentType, sysSnapshot, privateData):
        # probe
        udevDevice = sysSnapshot.udev.query_first_device([
                    lambda x: x.dev.get("ID_MODEL", "") == 'X399 Professional Gaming',
                ])
        if udevDevice is None:
            raise self.ProbeFailed()

        # create object
        super().__init__(model, block, None, componentType,
                         sysSnapshot,
                         None,          # runId
                         None,          # saveId
                         privateData)

        # get devices
        self.__powerSwitchDev = Handy.componentGetDeviceByType(self, DeviceType.POWER_BUTTON)
        self.__usbHostControllerDev = Handy.componentGetDeviceByType(self, DeviceType.USB_HOST_CONTROLLER_3_1)

    def get_power_switch(self):
        return self.__powerSwitchDev

    def get_usb_host_controller_usb_3_1(self):
        return self.__usbHostControllerDev


class PowerSwitch(Device):

    def __init__(self):
        super().__init__(None, None, None, DeviceType.POWER_BUTTON)

    def _evaluate(self, device_id, location):
        if self._parent.is_dumb():
            return (device_id, location, True, None)                          # dumb

        if not self._parent.is_online():
            return (device_id, location, False, OfflineReason.UNKNOWN)        # parent is offline

        sysSnapshot = self._getMachine()._sysSnapshot

        dev = sysSnapshot.udev.query_first_device([
                    lambda x: x.dev["SUBSYSTEM"] == 'input',
                    lambda x: "LNXPWRBN" in x.dev["DEVPATH"],
                    lambda x: "input" in os.path.basename(x.dev["DEVPATH"]),
                ])
        if dev is not None:
            self.__udevInputDev = dev.dev

        dev = sysSnapshot.udev.query_first_device([
                    lambda x: x.dev["SUBSYSTEM"] == 'input',
                    lambda x: "LNXPWRBN" in x.dev["DEVPATH"],
                    lambda x: "event" in os.path.basename(x.dev["DEVPATH"]),
                ])
        if dev is not None:
            self.__udevEventDev = dev.dev

        dev = sysSnapshot.udev.query_first_device([
                    lambda x: x.dev["SUBSYSTEM"] == 'wakeup',
                    lambda x: "LNXPWRBN" in x.dev["DEVPATH"],
                ])
        if dev is not None:
            self.__udevWakeupDev = dev.dev

        sysSnapshot.use_udev_devices([lambda x: "LNXPWRBN" in x.dev["DEVPATH"]])

        return (device_id, location, False, None)                             # i am always online

    def get_udev_input_device(self):
        return self.__udevInputDev

    def get_udev_event_device(self):
        return self.__udevEventDev

    def get_udev_wakeup_device(self):
        return self.__udevWakeupDev


class UsbHostController(Device):

    def _evaluate(self, device_id, location):
        if self._parent.is_dumb():
            return (device_id, location, True, None)                          # dumb

        if not self._parent.is_online():
            return (device_id, location, False, OfflineReason.UNKNOWN)        # parent is offline

        if self.get_type() == DeviceType.USB_HOST_CONTROLLER_3_1:
            usbVer = "3.1"
        elif self.get_type() == DeviceType.USB_HOST_CONTROLLER_3_0:
            usbVer = "3.0"
        else:
            assert False

        dev = self._getMachine()._sysSnapshot.use_first_udev_device([
                    lambda x: x.dev.get("ID_PCI_SUBCLASS_FROM_DATABASE", "") == 'USB controller',
                    lambda x: usbVer in x.dev.get("ID_MODEL_FROM_DATABASE", ""),
                    lambda x: Util.compareAndNoneForAll(x.dev['DEVPATH'], device_id),
                ])
        if dev is None:
            return (device_id, location, False, OfflineReason.UNKNOWN)        # i am offline

        device_id = dev.dev["DEVPATH"]
        self.__udevDev = dev.dev
        return (device_id, location, False, None)                             # online

    def get_udev_device(self):
        return self.__udevDev
