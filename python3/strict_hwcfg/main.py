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


import os
import re
import json
import pyudev
import pathlib
from .const import MachineType, Machine, Component, Device
from .common import ConfigError
from .vendor import VendorUtil


"""
self.hwDict example:
{
    "mobo": {
        "vendor": "Asrock",
        "model": "X399 Fatality Professional Gaming",
    },
    "cpu": {
        "vendor": "Intel",
        "model": "i7-4600U",
        "cores": 4,
    },
    "memory: {
        "size": 16,             # in GiB
    },
    "gpu": {


    },
    "worker-gpu": {


    },
    "fan": {
        "only-fan": {
            "model": "Embedded",
            "power": "weak",
        },
    }

}
"""


def get_machine():
    machineInfoDict = MachineInfo.readFromMachineInfo()
    kwargs = dict()

    vendor = None
    vendorPluginObj = None
    model = None
    block = None
    if True:
        # use vendor and model in /etc/machine-info (which is a part of systemd-hostnamed)
        vendor = machineInfoDict.get("HARDWARE_VENDOR", None)
        model = machineInfoDict.get("HARDWARE_MODEL", None)
        if vendor is not None and model is None:
            raise ConfigError("HARDWARE_VENDOR property is present but HARDWARE_MODEL property is missing in /etc/machine-info")
        if vendor is None and model is not None:
            raise ConfigError("HARDWARE_MODEL property is present but HARDWARE_VENDOR property is missing in /etc/machine-info")

        # use machine_detect() to get vendor and model
        for vendorName in VendorUtil.getVendorNames():
            vendorPluginObj = VendorUtil.getVendorModule(vendorName)
            ret = vendorPluginObj.machine_detect()
            if ret is not None:
                vendor = vendorPluginObj.get_id()
                model = ret[0]
                block = ret[1]
                break

    machineName = machineInfoDict.get("PRETTY_HOSTNAME", None)

    machineType = MachineInfo.getChassisTypeFromMachineInfoDict(machineInfoDict)
    if machineType is None:
        if vendorPluginObj is not None:
            machineType = vendorPluginObj.machine_get_type(model, block)

    if machineName is not None:
        kwargs["name"] = machineName
    if machineType is not None:
        kwargs["machineType"] = machineType

    if vendor is not None:
        if vendorPluginObj is None:
            vendorPluginObj = VendorUtil.getVendorModule(vendor)
        return vendorPluginObj.machine_get(model=model, block=block, **kwargs)
    else:
        return Machine(**kwargs)
