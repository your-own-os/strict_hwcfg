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


from .const import MachineType
from .errors import ConfigError
from .handy import Handy, SysSnapshot, MachineInfo, ComponentsFile, ComponentDeviceConnectorPropertiesFile
from .machine import Machine
from .vendor import Vendor


def get_all_vendors():
    ret = []
    for vendorModName in Handy.getVendorModuleNames():
        vendorPluginObj = Handy.getVendorModule(vendorModName)
        ret.append(Vendor(vendorPluginObj))
    return ret


def get_vendor(vendor_id):
    return Vendor(Handy.getVendorModule(vendor_id))


def get_machine():
    mObj = Machine(SysSnapshot())

    # get machine object
    machineInfoDict = MachineInfo.readFromMachineInfo()
    vendorPluginObj = None
    if True:
        # use vendor and model in /etc/machine-info (which is a part of systemd-hostnamed)
        vendor = machineInfoDict.get("HARDWARE_VENDOR", None)
        model = machineInfoDict.get("HARDWARE_MODEL", None)
        if vendor is not None:
            if model is not None:
                mObj.set_manufacture_info(vendor, model, None, pre_ready_call=True)
                vendorPluginObj = Handy.getVendorModule(vendor)
            else:
                raise ConfigError("HARDWARE_VENDOR property is present but HARDWARE_MODEL property is missing in /etc/machine-info")
        else:
            if model is not None:
                raise ConfigError("HARDWARE_MODEL property is present but HARDWARE_VENDOR property is missing in /etc/machine-info")
            else:
                # use machine_detect() to get vendor and model
                for vendorName in Handy.getVendorNames():
                    tVendorPluginObj = Handy.getVendorModule(vendorName)
                    ret = tVendorPluginObj.machine_detect()
                    if ret is not None:
                        mObj.set_manufacture_info(ret[0], ret[1], None, via_config_file=False, pre_ready_call=True)
                        mObj.set_serial(ret[2], pre_ready_call=True)
                        vendorPluginObj = tVendorPluginObj
                        break

        if vendorPluginObj is not None:
            vendorPluginObj.fill_machine(mObj, model, None)

    # supplement components and devices
    for vendorName in Handy.getVendorNames():
        vendorPluginObj = Handy.getVendorModule(vendorName)
        vendorPluginObj.supplement_components(mObj)

    # supplement by component and device config file
    ComponentsFile.supplement_components(mObj)

    # supplement by properties file for components, devices and connectors
    ComponentDeviceConnectorPropertiesFile.add_properties_to_components_devices_connectors(mObj)

    # supplement machine_type
    machineType = MachineInfo.getChassisTypeFromMachineInfoDict(machineInfoDict)
    if machineType is None:
        mObj.set_machine_type(machineType, pre_ready_call=True)

    # supplement name
    mObj.set_name(machineInfoDict.get("PRETTY_HOSTNAME", None), pre_ready_call=True)

    # finish initialization
    mObj.set_ready()
    return mObj


def set_machine_manufacture_info(vendor, model, block):
    assert vendor is not None and model is not None
    if vendor is not None:
        assert vendor in Handy.getVendorNames()
        assert model is not None
    else:
        assert model is None
        assert block is None

    MachineInfo.saveToMachineInfo({
        "HARDWARE_VENDOR": vendor,
        "HARDWARE_MODEL": model,
    })


def set_machine_type(machine_type):
    assert isinstance(machine_type, MachineType)

    MachineInfo.saveChassisTypeToConfig(machine_type)
