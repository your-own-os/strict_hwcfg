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


from .const import ComponentType
from .vendor import VendorPlugin


class VendorPluginImpl(VendorPlugin):

    def get_id(self):
        return "asrock"

    def get_name(self):
        return "ASRock"

    def get_all_products(self):
        return []

    def machine_detect(self):
        return None

    def machine_get_type(self, model, block):
        return None

    def machine_get_spec(self, model, block):
        assert False

    def component_detect(self, dev_path):
        assert False

    def component_get_type(self, model, block):
        if model == "x399-professional-gaming":
            assert block is None
            return ComponentType.MOTHER_BOARD

        assert False

    def component_get_spec(self, model, block):
        if model == "x399-professional-gaming":
            assert block is None
            return {

            }

        assert False
