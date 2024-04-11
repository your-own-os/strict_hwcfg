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

        # probe renderer device
        rendererDev = sysSnapshot.udev.query_first_device([
                    lambda x: x.dev["DEVPATH"] == mainDevPath + "/drm/renderD128",
                ])
        if rendererDev is None:
            raise self.ProbeFailed()

        # probe audio device
        audioDev = None
        audioDevTree = None
        if True:
            assert mainDevPath[-2:] == ".0"
            audioDevPath = mainDevPath[:-2] + ".1"
            audioDevTree = sysSnapshot.udev.query_device_tree_by_devpath(audioDevPath)
            audioDev = sysSnapshot.udev.query_first_device_in_devices(audioDevTree, [
                        lambda x: x.dev["DEVPATH"] == audioDevPath + "/sound/card0",
                    ])
            if audioDev is None:
                raise self.ProbeFailed()

        # create object
        super().__init__(sysSnapshot, vendorPlugin, componentInfo,
                         None,         # serial
                         mainDevPath,  # id
                         None,         # offlineReason
                         None)         # saveInfo
        self.__renderDev = rendererDev.dev
        self.__audioDev = audioDev.dev

        # use
        sysSnapshot.udev.use_devices(audioDevTree)
        sysSnapshot.udev.use_devices(mainDevTree)       # we don't use rendererDev since it is in mainDevTree

    def get_renderer_udev_device(self):
        return self.__renderDev

    def get_audio_udev_device(self):
        return self.__audioDev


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

# FIXME
# should add properties:
# AMD Radeon VII, https://www.amd.com/en/products/graphics/amd-radeon-vii
# return {
#     "mem": 16 * 1024 * 1024 * 1024,                # 16GiB
#     "fp64": int(3.46 * 1024),                      # 3.46 TFLOPs
#     "fp32": int(13.8 * 1024),                      # 13.8 TFLOPs
#     "fp16": int(27.7 * 1024),                      # 27.7 TFLOPs
# }
