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
from ...vendor import VendorImplComponent


class Component(VendorImplComponent):

    def __init__(self, sysSnapshot, vendorImpl, componentInfo):
        # probe
        dev = sysSnapshot.printer.query_first_device([
                    lambda x: "G5080 series" in x.make_and_model,
                ])
        if dev is None:
            raise self.ProbeFailed()

        # try to find sn
        sn = None
        if False:
            # FIXME
            m = re.search(r"\?uuid=(.\S+)", dev.url)
            if m is not None:
                sn = m.group(1)

        # create object
        super().__init__(sysSnapshot, vendorImpl, componentInfo,
                         sn,                     # serial
                         dev.name,               # id
                         None,                   # offlineReason, FIXME: this component can be offline, cups records offline printer
                         None)                   # saveInfo

        # use
        sysSnapshot.printer.use_device(dev)
