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
import uuid
import time
import stat
import psutil
import crcmod
import parted
import struct
import pathlib
import tempfile
import subprocess


class Util:

    _dmiDecodeCache = dict()

    @classmethod
    def dmiDecodeWithCache(cls, key):
        if key in cls._dmiDecodeCache:
            return cls._dmiDecodeCache[key]

        ret = subprocess.check_output(["dmidecode", "-s", key], universal_newlines=True)
        cls._dmiDecodeCache[key] = ret
        return ret

    _getMachineInfoCache = dict()

    @classmethod
    def getMachineInfoWithCache(cls, key):
        if cls._getMachineInfoCache is not None:
            return cls._getMachineInfoCache.get(key, None)

        cls._getMachineInfoCache = dict()
        if os.path.exists("/etc/machine-info"):
            with open("/etc/machine-info", "r") as f:
                for line in f.read().split("\n"):
                    if line.startswith("#"):
                        continue
                    m = re.fullmatch("(.*?)=(.*)", line)
                    if m is None:
                        continue
                    cls._getMachineInfoCache[m.group(1)] = m.group(2).strip("\"")
        return cls._getMachineInfoCache.get(key, None)
