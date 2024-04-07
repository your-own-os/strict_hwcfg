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
from ...vendor_plugin_standard import VendorPluginStandardComponent
from ...vendor_plugin_standard import VendorPluginStandardComponentDevice


class Component(VendorPluginStandardComponent):

    def __init__(self, sysSnapshot, vendorPlugin, componentInfo):
        if componentInfo["model"] == "hx1200i":
            model = 'HX1200i Power Supply'
        else:
            assert False

        # probe
        udevDevice = sysSnapshot.udev.query_first_device([
                    lambda x: x.dev.get("ID_VENDOR_FROM_DATABASE", "") == 'Corsair',
                    lambda x: x.dev.get("ID_MODEL_FROM_DATABASE", "") == model,
                ])
        if udevDevice is None:
            raise self.ProbeFailed()
        assert Util.sysDevPathGetMain("usb-device", udevDevice.dev["DEVPATH"]) == udevDevice.dev["DEVPATH"]
        sysSnapshot.udev.use_device_tree_by_dev(udevDevice)

        # create object
        super().__init__(sysSnapshot, vendorPlugin, componentInfo,
                         None,         # serial
                         "0",          # componentId
                         None)         # componentSaveId
        self.__hwmonDev = Handy.componentGetDeviceByType(self, DeviceType.HWMON)

    def get_hwmon_device(self):
        return self.__hwmonDev


class HwmonDevice(VendorPluginStandardComponentDevice):

    def __init__(self, sysSnapshot, componentDeviceInfo, componentId):
        # probe
        udevDevice = sysSnapshot.udev.use_first_device_in_device_tree_by_devpath(componentId, [
                    lambda x: x.dev['SUBSYSTEM'] == 'hwmon',
                ])
        if udevDevice is None:
            raise self.ProbeFailed()

        # create object
        super().__init__(sysSnapshot, componentDeviceInfo,
                         componentId)       # deviceId (same as componentId for this class)
        self.__udevDev = udevDevice.dev

    def get_udev_device(self):
        return self.__udevDev
