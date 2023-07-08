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
import json


class SeatConfig:

    def __init__(self):

    def get_seat_names(self):
        # we use seat order in config
        return self.cfgDict.keys()

    def get_seat_config(self, seat_name):
        return self.cfgDict[seat_name]

    def _check(self):


class SeatHandy:

    @staticmethod
    def readSeatCfg():
        cfgFile = "/etc/seat.cfg"

        cfgDict = dict()
        if not os.path.exists(cfgFile):
            cfgDict["seat-main"] = {
                "default-seat": True,
                "peripheral-interface-wildcards": [
                    "*",
                ],
                "peripheral-device-wildcards": [
                    "*",
                ],
            }
        else:
            with open(cfgFile) as f:
                cfgDict = json.load(f)

        # FIXME: should check and raise ConfigError
        pass

        return cfgDict

    @staticmethod
    def generateUdevRules(cfgDict):
        pass

