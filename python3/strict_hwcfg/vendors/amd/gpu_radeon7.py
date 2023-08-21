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


class TheComponent(Component):

    def __init__(self, *kargs):
        devices = [
            RenderChip(),
            SoundChip(),
        ]
        connectors = [
            MyConnector(ConnectorType.FEMALE_CONNECTOR_DP_1_4, real_id="DP-1"),
            MyConnector(ConnectorType.FEMALE_CONNECTOR_DP_1_4, real_id="DP-1"),
            MyConnector(ConnectorType.FEMALE_CONNECTOR_DP_1_4, real_id="DP-1"),
            MyConnector(ConnectorType.FEMALE_CONNECTOR_HDMI_2_0, real_id="HDMI-A-1"),
        ]
        super().__init__(*kargs, devices, connectors)

    def _evaluate(self, component_id, location, is_dumb, default_offline_reason):
        if is_dumb:
            return (component_id, location, True, None)                              # dumb

        dev = self._getMachine()._sysSnapshot.get_first_udev_device([
                    lambda x: x.udevDev.get("ID_PCI_CLASS_FROM_DATABASE", "") == 'Display controller',
                    lambda x: x.udevDev.get("ID_MODEL_FROM_DATABASE", "") == 'Vega 20 [Radeon VII]',
                    lambda x: Util.compareAndNoneForAll(x.udevDev["DEVPATH"], component_id),
                ])
        if dev is None:
            return (component_id, location, False, default_offline_reason)           # offline

        component_id = dev.udevDev["DEVPATH"]
        self.__mainDevPath = os.path.dirname(component_id)
        return (component_id, location, False, None)                                 # online

    def _after_devices_connectors_evaluated(self):
        if self.is_dumb() or not self.is_online():
            return
        self._getMachine()._sysSnapshot.use_udev_device_tree_by_devpath(self.__mainDevPath)

    def get_main_devpath(self):
        return self.__mainDevPath

    def get_render_device(self):
        return self._devices[0]

    def get_audio_device(self):
        return self._devices[1]


class RenderChip(Device):

    def __init__(self):
        super().__init__(None, None, None, DeviceType.RENDER_CHIP)

    def _evaluate(self, device_id, location):
        if self._parent.is_dumb():
            return (device_id, location, True, None)                                                    # dumb

        if not self._parent.is_online():
            return (device_id, location, False, OfflineReason.UNKONWN)                                  # parent is offline

        dev = self._getMachine()._sysSnapshot.get_first_udev_device([
                    lambda x: x.udevDev["DEVPATH"] == self._parent.get_id() + "/drm/renderD128",
                ])
        if dev is None:
            return (device_id, location, False, OfflineReason.SUSPENDED_BY_USERSPACE_CONFIG)            # i am offline

        self.__udevDev = dev.udevDev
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
        dev = self._getMachine()._sysSnapshot.get_first_udev_device([
                    lambda x: x.udevDev["DEVPATH"] == self._parent.get_id()[:-2] + ".1/sound/card0",
                ])
        if dev is None:
            return (device_id, location, False, OfflineReason.SUSPENDED_BY_USERSPACE_CONFIG)            # i am offline

        self.__udevDev = dev.udevDev
        return (device_id, location, False, None)                                                       # online

    def get_udev_device(self):
        return self.__udevDev


class MyConnector(Connector):

    def __init__(self, *kargs, real_id=None):
        super().__init__(*kargs)
        self.__realId = real_id

    def _evaluate(self, device_id, location, location, peer_connector_matcher):
        if device_id is None:
            device_id = self.__realId

        if self._parent.is_dumb():
            return (device_id, location, location, None, True, None)                                              # dumb

        if not self._parent.is_online():
            return (device_id, location, location, None, False, OfflineReason.UNKONWN)                            # parent is offline

        dev = self._getMachine()._sysSnapshot.get_first_udev_device([
                    lambda x: x.udevDev["DEVPATH"] == self._parent.get_id() + "/drm/card0/card0-" + device_id,
                ])
        if dev is None:
            return (device_id, location, location, None, False, OfflineReason.SUSPENDED_BY_USERSPACE_CONFIG)      # i am offline

        self.__udevDev = dev.udevDev
        return (device_id, location, location, None, False, None)                                                 # online

    def get_udev_device(self):
        return self.__udevDev
