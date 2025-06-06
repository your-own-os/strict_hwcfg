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
from ...types import DeviceType
from ...handy import Handy
from ...vendor_plugin_standard import VendorPluginStandardComponent
from ...vendor_plugin_standard import VendorPluginStandardComponentDevice


class Component(VendorPluginStandardComponent):

    def __init__(self, sysSnapshot, vendorPlugin, componentInfo):
        # probe
        udevDevice = sysSnapshot.udev.query_first_device([
                    lambda x: x.dev.get("ID_MODEL", "") == 'X399 Professional Gaming',
                ])
        if udevDevice is None:
            raise self.ProbeFailed()

        # create object
        super().__init__(sysSnapshot, vendorPlugin, componentInfo,
                         None,         # serial
                         "0",          # id
                         None,         # offlineReason
                         None)         # saveInfo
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


class PowerSwitch(VendorPluginStandardComponentDevice):

    def __init__(self, sysSnapshot, vendorPlugin, component, componentDeviceInfo):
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

        # create object
        super().__init__(sysSnapshot, vendorPlugin, component, componentDeviceInfo,
                         component.get_id(),                                                # deviceId (same as componentId for this class)
                         None)                                                              # offlineReason
        self._udevInputDev = inputDev.dev
        self._udevEventDev = eventDev.dev
        self._udevWaktupDev = wakeupDev.dev

        # use
        sysSnapshot.udev.use_devices(sysSnapshot.udev.query_devices([lambda x: "LNXPWRBN" in x.dev["DEVPATH"]]))

    def get_udev_input_device(self):
        return self.__udevInputDev

    def get_udev_event_device(self):
        return self.__udevEventDev

    def get_udev_wakeup_device(self):
        return self.__udevWakeupDev


class UsbHostController(VendorPluginStandardComponentDevice):

    def __init__(self, sysSnapshot, vendorPlugin, component, componentDeviceInfo):
        assert component.get_offline_reason() is None

        if DeviceType(componentDeviceInfo["device_type"]) == DeviceType.USB_HOST_CONTROLLER_3_1:
            usbVer = "3.1"
        elif DeviceType(componentDeviceInfo["device_type"]) == DeviceType.USB_HOST_CONTROLLER_3_0:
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

        # create object
        super().__init__(sysSnapshot, vendorPlugin, component, componentDeviceInfo,
                         udevDevice.dev['DEVPATH'],                                         # deviceId
                         None)                                                              # offlineReason
        self.__udevDev = udevDevice.dev

        # use
        sysSnapshot.udev.use_device(udevDevice)

    def get_udev_device(self):
        return self.__udevDev
