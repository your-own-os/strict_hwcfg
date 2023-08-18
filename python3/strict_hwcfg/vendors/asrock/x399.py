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
from ...util import Util
from ...types import DeviceType, ConnectorType, OfflineReason
from ...machine import Component, Device, DumbDevice, DumbConnector


class TheComponent(Component):

    def __init__(self, *kargs):
        devices = [
            PowerSwitch(),
            DumbDevice(None, None, None, DeviceType.RESET_SWITCH),
            DumbDevice(None, None, None, DeviceType.WIFI_CHIP),
            DumbDevice(None, None, None, DeviceType.SOUND_CHIP),
            EthernetController(None, None, None, DeviceType.NETWORK_CONTROLLER, real_id="1"),
            EthernetController(None, None, None, DeviceType.NETWORK_CONTROLLER, real_id="2"),
            EthernetController(None, None, None, DeviceType.NETWORK_CONTROLLER, real_id="3"),
            UsbHostController(None, None, None, DeviceType.USB_HOST_CONTROLLER_3_1),
            UsbHostController(None, None, None, DeviceType.USB_HOST_CONTROLLER_3_0),
            UsbHostController(None, None, None, DeviceType.USB_HOST_CONTROLLER_3_0),
        ]
        connectors = [
            DumbConnector(None, None, None, ConnectorType.FEMALE_CONNECTOR_PCI_3, real_id="1"),
            DumbConnector(None, None, None, ConnectorType.FEMALE_CONNECTOR_PCI_3, real_id="2"),
            DumbConnector(None, None, None, ConnectorType.FEMALE_CONNECTOR_PCI_3, real_id="3"),
            DumbConnector(None, None, None, ConnectorType.FEMALE_CONNECTOR_PCI_3, real_id="4"),
            DumbConnector(None, None, None, ConnectorType.FEMALE_CONNECTOR_PCI_3, real_id="5"),
            DumbConnector(None, None, None, ConnectorType.FEMALE_CONNECTOR_PCI_3, real_id="6"),

            DumbConnector(None, None, None, ConnectorType.FEMALE_CONNECTOR_SATA_3, real_id="1"),
            DumbConnector(None, None, None, ConnectorType.FEMALE_CONNECTOR_SATA_3, real_id="2"),
            DumbConnector(None, None, None, ConnectorType.FEMALE_CONNECTOR_SATA_3, real_id="3"),
            DumbConnector(None, None, None, ConnectorType.FEMALE_CONNECTOR_SATA_3, real_id="4"),
            DumbConnector(None, None, None, ConnectorType.FEMALE_CONNECTOR_SATA_3, real_id="5"),
            DumbConnector(None, None, None, ConnectorType.FEMALE_CONNECTOR_SATA_3, real_id="6"),

            DumbConnector(None, None, None, ConnectorType.ETHERNET_PORT_GE, real_id="1"),
            DumbConnector(None, None, None, ConnectorType.ETHERNET_PORT_GE, real_id="2"),
            DumbConnector(None, None, None, ConnectorType.ETHERNET_PORT_HGE, real_id="3"),

            DumbConnector(None, None, None, ConnectorType.WIFI_ATTENNA),

            DumbConnector(None, None, None, ConnectorType.FEMALE_CONNECTOR_USB_2_0, real_id="keyboard_mouse_1"),
            DumbConnector(None, None, None, ConnectorType.FEMALE_CONNECTOR_USB_2_0, real_id="keyboard_mouse_2"),
        ]
        super().__init__(*kargs, devices, connectors)

    def _evaluate(self, component_id, is_dumb, default_offline_reason):
        if is_dumb:
            return (component_id, True, None)                              # dumb

        sysSnapshot = self._getMachine()._sysSnapshot
        dev = sysSnapshot.get_first_udev_device([
                    lambda x: x.udevDev["ID_PCI_CLASS_FROM_DATABASE"] == 'Display controller',
                    lambda x: x.udevDev["ID_MODEL_FROM_DATABASE"] == 'Vega 20 [Radeon VII]',
                    lambda x: Util.compareAndNoneForAll(x.udevDev["DEVPATH"], component_id),
                ])
        if dev is None:
            return (component_id, False, default_offline_reason)           # offline

        return (component_id, False, None)                                 # online

    def get_power_switch(self):
        return self._devices[0]

    def get_usb_host_controller_usb_3_1(self):
        return self._devices[3]


class PowerSwitch(Device):

    def __init__(self):
        super().__init__(None, None, None, DeviceType.POWER_BUTTON)

    def _evaluate(self, device_id):
        if self._parent.is_dumb():
            return (device_id, True, None)                          # dumb

        if not self._parent.is_online():
            return (device_id, False, OfflineReason.UNKONWN)        # parent is offline

        sysSnapshot = self._getMachine()._sysSnapshot

        dev = sysSnapshot.get_first_udev_device([
                    lambda x: x.udevDev["SUBSYSTEM"] == 'input',
                    lambda x: "LNXPWRBN" in x.udevDev["DEVPATH"],
                    lambda x: "input" in os.path.basename(x.udevDev["DEVPATH"]),
                ])
        if dev is not None:
            self.__udevInputDev = dev.udevDev

        dev = sysSnapshot.get_first_udev_device([
                    lambda x: x.udevDev["SUBSYSTEM"] == 'input',
                    lambda x: "LNXPWRBN" in x.udevDev["DEVPATH"],
                    lambda x: "event" in os.path.basename(x.udevDev["DEVPATH"]),
                ])
        if dev is not None:
            self.__udevEventDev = dev.udevDev

        dev = sysSnapshot.get_first_udev_device([
                    lambda x: x.udevDev["SUBSYSTEM"] == 'wakeup',
                    lambda x: "LNXPWRBN" in x.udevDev["DEVPATH"],
                ])
        if dev is not None:
            self.__udevWakeupDev = dev.udevDev

        sysSnapshot.use_udev_devices([lambda x: "LNXPWRBN" in x.udevDev["DEVPATH"]])

        return (device_id, False, None)                             # i am always online

    def get_udev_input_device(self):
        return self.__udevInputDev

    def get_udev_event_device(self):
        return self.__udevEventDev

    def get_udev_wakeup_device(self):
        return self.__udevWakeupDev


class EthernetController(Device):

    def _evaluate(self, device_id):
        if self._parent.is_dumb():
            return (device_id, True, None)                          # dumb

        if not self._parent.is_online():
            return (device_id, False, OfflineReason.UNKONWN)        # parent is offline

        dev = self._getMachine()._sysSnapshot.use_first_udev_device([
                    lambda x: x.udevDev["ID_PCI_CLASS_FROM_DATABASE"] == 'Network controller',
                    lambda x: usbVer in x.udevDev["ID_MODEL_FROM_DATABASE"],
                    lambda x: Util.compareAndNoneForAll(x.udevDev['DEVPATH'], device_id),
                ])
        if dev is None:
            return (device_id, False, OfflineReason.UNKNOWN)        # i am offline

        device_id = dev.udevDev["DEVPATH"]
        self.__udevDev = dev.udevDev
        return (device_id, False, None)                             # online




class UsbHostController(Device):

    def _evaluate(self, device_id):
        if self._parent.is_dumb():
            return (device_id, True, None)                          # dumb

        if not self._parent.is_online():
            return (device_id, False, OfflineReason.UNKONWN)        # parent is offline

        if self.get_type() == DeviceType.USB_HOST_CONTROLLER_3_1:
            usbVer = "3.1"
        elif self.get_type() == DeviceType.USB_HOST_CONTROLLER_3_0:
            usbVer = "3.0"
        else:
            assert False

        dev = self._getMachine()._sysSnapshot.use_first_udev_device([
                    lambda x: x.udevDev["ID_PCI_SUBCLASS_FROM_DATABASE"] == 'USB controller',
                    lambda x: usbVer in x.udevDev["ID_MODEL_FROM_DATABASE"],
                    lambda x: Util.compareAndNoneForAll(x.udevDev['DEVPATH'], device_id),
                ])
        if dev is None:
            return (device_id, False, OfflineReason.UNKNOWN)        # i am offline

        device_id = dev.udevDev["DEVPATH"]
        self.__udevDev = dev.udevDev
        return (device_id, False, None)                             # online

    def get_udev_device(self):
        return self.__udevDev




P: /devices/pci0000:00/0000:00:01.1/0000:01:00.2/0000:02:04.0/0000:04:00.0
M: 0000:04:00.0
R: 0
U: pci
V: igb
E: DEVPATH=/devices/pci0000:00/0000:00:01.1/0000:01:00.2/0000:02:04.0/0000:04:00.0
E: SUBSYSTEM=pci
E: DRIVER=igb
E: PCI_CLASS=20000
E: PCI_ID=8086:1539
E: PCI_SUBSYS_ID=1849:1539
E: PCI_SLOT_NAME=0000:04:00.0
E: MODALIAS=pci:v00008086d00001539sv00001849sd00001539bc02sc00i00
E: USEC_INITIALIZED=11780026
E: ID_PCI_CLASS_FROM_DATABASE=Network controller
E: ID_PCI_SUBCLASS_FROM_DATABASE=Ethernet controller
E: ID_VENDOR_FROM_DATABASE=Intel Corporation
E: ID_MODEL_FROM_DATABASE=I211 Gigabit Network Connection


P:         /devices/pci0000:00/0000:00:01.1/0000:01:00.2/0000:02:06.0/0000:06:00.0/net/enp6s0
E: DEVPATH=/devices/pci0000:00/0000:00:01.1/0000:01:00.2/0000:02:04.0/0000:04:00.0/net/enp4s0
E: DEVPATH=/devices/pci0000:00/0000:00:01.1/0000:01:00.2/0000:02:00.0/0000:03:00.0/net/enp3s0


E: DEVPATH=/devices/pci0000:00/0000:00:01.1/0000:01:00.2/0000:02:00.0/0000:03:00.0
E: DEVPATH=/devices/pci0000:00/0000:00:01.1/0000:01:00.2/0000:02:06.0/0000:06:00.0
E: DEVPATH=/devices/pci0000:00/0000:00:01.1/0000:01:00.2/0000:02:04.0/0000:04:00.0
E: DEVPATH=/devices/pci0000:00/0000:00:01.1/0000:01:00.2/0000:02:00.0/0000:03:00.0