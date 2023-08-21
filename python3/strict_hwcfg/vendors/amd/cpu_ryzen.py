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


from ...types import DeviceType, OfflineReason
from ...machine import Component, Device


class TheComponent(Component):

    def __init__(self, *kargs):
        model = kargs[1]
        if model == "ryzen-2990wx":
            coreNumber = 64
        else:
            assert False

        devices = []
        for i in range(0, coreNumber):
            d = CpuCore(None, None, None, DeviceType.CPU_CORE, real_id=str(i))
            devices.append(d)

        connectors = []

        super().__init__(*kargs, devices, connectors)

    def _evaluate(self, component_id, location, is_dumb, default_offline_reason):
        assert not is_dumb

        for i in range(0, len(self._devices)):
            self._getMachine()._sysSnapshot.use_cpu_core(i)

        return (component_id, location, is_dumb, None)

    def get_cpu_core(self, i):
        return self._devices[i]


class CpuCore(Device):

    def __init__(self, *kargs, real_id=None):
        super().__init__(*kargs)
        self.__realId = real_id
        self.__udevDev = None

    def _evaluate(self, device_id, location):
        if device_id is None:
            device_id = self.__realId

        if self._parent.is_dumb():
            return (device_id, location, True, None)                                                    # dumb

        dev = self._getMachine()._sysSnapshot.use_first_udev_device([
                lambda x: x.udevDev["DEVPATH"] == '/devices/system/cpu/cpu%s' % (device_id),
            ])
        if dev is None:
            return (device_id, location, False, OfflineReason.SUSPENDED_BY_USERSPACE_CONFIG)            # offline

        self.__udevDev = dev.udevDev
        return (device_id, location, False, None)                                                       # online

    def get_udev_device(self):
        return self.__udevDev
