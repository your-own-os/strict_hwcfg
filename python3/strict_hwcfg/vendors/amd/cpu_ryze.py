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


from ...types import DeviceType
from ...machine import Component, ParentManagedDevice


class TheComponent(Component):

    def __init__(self, *kargs):
        model, block, componentType = kargs

        if model == "ryzen-2990wx":
            coreNumber = 32
        else:
            assert False

        devices = []
        for i in range(0, coreNumber):
            d = CpuCore(None, None, None, DeviceType.CPU_CORE)
            d.set_real_id(str(i))
            devices.append(d)

        connectors = []

        super().__init__(*kargs, devices, connectors)

    def _evaluate(self, component_id, is_dumb, default_offline_reason):
        if self.get_model() == "ryzen-2990wx":
            coreNumber = 32
        else:
            assert False

        self._myDevices = []
        for i in range(0, coreNumber):
            d = CpuCore(None, None, None, DeviceType.CPU_CORE)
            d.set_real_id(str(i))
            self._myDevices.append(d)

        if is_dumb:
            for d in self._myDevices:
                d.set_real_dumb()
            return (component_id, self._myDevices, True, None)      # dumb

        sysSnapshot = self._getMachine()._sysSnapshot
        for d in self._myDevices:
            dev = sysSnapshot.use_first_udev_device([
                    lambda x: x.udevDev["DEVPATH"] == '/devices/system/cpu/cpu%s' % (d._idFromParent),
                ])
            if dev is not None:
                d.set_real_offline_reason(None)
                d._udevDev = dev.udevDev

        return (None, self._myDevices, False, None)                 # online

    def get_udev_device_for_cpu_core(self, i):
        return self._myDevices[i].get_udev_device()


class CpuCore(ParentManagedDevice):

    def __init__(self, *kargs):
        super().__init__(*kargs)
        self._udevDev = None

    def get_udev_device(self):
        return self._udevDev
