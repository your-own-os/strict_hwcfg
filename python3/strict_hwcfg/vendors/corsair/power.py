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
from ...types import DeviceType
from ...handy import Handy
from ...vendor_plugin_standard import VendorPluginStandardComponent, VendorPluginStandardDevice


class TheComponent(VendorPluginStandardComponent):

    def __init__(self, model, block, componentType, sysSnapshot, privateData):
        # probe
        udevDevice = sysSnapshot.udev.query_first_device([
                    lambda x: x.dev.get("ID_VENDOR_FROM_DATABASE", "") == 'Corsair',
                    lambda x: x.dev.get("ID_MODEL_FROM_DATABASE", "") == 'HX1200i Power Supply',
                ])
        if udevDevice is None:
            raise self.ProbeFailed()
        assert Util.sysDevPathGetMain("usb-device", udevDevice.dev["DEVPATH"]) == udevDevice.dev["DEVPATH"]
        sysSnapshot.udev.use_device_tree(udevDevice)

        # create object
        super().__init__(model, block, None, componentType,
                         sysSnapshot,
                         None,          # runId
                         None,          # saveId
                         privateData)

        # get devices
        self.__hwmonDev = Handy.componentGetDeviceByType(self, DeviceType.HWMON)

    def get_hwmon_device(self):
        return self.__hwmonDev


class HwmonDevice(VendorPluginStandardDevice):

    def __init__(self, model, block, deviceType, sysSnapshot, componentRunId):
        # probe
        udevDevice = sysSnapshot.udev.use_first_device_in_device_tree_by_devpath(componentRunId, [
                    lambda x: x.dev['SUBSYSTEM'] == 'hwmon',
                ])
        if udevDevice is None:
            raise self.ProbeFailed()

        # create object
        super().__init__(model, block, None, deviceType, sysSnapshot, componentRunId)
        self.__udevDev = udevDevice.dev

    def get_udev_device(self):
        return self.__udevDev
