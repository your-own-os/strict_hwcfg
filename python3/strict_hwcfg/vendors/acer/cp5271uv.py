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


from ...vendor import VendorImplComponent, VendorImplDevice


class Component(VendorImplComponent):

    def __init__(self, sysSnapshot, vendorImpl, componentInfo):
        # probe
        dev = sysSnapshot.monitor.query_first_device([
                    lambda x: x.edid.name == componentInfo["model_name"],
                ])
        if dev is None:
            raise self.ProbeFailed()

        # create object
        super().__init__(sysSnapshot, vendorImpl, componentInfo,
                         dev.edid.serial,                                                   # serial
                         dev.connector,                                                     # id
                         None,                                                              # offlineReason
                         dev.edid.serial)                                                   # saveInfo

        # use
        sysSnapshot.monitor.use_device(dev)


class DeviceScreen(VendorImplDevice):

    def __init__(self, sysSnapshot, vendorImpl, component, deviceInfo):
        # create object
        super().__init__(sysSnapshot, vendorImpl, component, deviceInfo,
                         component.get_id(),                                                # deviceId (same as componentId for this class)
                         None)                                                              # offlineReason

        self.__drmName = component.get_id()

    def get_drm_name(self):
        return self.__drmName
