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
from gi.repository import Gio
from .common import SeatHandy

class Seat:

    def __init__(self, name):
        self._name = name

    @property
    def name(self):
        return self._name

    def get_monitor_layout(self):
        pass

    def get_peripheral_interfaces(self):
        pass

    def get_peripheral_devices(self):
        pass

    def match_config(self):
        # FIXME
        cfgDict = SeatHandy.readSeatCfg()
        return []


def get_current_seat_name():
    obj = Gio.DBusProxy.new_for_bus_sync(Gio.BusType.SYSTEM,
                                         Gio.DBusProxyFlags.NONE,
                                         None,
                                         "org.freedesktop.login1",            # bus_name
                                         "/org/freedesktop/login1",           # object_path
                                         "org.freedesktop.login1.Manager")    # interface_name
    session = obj.GetSessionByPID("o", os.pid())

    obj = Gio.DBusProxy.new_for_bus_sync(Gio.BusType.SYSTEM,
                                         Gio.DBusProxyFlags.NONE,
                                         None,
                                         "org.freedesktop.login1",            # bus_name
                                         session,                             # object_path
                                         'org.freedesktop.DBus.Properties')   # interface_name
    seatName = obj.Get('(so)', 'org.freedesktop.login1', 'Seat')[0]

    return seatName


def get_all_seats():
    obj = Gio.DBusProxy.new_for_bus_sync(Gio.BusType.SYSTEM,
                                         Gio.DBusProxyFlags.NONE,
                                         None,
                                         "org.freedesktop.login1",            # bus_name
                                         "/org/freedesktop/login1",           # object_path
                                         "org.freedesktop.login1.Manager")    # interface_name
    ret = obj.ListSeats()                                                     # return type "a(so)"
    return [Seat(x[0]) for x in ret]


def get_seat(seat_name):
    # FIXME: should check that seat_name is valid?
    return Seat(seat_name)
