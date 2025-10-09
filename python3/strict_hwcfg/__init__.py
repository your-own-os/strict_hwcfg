#!/usr/bin/python3

# strict_hwcfg - strict harddisks
#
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

"""
strict_hwcfg

@author: Fpemud
@license: GPLv3 License
@contact: fpemud@sina.com
"""


__author__ = "fpemud@sina.com (Fpemud)"
__version__ = "0.0.1"


from .const import MachineType
from .const import ComponentType
from .const import DeviceType
from .const import ConnectorType
from .const import OfflineReason

from .errors import ConfigError
from .errors import CheckError

from .prototypes import Vendor
from .prototypes import Machine
from .prototypes import Component
from .prototypes import Device
from .prototypes import Connector

from .core import get_all_vendors
from .core import get_vendor

from .core import init_machine_branded
from .core import init_machine_assembled
from .core import update_machine
from .core import reset_machine

from .core import probe


__all__ = [
    "MachineType",
    "ComponentType",
    "DeviceType",
    "ConnectorType",
    "OfflineReason",
    "ConfigError",
    "CheckError",
    "Machine",
    "Component",
    "Device",
    "Connector",
    "Vendor",
    "get_all_vendors",
    "get_vendor",
    "init_machine_branded",
    "init_machine_assembled",
    "update_machine",
    "reset_machine",
    "probe",
]
