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
        if self.get_model() == "ryzen-2990wx":
            coreNumber = 32
        else:
            assert False

        sysSnapshot = self.__getMachine()._sysSnapshot

        self._myDevices = []
        for i in range(0, coreNumber):
            d = CpuCore(None, None, None, DeviceType.CPU_CORE)




            d.set_id(str(i))
            self._myDevices.append(d)

        return (False, self._myDevices, None, None)

    def get_udev_device_for_cpu_core(self, i):
        return self._myDevices[i].get_udev_device()


class CpuCore(Device):

    def _evaluate(self, deviceId, defaultOfflineReason):
        assert deviceId is not None
        sysSnapshot = self.__getMachine()._sysSnapshot
        item = sysSnapshot.getAndUseFirstDevice([
                    lambda x: isinstance(x, sysSnapshot.UdevDevice),
                    lambda x: x.udevDev["DEVPATH"] == '/devices/system/cpu/cpu%s' % (deviceId),
                ])
        if item is not None:
            assert self._parent.is_online()
            self._udevDev = item.udevDev
            return (False, deviceId, None)                      # online
        else:
            assert not self._parent.is_online()
            return (False, deviceId, defaultOfflineReason)      # offline

    def get_udev_device(self):
        return self._udevDev
