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
from ...vendor_plugin_standard import VendorPluginStandardComponent
from ...vendor_plugin_standard import VendorPluginStandardComponentDevice
from ...vendor_plugin_standard import VendorPluginStandardComponentConnector


class Component(VendorPluginStandardComponent):

    def __init__(self, sysSnapshot, vendorPlugin, componentInfo):
        # probe
        udevDevice = sysSnapshot.udev.query_first_device([
                        lambda x: x.dev.get("ID_PCI_CLASS_FROM_DATABASE", "") == 'Display controller',
                        lambda x: x.dev.get('ID_MODEL_FROM_DATABASE', '') == 'Vega 20 [Radeon VII]',
                    ])
        if udevDevice is None:
            raise self.ProbeFailed()
        mainDevPath = os.path.dirname(udevDevice.dev["DEVPATH"])
        mainDevTree = sysSnapshot.udev.query_device_tree_by_devpath(mainDevPath)

        # create object
        super().__init__(sysSnapshot, vendorPlugin, componentInfo,
                         None,         # serial
                         mainDevPath,  # componentId
                         None,         # offlineReason
                         None)         # componentSaveInfo
        self.__mainDevPath = mainDevPath
        self.__renderDev = None
        self.__soundDev = None

        # use
        sysSnapshot.udev.use_devices(mainDevTree, strict=False)

    def get_main_devpath(self):
        return self.__mainDevPath

    def get_render_device(self):
        return self.__renderDev

    def get_audio_device(self):
        return self.__soundDev


class RenderChip(VendorPluginStandardComponentDevice):

    def __init__(self, sysSnapshot, componentDeviceInfo, componentId, componentOfflineReason):
        assert componentOfflineReason is None

        # probe
        udevDevice = sysSnapshot.udev.query_first_device([
                    lambda x: x.dev["DEVPATH"] == componentId + "/drm/renderD128",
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


class SoundChip(VendorPluginStandardComponentDevice):

    def __init__(self, sysSnapshot, componentDeviceInfo, componentId, componentOfflineReason):
        assert componentId[-2:] == ".0"
        assert componentOfflineReason is None

        mainDevPath = componentId[:-2] + ".1"

        # probe
        udevDevice = sysSnapshot.udev.query_first_device([
                    lambda x: x.dev["DEVPATH"] == mainDevPath + "/sound/card0",
                ])
        if udevDevice is None:
            raise self.ProbeFailed()

        # create object
        super().__init__(sysSnapshot, componentDeviceInfo,
                         componentId,       # deviceId (same as componentId for this class)
                         None)              # offlineReason
        self.__udevDev = udevDevice.dev

        # use
        sysSnapshot.udev.use_devices(sysSnapshot.udev.query_device_tree_by_devpath(mainDevPath))

    def get_udev_device(self):
        return self.__udevDev


class Connector(VendorPluginStandardComponentConnector):

    def __init__(self, sysSnapshot, componentConnectorInfo, componentId, componentOfflineReason):
        assert componentOfflineReason is None

        connectorId = componentConnectorInfo["id"]

        # probe
        udevDevice = self._getMachine()._sysSnapshot.udev.query_first_device([
                        lambda x: x.dev["DEVPATH"] == componentId + "/drm/card0/card0-" + connectorId,
                    ])
        if udevDevice is None:
            raise self.ProbeFailed()

        # create object
        super().__init__(sysSnapshot, componentConnectorInfo,
                         connectorId,       # connectorId
                         None)              # offlineReason
        self.__udevDev = udevDevice.dev

        # use
        sysSnapshot.udev.use_device(udevDevice)

    def get_udev_device(self):
        return self.__udevDev
