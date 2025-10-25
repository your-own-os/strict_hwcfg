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


from ...const import OfflineReason
from ...vendor import ComponentImpl


class Component(ComponentImpl):

    def __init__(self, sysSnapshot, vendorImpl, componentInfo, inlineData):
        # probe
        btDev = sysSnapshot.bluetooth.query_first_device([
                    lambda x: x.properties['Name'] == 'BerryMed',           # FIXME: how to differentiate with other berrymed devices?
                ])
        if btDev is None:
            raise self.ProbeFailed()

        if btDev.is_connected:
            # create online object
            super().__init__(sysSnapshot, vendorImpl, componentInfo, inlineData, id=btDev.mac_address)
        else:
            # create offline object
            super().__init__(sysSnapshot, vendorImpl, componentInfo, inlineData, id=btDev.mac_address, offlineReason=OfflineReason.REMOVED)

        # use
        sysSnapshot.bluetooth.use_device(btDev)

    def get_mac_address(self):
        return self.get_id()


class DumbComponent(ComponentImpl):

    def get_mac_address(self):
        return self.get_id()


# FIXME: get profile
