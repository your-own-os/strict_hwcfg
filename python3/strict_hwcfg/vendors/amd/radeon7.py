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
from ...const import DeviceType, OfflineReason
from ...machine import Component, Device, DumbDevice


class TheComponent(Component):

    def _evaluate(self, componentId, defaultOfflineReason):
        devices = [
            DumbDevice(None, None, None, DeviceType.RENDER_CHIP),
            SoundChip(None, None, None, DeviceType.SOUND_CHIP),
            Connector(None, None, None, DeviceType.FEMALE_CONNECTOR_DP_1_4),
            Connector(None, None, None, DeviceType.FEMALE_CONNECTOR_HDMI_2_0),
            Connector(None, None, None, DeviceType.FEMALE_CONNECTOR_HDMI_2_0),
            Connector(None, None, None, DeviceType.FEMALE_CONNECTOR_HDMI_2_0),
        ]

        sysSnapshot = self.__getMachine()._sysSnapshot
        item = sysSnapshot.getAndUseFirstDevice([
                    lambda x: isinstance(x, sysSnapshot.UdevDevice),
                    lambda x: x.udevDev["ID_MODEL_FROM_DATABASE"] == 'Vega 20 [Radeon VII]',
                    lambda x: Util.compareWithNone(x.udevDev["DEVPATH"], componentId),
                ])
        if item is not None:
            item.used = True
            assert item.udevDev["DEVPATH"].endswith(".0")
            componentId = item.udevDev["DEVPATH"]
            offlineReason = None                            # online
        else:
            offlineReason = defaultOfflineReason            # offline

        devces[1].set_id(componentId + "/drm/card0/card0-DP-1")
        devces[2].set_id(componentId + "/drm/card0/card0-DP-2")
        devces[3].set_id(componentId + "/drm/card0/card0-DP-3")
        devces[4].set_id(componentId + "/drm/card0/card0-HDMI-A-1")

        return (False, devices, componentId, offlineReason)

    def get_render_udev_device(self):
        return self._renderUdevDev

    def get_audio_udev_device(self):
        return self._audioUdevDev


class RenderChip(Device):

    def _evaluate(self, deviceId, defaultOfflineReason):
        assert deviceId is None
        sysSnapshot = self.__getMachine()._sysSnapshot
        item = sysSnapshot.getAndUseFirstDevice([
                    lambda x: isinstance(x, sysSnapshot.UdevDevice),
                    lambda x: x.udevDev["DEVPATH"] == self._parent.get_id()[-2:] + ".0/drm/renderD128",
                ])
        if item is not None:
            assert self._parent.is_online()
            item.used = True
            self._parent._renderUdevDev = item.udevDev
            return (False, None, None)                      # online
        else:
            assert not self._parent.is_online()
            return (False, None, defaultOfflineReason)      # offline


class SoundChip(Device):

    def _evaluate(self, deviceId, defaultOfflineReason):
        assert deviceId is None
        sysSnapshot = self.__getMachine()._sysSnapshot
        item = sysSnapshot.getAndUseFirstDevice([
                    lambda x: isinstance(x, sysSnapshot.UdevDevice),
                    lambda x: x.udevDev["DEVPATH"] == self._parent.get_id()[-2:] + ".1/sound/card0",
                ])
        if item is not None:
            assert self._parent.is_online()
            item.used = True
            self._parent._audioUdevDev = item.udevDev
            return (False, None, None)                      # online
        else:
            assert not self._parent.is_online()
            return (False, None, defaultOfflineReason)      # offline


class Connector(Device):

    def _evaluate(self, deviceId, defaultOfflineReason):
        assert deviceId is not None
        sysSnapshot = self.__getMachine()._sysSnapshot
        item = sysSnapshot.getAndUseFirstDevice([
                    lambda x: isinstance(x, sysSnapshot.UdevDevice),
                    lambda x: x.udevDev["DEVPATH"] == deviceId,
                ])
        if item is not None:
            assert self._parent.is_online()
            item.used = True
            return (False, deviceId, None)                      # online
        else:
            assert not self._parent.is_online()
            return (False, deviceId, defaultOfflineReason)      # offline
