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


import platform
from .handy import MachineInfoFile
from .machine import Machine
from .vendor import VendorPlugin, VendorUtil


class VendorPluginUnknown(VendorPlugin):

    def get_id(self):
        return "unknown"

    def get_name(self):
        return "Unknown"

    def get_all_products(self):
        return []

    def probe_machine(self, sys_snapshot, model=None):
        assert model is None

        mObj = Machine(None,                                # vendor
                       None,                                # model
                       None,                                # serial
                       MachineInfoFile.getChassisType(),    # machineType
                       platform.machine())                  # arch

        # DIY machine have no device and connector of its own, we don't probe for them
        pass

        # DIY machine can have components from all vendors
        for vendorName in VendorUtil.getVendorNames():
            for c in VendorUtil.getVendorPlugin(vendorName).probe_machine_components(sys_snapshot):
                mObj._addComponent(c)

        return mObj

    def probe_machine_components(self, sys_snapshot, model=None, id=None):
        return []

    def probe_machine_devices(self, sys_snapshot, model=None, id=None):
        return []

    def probe_component_devices(self, sys_snapshot, componnet_id, model=None, id=None):
        return []
