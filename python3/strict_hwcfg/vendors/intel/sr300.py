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
from ...types import OfflineReason
from ...handy import Handy
from ...vendor_plugin_standard import VendorPluginStandardComponent
from ...vendor_plugin_standard import VendorPluginStandardSavedComponent


class Component(VendorPluginStandardComponent):

    def __init__(self, sysSnapshot, vendorPlugin, componentInfo):
        # probe
        udevDevice = sysSnapshot.udev.query_first_device([
                    lambda x: x.dev.get("DEVTYPE", "") == 'usb_device',
                    lambda x: x.dev.get("ID_MODEL_FROM_DATABASE", "") == 'RealSense SR300',
                ])
        if udevDevice is None:
            raise self.ProbeFailed()
        assert Util.sysDevPathGetMain("usb-device", udevDevice.dev["DEVPATH"]) == udevDevice.dev["DEVPATH"]

        # create object
        super().__init__(sysSnapshot, vendorPlugin, componentInfo,
                         udevDevice.dev["ID_SERIAL_SHORT"],         # serial
                         udevDevice.dev["DEVPATH"],                 # componentId
                         None,                                      # offlineReason
                         udevDevice.dev["ID_SERIAL_SHORT"])         # componentSaveInfo
        self.__cameraDev = Handy.componentGetDeviceByType(self, DeviceType.CAMERA)
        self.__sensorDev = Handy.componentGetDeviceByType(self, DeviceType.TREE_DIMENSION_SENSOR)
        self.__microphoneDev = Handy.componentGetDeviceByType(self, DeviceType.MICROPHONE)

        # use
        sysSnapshot.udev.use_devices(sysSnapshot.udev.query_device_tree_by_dev(udevDevice))

    def get_camera_device(self):
        return self.__cameraDev

    def get_3d_sensor_device(self):
        return self.__sensorDev

    def get_microphone_device(self):
        return self.__microphoneDev


class SavedComponent(VendorPluginStandardSavedComponent):

    def __init__(self, vendorPlugin, componentInfo, savedComponentData):

        # create object
        super().__init__(vendorPlugin, componentInfo, savedComponentData,
                         OfflineReason.UNKNOWN)         # offlineReason
