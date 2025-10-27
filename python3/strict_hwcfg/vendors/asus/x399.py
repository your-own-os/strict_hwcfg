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
from ...const import DeviceType
from ...handy import Handy
from ...vendor import ComponentImpl, DeviceImpl


class Component(ComponentImpl):

    def __init__(self, sysSnapshot, vendorImpl, componentInfo, inlineData):
        # probe
        udevDevice = sysSnapshot.udev.query_first_device([
                    lambda x: x.dev.get("ID_MODEL", "") == 'ROG STRIX X399-E GAMING',
                ])
        if udevDevice is None:
            raise self.ProbeFailed()

        # create instance
        super().__init__(sysSnapshot, vendorImpl, componentInfo, inlineData, id="0")
        self.__powerSwitchDev = Handy.componentGetDeviceByType(self, DeviceType.POWER_BUTTON)
        self.__usbHostControllerDev = Handy.componentGetDeviceByType(self, DeviceType.USB_HOST_CONTROLLER_3_1)

        # use
        sysSnapshot.udev.use_device(udevDevice)

    @property
    def power_switch(self):
        return self.__powerSwitchDev

    @property
    def usb_host_controller_usb_3_1(self):
        return self.__usbHostControllerDev


class PowerSwitch(DeviceImpl):

    def __init__(self, sysSnapshot, vendorImpl, component, deviceInfo, inlineData):
        assert vendorImpl is None and deviceInfo is None
        assert component.get_offline_reason() is None

        # probe
        inputDev = sysSnapshot.udev.query_first_device([
                        lambda x: x.dev["SUBSYSTEM"] == 'input',
                        lambda x: "LNXPWRBN" in x.dev["DEVPATH"],
                        lambda x: "input" in os.path.basename(x.dev["DEVPATH"]),
                    ])
        if inputDev is None:
            raise self.ProbeFailed()

        # probe
        eventDev = sysSnapshot.udev.query_first_device([
                    lambda x: x.dev["SUBSYSTEM"] == 'input',
                    lambda x: "LNXPWRBN" in x.dev["DEVPATH"],
                    lambda x: "event" in os.path.basename(x.dev["DEVPATH"]),
                ])
        if eventDev is None:
            raise self.ProbeFailed()

        # probe
        wakeupDev = sysSnapshot.udev.query_first_device([
                    lambda x: x.dev["SUBSYSTEM"] == 'wakeup',
                    lambda x: "LNXPWRBN" in x.dev["DEVPATH"],
                ])
        if wakeupDev is None:
            raise self.ProbeFailed()

        # create instance
        super().__init__(sysSnapshot, vendorImpl, component, deviceInfo, inlineData, id=component.get_id())
        self.__udevInputDev = inputDev.dev
        self.__udevEventDev = eventDev.dev
        self.__udevWakeupDev = wakeupDev.dev

        # use
        sysSnapshot.udev.use_devices(sysSnapshot.udev.query_devices([lambda x: "LNXPWRBN" in x.dev["DEVPATH"]]))

    def get_udev_input_device(self):
        return self.__udevInputDev

    def get_udev_event_device(self):
        return self.__udevEventDev

    def get_udev_wakeup_device(self):
        return self.__udevWakeupDev


class UsbHostController(DeviceImpl):

    def __init__(self, sysSnapshot, vendorImpl, component, deviceInfo, inlineData):
        assert vendorImpl is None and deviceInfo is None
        assert component.get_offline_reason() is None

        if DeviceType(inlineData["device_type"]) == DeviceType.USB_HOST_CONTROLLER_3_1:
            usbVer = "3.1"
        elif DeviceType(inlineData["device_type"]) == DeviceType.USB_HOST_CONTROLLER_3_0:
            usbVer = "3.0"
        else:
            assert False

        # probe
        udevDevice = sysSnapshot.udev.query_first_device([
                        lambda x: x.dev.get("ID_PCI_SUBCLASS_FROM_DATABASE", "") == 'USB controller',
                        lambda x: usbVer in x.dev.get("ID_MODEL_FROM_DATABASE", ""),
                    ])
        if udevDevice is None:
            raise self.ProbeFailed()

        # create instance
        super().__init__(sysSnapshot, vendorImpl, component, deviceInfo, inlineData, id=udevDevice.dev['DEVPATH'])
        self.__udevDev = udevDevice.dev

        # use
        sysSnapshot.udev.use_device(udevDevice)

    def get_udev_device(self):
        return self.__udevDev
