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
from ...vendor_plugin_standard import VendorPluginStandardComponent, VendorPluginStandardDevice


class TheComponent(VendorPluginStandardComponent):

    def __init__(self, model, block, componentType, sysSnapshot, privateData):
        # probe
        if model == "ryzen-2990wx":
            c = sysSnapshot.cpu.get_core_by_index(0)
            if 'AMD Ryzen Threadripper 2990WX 32-Core Processor' not in c.properties['model name']:
                raise self.ProbeFailed()
            coreNumber = 64
        else:
            assert False
        for i in range(0, coreNumber):
            sysSnapshot.cpu.use_core_by_index(i)

        # create object
        super().__init__(model, block, None, componentType,
                         sysSnapshot,
                         None,          # runId
                         None,          # saveId
                         privateData)

        # add devices
        for i in range(0, coreNumber):
            self._addDevice(CpuCore(None, None, DeviceType.CPU_CORE, sysSnapshot, None))

    def get_cpu_core(self, i):
        return self.get_devices()[i]


class CpuCore(VendorPluginStandardDevice):

    def __init__(self, model, block, deviceType, sysSnapshot, componentRunId):
        # probe
        udevDevice = sysSnapshot.udev.use_first_device([
                        lambda x: x.dev["DEVPATH"] == '/devices/system/cpu/cpu%s' % (device_id),
                    ])
        if udevDevice is None:
            raise self.ProbeFailed()

        # create object
        super().__init__(model, block, None, deviceType, sysSnapshot, componentRunId)
        self.__udevDev = udevDevice.dev

    def get_udev_device(self):
        return self.__udevDev
