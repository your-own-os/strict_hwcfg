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


import re
from ...types import DeviceType
from ...machine import Device
from ...vendor_plugin_standard import VendorPluginStandardComponent


class Component(VendorPluginStandardComponent):

    def __init__(self, sysSnapshot, vendorPlugin, componentInfo):
        # probe, can not use udev devices here because they lack model information
        if componentInfo["model"] == "ryzen-2990wx":
            c = sysSnapshot.cpu.query_core_by_index(0)
            if c is None or 'AMD Ryzen Threadripper 2990WX 32-Core Processor' not in c.properties['model name']:
                raise self.ProbeFailed()
            coreNumber = 64
        else:
            assert False

        # create object
        super().__init__(sysSnapshot, vendorPlugin, componentInfo,
                         None,         # serial
                         "0",          # componentId
                         None)         # componentSaveId

        # add devices programatically
        for i in range(0, coreNumber):
            self._addDevice(CpuCore(sysSnapshot, i))

        # final check
        assert len(sysSnapshot.query_cores()) == 0
        assert len(sysSnapshot.udev.query_devices([lambda x: re.fullmatch('/devices/system/cpu/cpu[0-9]+', x.dev["DEVPATH"])])) == 0

    def get_cpu_core(self, i):
        return self.get_devices()[i]


class CpuCore(Device):

    ProbeFailed = Component.ProbeFailed

    def __init__(self, sysSnapshot, coreId):
        # probe
        cpuCore = sysSnapshot.cpu.query_core_by_index(coreId)
        if cpuCore is None:
            raise self.ProbeFailed()

        udevDevice = sysSnapshot.udev.query_first_device([
                        lambda x: x.dev["DEVPATH"] == '/devices/system/cpu/cpu%d' % (coreId),
                    ])
        if udevDevice is None:
            raise self.ProbeFailed()

        # create object
        super().__init__(None,                  # vendor
                         None,                  # model
                         DeviceType.CPU_CORE,   # deviceType
                         str(coreId),           # id
                         None)                  # offlineReason
        self.__udevDev = udevDevice.dev

        # use
        sysSnapshot.cpu.use_core(cpuCore)
        sysSnapshot.udev.use_device(udevDevice)

    def get_udev_device(self):
        return self.__udevDev
