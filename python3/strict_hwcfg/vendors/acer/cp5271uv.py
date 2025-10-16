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


from ...vendor import ComponentImpl, DeviceImpl


class Component(ComponentImpl):

    def __init__(self, sysSnapshot, vendorImpl, componentInfo, inlineData):
        if sysSnapshot is not None:
            # probe
            dev = sysSnapshot.monitor.query_first_device([
                        lambda x: x.edid.name == componentInfo["model_name"],
                    ])
            if dev is None:
                raise self.ProbeFailed()
            # create instance
            super().__init__(sysSnapshot, vendorImpl, componentInfo, inlineData,
                             serial=dev.edid.serial,
                             id=dev.connector,
                             saveInfo={"serial": dev.edid.serial, "connector": dev.connector})
            # use
            sysSnapshot.monitor.use_device(dev)
        else:
            # create dumb instance
            super().__init__(sysSnapshot, vendorImpl, componentInfo, inlineData,
                             serial=inlineData.get("serial", None),
                             id=inlineData["connector"])


class DeviceScreen(DeviceImpl):

    def __init__(self, sysSnapshot, vendorImpl, component, deviceInfo, inlineData):
        super().__init__(sysSnapshot, vendorImpl, component, deviceInfo, inlineData,
                         id=component.get_id())

    def get_drm_name(self):
        return self.parent.get_id()
