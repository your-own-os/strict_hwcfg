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
from ...vendor_plugin_standard import VendorPluginStandardDevice
from ...vendor_plugin_standard import VendorPluginStandardConnector


class TheComponent(VendorPluginStandardComponent):

    def __init__(self, model, block, componentType, sysSnapshot, privateData):
        # probe
        udevDevice = sysSnapshot.udev.use_first_device([
                        lambda x: x.dev.get("ID_PCI_CLASS_FROM_DATABASE", "") == 'Display controller',
                        lambda x: x.dev.get('ID_MODEL_FROM_DATABASE', '') == 'Vega 20 [Radeon VII]',
                    ])
        if udevDevice is None:
            raise self.ProbeFailed()
        mainDevPath = os.path.dirname(udevDevice.dev["DEVPATH"])
        sysSnapshot.udev.use_device_tree_by_devpath(mainDevPath)

        # create object
        super().__init__(model, block, None, componentType,
                         sysSnapshot,
                         mainDevPath,    # runId
                         None,           # saveId
                         privateData)
        if True:
            self.__mainDevPath = mainDevPath
            self.__renderDev = None
            self.__soundDev = None

    def get_main_devpath(self):
        return self.__mainDevPath

    def get_render_device(self):
        return self.__renderDev

    def get_audio_device(self):
        return self.__soundDev


class RenderChip(VendorPluginStandardDevice):

    def __init__(self, model, block, deviceType, sysSnapshot, componentRunId):
        # probe
        udevDevice = sysSnapshot.udev.use_first_device([
                    lambda x: x.dev["DEVPATH"] == componentRunId + "/drm/renderD128",
                ])
        if udevDevice is None:
            raise self.ProbeFailed()

        # create object
        super().__init__(model, block, None, deviceType, sysSnapshot, componentRunId)
        self.__udevDev = udevDevice.dev

    def get_udev_device(self):
        return self.__udevDev


class SoundChip(VendorPluginStandardDevice):

    def __init__(self, model, block, deviceType, sysSnapshot, componentRunId):
        assert componentRunId[-2:] == ".0"

        # probe
        udevDevice = sysSnapshot.udev.use_first_device([
                    lambda x: x.dev["DEVPATH"] == componentRunId[:-2] + ".1/sound/card0",
                ])
        if udevDevice is None:
            raise self.ProbeFailed()

        # create object
        super().__init__(model, block, None, deviceType, sysSnapshot, componentRunId)
        self.__udevDev = udevDevice.dev

    def get_udev_device(self):
        return self.__udevDev


class Connector(VendorPluginStandardConnector):

    def __init__(self, model, block, deviceType, sysSnapshot, componentRunId, connectorId):
        # probe
        udevDevice = self._getMachine()._sysSnapshot.udev.query_first_device([
                        lambda x: x.dev["DEVPATH"] == self._parent.get_id() + "/drm/card0/card0-" + connectorId,
                    ])
        if udevDevice is None:
            raise self.ProbeFailed()

        # create object
        super().__init__(model, block, None, deviceType, sysSnapshot, componentRunId)
        self.__udevDev = udevDevice.dev

    def get_udev_device(self):
        return self.__udevDev
