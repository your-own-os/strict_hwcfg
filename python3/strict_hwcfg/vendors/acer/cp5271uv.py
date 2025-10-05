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
from ...vendor_plugin_standard import VendorPluginStandardComponent
from ...vendor_plugin_standard import VendorPluginStandardSavedComponent


class Component(VendorPluginStandardComponent):

    def __init__(self, sysSnapshot, vendorPlugin, componentInfo):
        # probe
        dev = sysSnapshot.monitor.query_first_device([
                    lambda x: x.edid.name == componentInfo["model_name"],
                ])
        if dev is None:
            raise self.ProbeFailed()

        # create object
        super().__init__(sysSnapshot, vendorPlugin, componentInfo,
                         dev.edid.serial,        # serial
                         dev.connector,          # id
                         None,                   # offlineReason
                         dev.edid.serial)        # saveInfo

        # use
        sysSnapshot.monitor.use_device(dev)

        # modify screen device
        bFound = False
        for d in self.get_devices():
            if d.get_type() == DeviceType.SCREEN:
                assert not bFound
                assert not hasattr(d, "get_drm_name")
                d.get_drm_name = lambda o, v=dev.connector: v
                bFound = True
        assert bFound


class SavedComponent(VendorPluginStandardSavedComponent):

    def __init__(self, vendorPlugin, componentInfo, savedComponentData):

        # create object
        super().__init__(vendorPlugin, componentInfo, savedComponentData,
                         OfflineReason.UNKNOWN)         # offlineReason
