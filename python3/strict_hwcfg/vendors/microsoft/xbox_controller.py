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
import enum
from ...util import Util
from ...types import OfflineReason
from ...vendor_plugin_standard import VendorPluginStandardComponent
from ...vendor_plugin_standard import VendorPluginStandardSavedComponent


class Component(VendorPluginStandardComponent):

    class KeyboardType(enum.Enum):
        MICROSOFT_CHATPAD = "microsoft-chatpad"
        DOBE_TY_538 = "dobe-ty-538"
        DOBE_TY_586 = "dobe-ty-586"

    def __init__(self, sysSnapshot, vendorPlugin, componentInfo):
        # probe USB device
        usbDevice = sysSnapshot.udev.query_first_device([
                    lambda x: x.dev['SUBSYSTEM'] == 'usb',
                    lambda x: x.dev.get('ID_MODEL', '') == 'XBOX_ACC',
                ])
        if usbDevice is not None:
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
                                 usbDevice.dev["DEVPATH"],  # id
                                 None,                      # offlineReason
                                 None)                      # saveInfo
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
                                 usbDevice.dev["DEVPATH"],  # id
                                 OfflineReason.REMOVED,     # offlineReason
                                 None)                      # saveInfo

                self.__udevUsbDev = usbDevice.dev
                self.__udevInputDev = None
                self.__udevEventDev = None

                # use
                sysSnapshot.udev.use_devices(mainDevTree)
                return

            # error
            assert False

        # probe bluetooth device
        btDev = sysSnapshot.bluetooth.query_first_device([
                    lambda x: x.properties['Name'] == 'Xbox Wireless Controller',
                ])
        if btDev is not None:
            hidDevice = sysSnapshot.udev.query_first_device([
                        lambda x: x.dev['SUBSYSTEM'] == 'hid',
                        lambda x: x.dev.get('HID_NAME', '') == 'Xbox Wireless Controller',
                    ])
            if hidDevice is not None:
                mainDevTree = sysSnapshot.udev.query_device_tree_by_dev(hidDevice)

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
                                     hidDevice.dev["DEVPATH"],  # id
                                     None,                      # offlineReason
                                     None)                      # saveInfo
                    self.__udevHidDev = hidDevice.dev
                    self.__udevInputDev = inputDev.dev
                    self.__udevEventDev = eventDev.dev

                    # use
                    sysSnapshot.udev.use_devices(mainDevTree)
                    return

                # create offline object
                if inputDev is None and eventDev is None:
                    super().__init__(sysSnapshot, vendorPlugin, componentInfo,
                                     None,                      # serial
                                     hidDevice.dev["DEVPATH"],  # id
                                     OfflineReason.REMOVED,     # offlineReason
                                     None)                      # saveInfo

                    self.__udevHidDev = hidDevice.dev
                    self.__udevInputDev = None
                    self.__udevEventDev = None

                    # use
                    sysSnapshot.udev.use_devices(mainDevTree)
                    return

                # use
                sysSnapshot.bluetooth.use_device(btDev)

        raise self.ProbeFailed()

    @property
    def widgets(self):
        return self._widgets.keys()

    def get_keymap_sources(self, with_keyboard=True):
        return self._keyMapSources.keys()

    def get_widget_description(self, id):
        return self._widgets[id]

    def get_keymap_source_description(self, id):
        return self._keyMapSources[id]

    def get_connection_type(self):
        if hasattr("__udevUsbDev"):
            return "usb-dongle"
        elif hasattr("__udevHidDev"):
            return "bluetooth"
        else:
            assert False

    def get_udev_usb_dongle_device(self):
        return self.__udevUsbDev

    def get_udev_input_device(self):
        return self.__udevInputDev

    def get_udev_event_device(self):
        return self.__udevEventDev

    def get_keyboard(self):
        return None

    def get_keyboard_udev_usb_dongle_device(self):
        return None

    def get_keyboard_udev_input_device(self):
        return None

    def get_keyboard_udev_event_device(self):
        return None

    _widgets = {
        "left-stick": "Left Stick",
        "right-stick": "Right Stick",
        "d-pad": "Directional Pad",
        "a-button": "A Button",
        "b-button": "B Button",
        "x-button": "X Button",
        "y-button": "Y Button",
        "view-button": "View Button",
        "menu-button": "Menu Button",
        "xbox-button": "Xbox Button",
        "left-bumper": "Left Bumper",
        "right-bumper": "Right Bumper",
        "left-trigger": "Left Trigger",
        "right-trigger": "Right Trigger",
    }

    _keyMapSources = {
        "left-stick-x": "Left Stick X-axis",
        "left-stick-y": "Left Stick Y-axis",
        "left-stick-x-left": "Left Stick X-axis Left",
        "left-stick-x-right": "Left Stick X-axis Right",
        "left-stick-y-up": "Left Stick Y-axis Up",
        "left-stick-y-downs": "Left Stick Y-axis Down",
        "left-stick-click": "Left Stick Click",
        "right-stick-x": "Right Stick X-axis",
        "right-stick-y": "Right Stick Y-axis",
        "right-stick-x-left": "Right Stick X-axis Left",
        "right-stick-x-right": "Right Stick X-axis Right",
        "right-stick-y-up": "Right Stick Y-axis Up",
        "right-stick-y-down": "Right Stick Y-axis Down",
        "right-stick-click": "Right Stick Click",
        # "d-pad-x": "Directional Pad Left/Right",
        # "d-pad-y": "Directional Pad Up/Down",
        "d-pad-left": "Directional Pad Left",
        "d-pad-right": "Directional Pad Right",
        "d-pad-up": "Directional Pad Up",
        "d-pad-down": "Directional Pad Down",
        "a-button": "A Button",
        "b-button": "B Button",
        "x-button": "X Button",
        "y-button": "Y Button",
        "view-button": "View Button",
        "menu-button": "Menu Button",
        "xbox-button": "Xbox Button",
        "left-bumper": "Left Bumper",
        "right-bumper": "Right Bumper",
        "left-trigger": "Left Trigger",
        "right-trigger": "Right Trigger",
    }


class SavedComponent(VendorPluginStandardSavedComponent):

    def __init__(self, vendorPlugin, componentInfo, savedComponentData):

        # create object
        super().__init__(vendorPlugin, componentInfo, savedComponentData,
                         OfflineReason.UNKNOWN)         # offlineReason
