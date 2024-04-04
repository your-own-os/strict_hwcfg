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
from ...types import DeviceType, ConnectorType, OfflineReason
from ...machine import Component, Device, Connector
from ...vendor_plugin_standard import VendorPluginStandardComponent, VendorPluginStandardDevice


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


class RenderChip(Device):

    def __init__(self):
        super().__init__(None, None, None, DeviceType.RENDER_CHIP)

    def _evaluate(self, device_id, location):
        if self._parent.is_dumb():
            return (device_id, location, True, None)                                                    # dumb

        if not self._parent.is_online():
            return (device_id, location, False, OfflineReason.UNKONWN)                                  # parent is offline

        dev = self._getMachine()._sysSnapshot.udev.query_first_device([
                    lambda x: x.dev["DEVPATH"] == self._parent.get_id() + "/drm/renderD128",
                ])
        if dev is None:
            return (device_id, location, False, OfflineReason.SUSPENDED_BY_USERSPACE_CONFIG)            # i am offline

        self.__udevDev = dev.dev
        return (device_id, location, False, None)                                                       # online

    def get_udev_device(self):
        return self.__udevDev


class SoundChip(Device):

    def __init__(self):
        super().__init__(None, None, None, DeviceType.SOUND_CHIP)

    def _evaluate(self, device_id, location):
        if self._parent.is_dumb():
            return (device_id, location, True, None)                                                    # dumb

        if not self._parent.is_online():
            return (device_id, location, False, OfflineReason.UNKONWN)                                  # parent is offline

        assert self._parent.get_id()[-2:] == ".0"
        dev = self._getMachine()._sysSnapshot.udev.query_first_device([
                    lambda x: x.dev["DEVPATH"] == self._parent.get_id()[:-2] + ".1/sound/card0",
                ])
        if dev is None:
            return (device_id, location, False, OfflineReason.SUSPENDED_BY_USERSPACE_CONFIG)            # i am offline

        self.__udevDev = dev.dev
        return (device_id, location, False, None)                                                       # online

    def get_udev_device(self):
        return self.__udevDev


class MyConnector(Connector):

    def __init__(self, *kargs, real_id=None):
        super().__init__(*kargs)
        self.__realId = real_id

    def _evaluate(self, device_id, location, peer_connector_matcher):
        if device_id is None:
            device_id = self.__realId

        if self._parent.is_dumb():
            return (device_id, location, None, True, None)                                              # dumb

        if not self._parent.is_online():
            return (device_id, location, None, False, OfflineReason.UNKONWN)                            # parent is offline

        dev = self._getMachine()._sysSnapshot.udev.query_first_device([
                    lambda x: x.dev["DEVPATH"] == self._parent.get_id() + "/drm/card0/card0-" + device_id,
                ])
        if dev is None:
            return (device_id, location, None, False, OfflineReason.SUSPENDED_BY_USERSPACE_CONFIG)      # i am offline

        self.__udevDev = dev.dev
        return (device_id, location, None, False, None)                                                 # online

    def get_udev_device(self):
        return self.__udevDev
