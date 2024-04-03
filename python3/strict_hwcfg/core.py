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


from .util import Util, MachineIdFile
from .types import MachineType
from .errors import ConfigError
from .handy import MachineInfoFile, ComponentDeviceConnectorPropertiesFile
from .snapshot import SysSnapshot
from .vendor import Vendor, VendorPluginUnknown, VendorUtil


def get_all_vendors():
    ret = []
    for vendorPlugin in VendorUtil.getVendorPlugins():
        ret.append(Vendor(vendorPlugin))
    return ret


def get_vendor(vendor_id):
    return Vendor(VendorUtil.getVendorPlugin(vendor_id))


def generate_machine_id():
    return Util.generateMachineId()


def init_machine_branded(vendor, model, block, serial, machine_id):
    assert vendor in VendorUtil.getVendorNames()
    assert model is not None

    MachineInfoFile.saveMachineInfo({
        "HARDWARE_VENDOR": vendor,
        "HARDWARE_MODEL": model,
        "CHASSIS": None,
    })
    MachineIdFile.saveMachineId(machine_id)


def init_machine_assembled(machine_type, machine_id):
    assert isinstance(machine_type, MachineType)

    MachineInfoFile.saveMachineInfo({
        "HARDWARE_VENDOR": None,
        "HARDWARE_MODEL": None,
    })
    MachineInfoFile.saveChassisType(machine_type)
    MachineIdFile.saveMachineId(machine_id)


def probe_machine():
    machineInfoDict = MachineInfoFile.getMachineInfo()
    sysSnapshot = SysSnapshot()

    # get machine object
    mObj = None
    if True:
        # use vendor and model in /etc/machine-info (which is a part of systemd-hostnamed)
        vendor = machineInfoDict.get("HARDWARE_VENDOR", None)
        model = machineInfoDict.get("HARDWARE_MODEL", None)
        if vendor is not None:
            if model is not None:
                mObj = VendorUtil.getVendorPlugin(vendor).probe_machine(sysSnapshot, model, None)
            else:
                raise ConfigError("HARDWARE_VENDOR property is present but HARDWARE_MODEL property is missing in %s" % (MachineInfoFile.PATH))
        else:
            if model is not None:
                raise ConfigError("HARDWARE_MODEL property is present but HARDWARE_VENDOR property is missing in %s" % (MachineInfoFile.PATH))
            else:
                # try every vendor one by one
                for vendorPlugin in VendorUtil.getVendorPlugins():
                    mObj = vendorPlugin.probe_machine(sysSnapshot)
                    if mObj is not None:
                        break
                # fallback to plugin "unknown" if neccessary
                if mObj is None:
                    mObj = VendorPluginUnknown().probe_machine(sysSnapshot)
                    assert mObj is not None

    # supplement saved components
    mObj._addComponents(sysSnapshot.saved.query_components())

    # supplement dumb components
    mObj._addComponents(sysSnapshot.dumb.query_components())

    # supplement by properties file for components, devices and connectors
    ComponentDeviceConnectorPropertiesFile.add_properties_to_components_devices_connectors(mObj)

    # finish initialization
    mObj.make_ready()
    return mObj
