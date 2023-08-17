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
from ...types import DeviceType
from ...machine import Component, ParentManagedDevice


class TheComponent(Component):

    def __init__(self, *kargs):
        devices = [
            RenderChip(None, None, None, DeviceType.RENDER_CHIP),
            SoundChip(None, None, None, DeviceType.SOUND_CHIP),
        ]
        connectors = [
            Connector(None, None, None, DeviceType.FEMALE_CONNECTOR_DP_1_4, my_id="DP-1"),
            Connector(None, None, None, DeviceType.FEMALE_CONNECTOR_DP_1_4, my_id="DP-1"),
            Connector(None, None, None, DeviceType.FEMALE_CONNECTOR_DP_1_4, my_id="DP-1"),
            Connector(None, None, None, DeviceType.FEMALE_CONNECTOR_HDMI_2_0, my_id="HDMI-A-1"),
        ]
        super().__init__(*kargs, devices, connectors)


    def _evaluate(self, component_id, is_dumb, default_offline_reason):
        if is_dumb:
            return (component_id, True, None)                              # dumb

        sysSnapshot = self._getMachine()._sysSnapshot
        dev = sysSnapshot.get_first_udev_device([
                    lambda x: x.udevDev["ID_PCI_CLASS_FROM_DATABASE"] == 'Display controller',
                    lambda x: x.udevDev["ID_MODEL_FROM_DATABASE"] == 'Vega 20 [Radeon VII]',
                    lambda x: Util.compareAndNoneForAll(x.udevDev["DEVPATH"], component_id),
                ])
        if dev is None:
            if component_id is not None:
                self._myDevices[0].set_real_id(self._getDeviceId(component_id, 0))
                self._myDevices[1].set_real_id(self._getDeviceId(component_id, 1))
                self._myDevices[2].set_real_id(self._getDeviceId(component_id, 2))
                self._myDevices[3].set_real_id(self._getDeviceId(component_id, 3))
                self._myDevices[4].set_real_id(self._getDeviceId(component_id, 4))
                self._myDevices[5].set_real_id(self._getDeviceId(component_id, 5))
            return (component_id, self._myDevices, False, default_offline_reason)           # offline

        componentId = dev.udevDev["DEVPATH"]

        while True:
            deviceId = self._getDeviceId(componentId, 0)
            dev = sysSnapshot.get_first_udev_device([
                        lambda x: x.udevDev["DEVPATH"] == deviceId,
                    ])
            if dev is None:
                # render chip is offline
                self._myDevices[0].set_real_id(deviceId)
                break

            self._myDevices[0]._udevDev = dev.udevDev
            self._myDevices[0].set_real_id(deviceId)
            self._myDevices[0].set_real_offline_reason(None)
            break

        while True:
            deviceId = self._getDeviceId(componentId, 1)
            dev = sysSnapshot.get_first_udev_device([
                        lambda x: x.udevDev["DEVPATH"] == componentId[-2:] + ".1/sound/card0",
                    ])
            if dev is None:
                # audio chip is offline
                self._myDevices[1].set_real_id(deviceId)
                break

            self._myDevices[1]._udevDev = dev.udevDev
            self._myDevices[1].set_real_id(deviceId)
            self._myDevices[1].set_real_offline_reason(None)
            break

        for i in range(2, 5):
            deviceId = self._getDeviceId(componentId, i)
            dev = sysSnapshot.get_first_udev_device([
                        lambda x: x.udevDev["DEVPATH"] == deviceId,
                    ])
            if dev is None:
                # connector is offline
                self._myDevices[i].set_real_id(deviceId)
                break

            self._myDevices[i]._udevDev = dev.udevDev
            self._myDevices[1].set_real_id(deviceId)
            self._myDevices[i].set_real_offline_reason(None)
            break

        self._mainDevPath = os.path.dirname(componentId)
        sysSnapshot.use_udev_device_tree_by_devpath(self._mainDevPath)

        return (componentId, self._myDevices, False, None)                                  # online

    def get_main_devpath(self):
        return self._mainDevPath

    def get_render_udev_device(self):
        return self._myDevices[0].get_udev_device()

    def get_audio_udev_device(self):
        return self._myDevices[1].get_udev_device()

    def _getDeviceId(self, componentId, i):
        if i == 0:
            return componentId + "/drm/renderD128"
        elif i == 1:
            assert componentId[-2:] == ".0"
            return componentId[:-2] + ".1/sound/card0"
        elif i == 2:
            return componentId + "/drm/card0/card0-DP-1"
        elif i == 3:
            return componentId + "/drm/card0/card0-DP-2"
        elif i == 4:
            return componentId + "/drm/card0/card0-DP-3"
        elif i == 5:
            return componentId + "/drm/card0/card0-HDMI-A-1"
        else:
            assert False


class RenderChip(Device):

    def __init__(self, *kargs):
        super().__init__(*kargs)
        self._udevDev = None

    def get_udev_device(self):
        return self._udevDev


class SoundChip(Device):

    def __init__(self, *kargs):
        super().__init__(*kargs)
        self._udevDev = None

    def get_udev_device(self):
        return self._udevDev


class Connector(Device):

    def __init__(self, *kargs, my_id=None):
        super().__init__(*kargs)
        self.__realId = "%%I/drm/card0/card0-" + my_id

    def get_udev_device(self):
        return self.__udevDev

    def _evaluate(self, device_id):
        if device_id is None:
            device_id = self.__realId

        if self._parent.is_dumb():
            return (device_id, True, None)                                                    # dumb

        dev = self._getMachine()._sysSnapshot.use_first_udev_device([
                lambda x: x.udevDev["DEVPATH"] == '/devices/system/cpu/cpu%s' % (device_id),
            ])
        if dev is None:
            return (device_id, False, OfflineReason.SUSPENDED_BY_USERSPACE_CONFIG)            # offline

        self.__udevDev = dev.udevDev
        return (device_id, True, None)                                                        # online
