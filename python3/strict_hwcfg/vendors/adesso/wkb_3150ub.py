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


from ...util import Util
from ...machine import Component


class TheComponent(Component):

    def _evaluate(self, componentId, defaultOfflineReason):
        devices = [
        ]

        sysSnapshot = self.__getMachine()._sysSnapshot
        item = sysSnapshot.getAndUseFirstDevice([
                    lambda x: isinstance(x, sysSnapshot.UdevDevice),
                    lambda x: x.udevDev["HID_NAME"] == 'MOSART Semi. 2.4G Keyboard Mouse',
                    lambda x: Util.compareAndNoneForAll(x.udevDev["HID_PHYS"], componentId),
                ])
        if item is not None:
            self._udevDev = item.udevDev
            return (False, devices, item.udevDev["HID_PHYS"], None)             # online
        else:
            return (False, devices, componentId, defaultOfflineReason)          # offline

    def get_udev_device(self):
        return self._udevDev





P: /devices/pci0000:40/0000:40:07.1/0000:45:00.3/usb5/5-1/5-1.1/5-1.1.3/5-1.1.3:1.1
M: 5-1.1.3:1.1
R: 1
U: usb
T: usb_interface
V: usbhid
E: DEVPATH=/devices/pci0000:40/0000:40:07.1/0000:45:00.3/usb5/5-1/5-1.1/5-1.1.3/5-1.1.3:1.1
E: SUBSYSTEM=usb
E: DEVTYPE=usb_interface
E: DRIVER=usbhid
E: PRODUCT=62a/4101/105
E: TYPE=0/0/0
E: INTERFACE=3/1/2
E: MODALIAS=usb:v062Ap4101d0105dc00dsc00dp00ic03isc01ip02in01
E: USEC_INITIALIZED=15663112
E: ID_VENDOR_FROM_DATABASE=MosArt Semiconductor Corp.
E: ID_MODEL_FROM_DATABASE=Wireless Keyboard/Mouse
E: ID_SEAT=seat-main
E: TAGS=:seat-main:
E: CURRENT_TAGS=:seat-main:

P: /devices/pci0000:40/0000:40:07.1/0000:45:00.3/usb5/5-1/5-1.1/5-1.1.3/5-1.1.3:1.1/0003:062A:4101.0003
M: 0003:062A:4101.0003
R: 0003
U: hid
V: hid-generic
E: DEVPATH=/devices/pci0000:40/0000:40:07.1/0000:45:00.3/usb5/5-1/5-1.1/5-1.1.3/5-1.1.3:1.1/0003:062A:4101.0003
E: SUBSYSTEM=hid
E: DRIVER=hid-generic
E: HID_ID=0003:0000062A:00004101
E: HID_NAME=MOSART Semi. 2.4G Keyboard Mouse
E: HID_PHYS=usb-0000:45:00.3-1.1.3/input1
E: HID_UNIQ=
E: MODALIAS=hid:b0003g0001v0000062Ap00004101
E: USEC_INITIALIZED=15667027
E: ID_SEAT=seat-main
E: TAGS=:seat-main:
E: CURRENT_TAGS=:seat-main:

P: /devices/pci0000:40/0000:40:07.1/0000:45:00.3/usb5/5-1/5-1.1/5-1.1.3/5-1.1.3:1.1/0003:062A:4101.0003/hidraw/hidraw2
M: hidraw2
R: 2
U: hidraw
D: c 245:2
N: hidraw2
L: 0
E: DEVPATH=/devices/pci0000:40/0000:40:07.1/0000:45:00.3/usb5/5-1/5-1.1/5-1.1.3/5-1.1.3:1.1/0003:062A:4101.0003/hidraw/hidraw2
E: SUBSYSTEM=hidraw
E: DEVNAME=/dev/hidraw2
E: MAJOR=245
E: MINOR=2
E: USEC_INITIALIZED=15672178
E: ID_SEAT=seat-main
E: TAGS=:seat-main:
E: CURRENT_TAGS=:seat-main:

P: /devices/pci0000:40/0000:40:07.1/0000:45:00.3/usb5/5-1/5-1.1/5-1.1.3/5-1.1.3:1.1/0003:062A:4101.0003/input/input10
M: input10
R: 10
U: input
E: DEVPATH=/devices/pci0000:40/0000:40:07.1/0000:45:00.3/usb5/5-1/5-1.1/5-1.1.3/5-1.1.3:1.1/0003:062A:4101.0003/input/input10
E: SUBSYSTEM=input
E: PRODUCT=3/62a/4101/110
E: NAME="MOSART Semi. 2.4G Keyboard Mouse Consumer Control"
E: PHYS="usb-0000:45:00.3-1.1.3/input1"
E: UNIQ=""
E: PROP=0
E: EV=1f
E: KEY=3f000307ff 0 0 483ffff17aff32d bfd4444600000000 1 130ff38b17d000 677bfad9415fed 19ed68000004400 10000002
E: REL=1040
E: ABS=100000000
E: MSC=10
E: MODALIAS=input:b0003v062Ap4101e0110-e0,1,2,3,4,k71,72,73,74,77,78,80,82,83,85,86,87,88,89,8A,8B,8C,8E,90,96,98,9B,9C,9E,9F,A1,A3,A4,A5,A6,A7,A8,A9,AB,AC,AD,AE,B0,B1,B2,B5,B6,CC,CE,CF,D0,D1,D2,D4,D8,D9,DB,DF,E0,E1,E4,E5,E6,E7,E8,E9,EA,EB,F0,F1,F4,100,161,162,166,16A,16E,172,174,176,177,178,179,17A,17B,17C,17D,17F,180,182,183,185,188,189,18C,18D,18E,18F,190,191,192,193,195,197,198,199,19A,19C,1A0,1A1,1A2,1A3,1A4,1A5,1A6,1A7,1A8,1A9,1AA,1AB,1AC,1AD,1AE,1AF,1B0,1B1,1B7,1BA,240,241,242,243,244,245,246,247,248,249,24A,250,251,260,261,262,263,264,265,r6,C,a20,m4,lsfw
E: USEC_INITIALIZED=15669026
E: ID_INPUT=1
E: ID_INPUT_KEY=1
E: ID_BUS=usb
E: ID_MODEL=2.4G_Keyboard_Mouse
E: ID_MODEL_ENC=2.4G\x20Keyboard\x20Mouse
E: ID_MODEL_ID=4101
E: ID_SERIAL=MOSART_Semi._2.4G_Keyboard_Mouse
E: ID_VENDOR=MOSART_Semi.
E: ID_VENDOR_ENC=MOSART\x20Semi.
E: ID_VENDOR_ID=062a
E: ID_REVISION=0105
E: ID_TYPE=hid
E: ID_USB_MODEL=2.4G_Keyboard_Mouse
E: ID_USB_MODEL_ENC=2.4G\x20Keyboard\x20Mouse
E: ID_USB_MODEL_ID=4101
E: ID_USB_SERIAL=MOSART_Semi._2.4G_Keyboard_Mouse
E: ID_USB_VENDOR=MOSART_Semi.
E: ID_USB_VENDOR_ENC=MOSART\x20Semi.
E: ID_USB_VENDOR_ID=062a
E: ID_USB_REVISION=0105
E: ID_USB_TYPE=hid
E: ID_USB_INTERFACES=:030101:030102:
E: ID_USB_INTERFACE_NUM=01
E: ID_USB_DRIVER=usbhid
E: ID_PATH=pci-0000:45:00.3-usb-0:1.1.3:1.1
E: ID_PATH_TAG=pci-0000_45_00_3-usb-0_1_1_3_1_1
E: ID_FOR_SEAT=input-pci-0000_45_00_3-usb-0_1_1_3_1_1
E: ID_SEAT=seat-main
E: TAGS=:seat-main:seat:
E: CURRENT_TAGS=:seat-main:seat:

P: /devices/pci0000:40/0000:40:07.1/0000:45:00.3/usb5/5-1/5-1.1/5-1.1.3/5-1.1.3:1.1/0003:062A:4101.0003/input/input10/event10
M: event10
R: 10
U: input
D: c 13:74
N: input/event10
L: 0
S: input/by-id/usb-MOSART_Semi._2.4G_Keyboard_Mouse-event-if01
S: input/by-path/pci-0000:45:00.3-usb-0:1.1.3:1.1-event
E: DEVPATH=/devices/pci0000:40/0000:40:07.1/0000:45:00.3/usb5/5-1/5-1.1/5-1.1.3/5-1.1.3:1.1/0003:062A:4101.0003/input/input10/event10
E: SUBSYSTEM=input
E: DEVNAME=/dev/input/event10
E: MAJOR=13
E: MINOR=74
E: USEC_INITIALIZED=15779042
E: ID_INPUT=1
E: ID_INPUT_KEY=1
E: ID_BUS=usb
E: ID_MODEL=2.4G_Keyboard_Mouse
E: ID_MODEL_ENC=2.4G\x20Keyboard\x20Mouse
E: ID_MODEL_ID=4101
E: ID_SERIAL=MOSART_Semi._2.4G_Keyboard_Mouse
E: ID_VENDOR=MOSART_Semi.
E: ID_VENDOR_ENC=MOSART\x20Semi.
E: ID_VENDOR_ID=062a
E: ID_REVISION=0105
E: ID_TYPE=hid
E: ID_USB_MODEL=2.4G_Keyboard_Mouse
E: ID_USB_MODEL_ENC=2.4G\x20Keyboard\x20Mouse
E: ID_USB_MODEL_ID=4101
E: ID_USB_SERIAL=MOSART_Semi._2.4G_Keyboard_Mouse
E: ID_USB_VENDOR=MOSART_Semi.
E: ID_USB_VENDOR_ENC=MOSART\x20Semi.
E: ID_USB_VENDOR_ID=062a
E: ID_USB_REVISION=0105
E: ID_USB_TYPE=hid
E: ID_USB_INTERFACES=:030101:030102:
E: ID_USB_INTERFACE_NUM=01
E: ID_USB_DRIVER=usbhid
E: ID_PATH=pci-0000:45:00.3-usb-0:1.1.3:1.1
E: ID_PATH_TAG=pci-0000_45_00_3-usb-0_1_1_3_1_1
E: ID_SEAT=seat-main
E: LIBINPUT_DEVICE_GROUP=3/62a/4101:usb-0000:45:00.3-1.1
E: DEVLINKS=/dev/input/by-id/usb-MOSART_Semi._2.4G_Keyboard_Mouse-event-if01 /dev/input/by-path/pci-0000:45:00.3-usb-0:1.1.3:1.1-event
E: TAGS=:seat-main:power-switch:
E: CURRENT_TAGS=:seat-main:power-switch:

P: /devices/pci0000:40/0000:40:07.1/0000:45:00.3/usb5/5-1/5-1.1/5-1.1.3/5-1.1.3:1.1/0003:062A:4101.0003/input/input11
M: input11
R: 11
U: input
E: DEVPATH=/devices/pci0000:40/0000:40:07.1/0000:45:00.3/usb5/5-1/5-1.1/5-1.1.3/5-1.1.3:1.1/0003:062A:4101.0003/input/input11
E: SUBSYSTEM=input
E: PRODUCT=3/62a/4101/110
E: NAME="MOSART Semi. 2.4G Keyboard Mouse System Control"
E: PHYS="usb-0000:45:00.3-1.1.3/input1"
E: UNIQ=""
E: PROP=0
E: EV=13
E: KEY=c000 10000000000000 0
E: MSC=10
E: MODALIAS=input:b0003v062Ap4101e0110-e0,1,4,k74,8E,8F,ram4,lsfw
E: USEC_INITIALIZED=15669837
E: ID_INPUT=1
E: ID_INPUT_KEY=1
E: ID_BUS=usb
E: ID_MODEL=2.4G_Keyboard_Mouse
E: ID_MODEL_ENC=2.4G\x20Keyboard\x20Mouse
E: ID_MODEL_ID=4101
E: ID_SERIAL=MOSART_Semi._2.4G_Keyboard_Mouse
E: ID_VENDOR=MOSART_Semi.
E: ID_VENDOR_ENC=MOSART\x20Semi.
E: ID_VENDOR_ID=062a
E: ID_REVISION=0105
E: ID_TYPE=hid
E: ID_USB_MODEL=2.4G_Keyboard_Mouse
E: ID_USB_MODEL_ENC=2.4G\x20Keyboard\x20Mouse
E: ID_USB_MODEL_ID=4101
E: ID_USB_SERIAL=MOSART_Semi._2.4G_Keyboard_Mouse
E: ID_USB_VENDOR=MOSART_Semi.
E: ID_USB_VENDOR_ENC=MOSART\x20Semi.
E: ID_USB_VENDOR_ID=062a
E: ID_USB_REVISION=0105
E: ID_USB_TYPE=hid
E: ID_USB_INTERFACES=:030101:030102:
E: ID_USB_INTERFACE_NUM=01
E: ID_USB_DRIVER=usbhid
E: ID_PATH=pci-0000:45:00.3-usb-0:1.1.3:1.1
E: ID_PATH_TAG=pci-0000_45_00_3-usb-0_1_1_3_1_1
E: ID_FOR_SEAT=input-pci-0000_45_00_3-usb-0_1_1_3_1_1
E: ID_SEAT=seat-main
E: TAGS=:seat-main:seat:
E: CURRENT_TAGS=:seat-main:seat:

P: /devices/pci0000:40/0000:40:07.1/0000:45:00.3/usb5/5-1/5-1.1/5-1.1.3/5-1.1.3:1.1/0003:062A:4101.0003/input/input11/event11
M: event11
R: 11
U: input
D: c 13:75
N: input/event11
L: 0
S: input/by-id/usb-MOSART_Semi._2.4G_Keyboard_Mouse-event-if01
S: input/by-path/pci-0000:45:00.3-usb-0:1.1.3:1.1-event
E: DEVPATH=/devices/pci0000:40/0000:40:07.1/0000:45:00.3/usb5/5-1/5-1.1/5-1.1.3/5-1.1.3:1.1/0003:062A:4101.0003/input/input11/event11
E: SUBSYSTEM=input
E: DEVNAME=/dev/input/event11
E: MAJOR=13
E: MINOR=75
E: USEC_INITIALIZED=15779179
E: ID_INPUT=1
E: ID_INPUT_KEY=1
E: ID_BUS=usb
E: ID_MODEL=2.4G_Keyboard_Mouse
E: ID_MODEL_ENC=2.4G\x20Keyboard\x20Mouse
E: ID_MODEL_ID=4101
E: ID_SERIAL=MOSART_Semi._2.4G_Keyboard_Mouse
E: ID_VENDOR=MOSART_Semi.
E: ID_VENDOR_ENC=MOSART\x20Semi.
E: ID_VENDOR_ID=062a
E: ID_REVISION=0105
E: ID_TYPE=hid
E: ID_USB_MODEL=2.4G_Keyboard_Mouse
E: ID_USB_MODEL_ENC=2.4G\x20Keyboard\x20Mouse
E: ID_USB_MODEL_ID=4101
E: ID_USB_SERIAL=MOSART_Semi._2.4G_Keyboard_Mouse
E: ID_USB_VENDOR=MOSART_Semi.
E: ID_USB_VENDOR_ENC=MOSART\x20Semi.
E: ID_USB_VENDOR_ID=062a
E: ID_USB_REVISION=0105
E: ID_USB_TYPE=hid
E: ID_USB_INTERFACES=:030101:030102:
E: ID_USB_INTERFACE_NUM=01
E: ID_USB_DRIVER=usbhid
E: ID_PATH=pci-0000:45:00.3-usb-0:1.1.3:1.1
E: ID_PATH_TAG=pci-0000_45_00_3-usb-0_1_1_3_1_1
E: ID_SEAT=seat-main
E: LIBINPUT_DEVICE_GROUP=3/62a/4101:usb-0000:45:00.3-1.1
E: DEVLINKS=/dev/input/by-id/usb-MOSART_Semi._2.4G_Keyboard_Mouse-event-if01 /dev/input/by-path/pci-0000:45:00.3-usb-0:1.1.3:1.1-event
E: TAGS=:seat-main:power-switch:
E: CURRENT_TAGS=:seat-main:power-switch:

P: /devices/pci0000:40/0000:40:07.1/0000:45:00.3/usb5/5-1/5-1.1/5-1.1.3/5-1.1.3:1.1/0003:062A:4101.0003/input/input12
M: input12
R: 12
U: input
E: DEVPATH=/devices/pci0000:40/0000:40:07.1/0000:45:00.3/usb5/5-1/5-1.1/5-1.1.3/5-1.1.3:1.1/0003:062A:4101.0003/input/input12
E: SUBSYSTEM=input
E: PRODUCT=3/62a/4101/110
E: NAME="MOSART Semi. 2.4G Keyboard Mouse"
E: PHYS="usb-0000:45:00.3-1.1.3/input1"
E: UNIQ=""
E: PROP=0
E: EV=9
E: ABS=10000000000
E: MODALIAS=input:b0003v062Ap4101e0110-e0,3,kra28,mlsfw
E: USEC_INITIALIZED=15669997
E: ID_INPUT=1
E: ID_BUS=usb
E: ID_MODEL=2.4G_Keyboard_Mouse
E: ID_MODEL_ENC=2.4G\x20Keyboard\x20Mouse
E: ID_MODEL_ID=4101
E: ID_SERIAL=MOSART_Semi._2.4G_Keyboard_Mouse
E: ID_VENDOR=MOSART_Semi.
E: ID_VENDOR_ENC=MOSART\x20Semi.
E: ID_VENDOR_ID=062a
E: ID_REVISION=0105
E: ID_TYPE=hid
E: ID_USB_MODEL=2.4G_Keyboard_Mouse
E: ID_USB_MODEL_ENC=2.4G\x20Keyboard\x20Mouse
E: ID_USB_MODEL_ID=4101
E: ID_USB_SERIAL=MOSART_Semi._2.4G_Keyboard_Mouse
E: ID_USB_VENDOR=MOSART_Semi.
E: ID_USB_VENDOR_ENC=MOSART\x20Semi.
E: ID_USB_VENDOR_ID=062a
E: ID_USB_REVISION=0105
E: ID_USB_TYPE=hid
E: ID_USB_INTERFACES=:030101:030102:
E: ID_USB_INTERFACE_NUM=01
E: ID_USB_DRIVER=usbhid
E: ID_PATH=pci-0000:45:00.3-usb-0:1.1.3:1.1
E: ID_PATH_TAG=pci-0000_45_00_3-usb-0_1_1_3_1_1
E: ID_FOR_SEAT=input-pci-0000_45_00_3-usb-0_1_1_3_1_1
E: ID_SEAT=seat-main
E: TAGS=:seat-main:seat:
E: CURRENT_TAGS=:seat-main:seat:

P: /devices/pci0000:40/0000:40:07.1/0000:45:00.3/usb5/5-1/5-1.1/5-1.1.3/5-1.1.3:1.1/0003:062A:4101.0003/input/input12/event12
M: event12
R: 12
U: input
D: c 13:76
N: input/event12
L: 0
S: input/by-id/usb-MOSART_Semi._2.4G_Keyboard_Mouse-event-if01
S: input/by-path/pci-0000:45:00.3-usb-0:1.1.3:1.1-event
E: DEVPATH=/devices/pci0000:40/0000:40:07.1/0000:45:00.3/usb5/5-1/5-1.1/5-1.1.3/5-1.1.3:1.1/0003:062A:4101.0003/input/input12/event12
E: SUBSYSTEM=input
E: DEVNAME=/dev/input/event12
E: MAJOR=13
E: MINOR=76
E: USEC_INITIALIZED=15794595
E: ID_INPUT=1
E: ID_BUS=usb
E: ID_MODEL=2.4G_Keyboard_Mouse
E: ID_MODEL_ENC=2.4G\x20Keyboard\x20Mouse
E: ID_MODEL_ID=4101
E: ID_SERIAL=MOSART_Semi._2.4G_Keyboard_Mouse
E: ID_VENDOR=MOSART_Semi.
E: ID_VENDOR_ENC=MOSART\x20Semi.
E: ID_VENDOR_ID=062a
E: ID_REVISION=0105
E: ID_TYPE=hid
E: ID_USB_MODEL=2.4G_Keyboard_Mouse
E: ID_USB_MODEL_ENC=2.4G\x20Keyboard\x20Mouse
E: ID_USB_MODEL_ID=4101
E: ID_USB_SERIAL=MOSART_Semi._2.4G_Keyboard_Mouse
E: ID_USB_VENDOR=MOSART_Semi.
E: ID_USB_VENDOR_ENC=MOSART\x20Semi.
E: ID_USB_VENDOR_ID=062a
E: ID_USB_REVISION=0105
E: ID_USB_TYPE=hid
E: ID_USB_INTERFACES=:030101:030102:
E: ID_USB_INTERFACE_NUM=01
E: ID_USB_DRIVER=usbhid
E: ID_PATH=pci-0000:45:00.3-usb-0:1.1.3:1.1
E: ID_PATH_TAG=pci-0000_45_00_3-usb-0_1_1_3_1_1
E: ID_SEAT=seat-main
E: LIBINPUT_DEVICE_GROUP=3/62a/4101:usb-0000:45:00.3-1.1
E: DEVLINKS=/dev/input/by-id/usb-MOSART_Semi._2.4G_Keyboard_Mouse-event-if01 /dev/input/by-path/pci-0000:45:00.3-usb-0:1.1.3:1.1-event
E: TAGS=:seat-main:
E: CURRENT_TAGS=:seat-main:

P: /devices/pci0000:40/0000:40:07.1/0000:45:00.3/usb5/5-1/5-1.1/5-1.1.3/5-1.1.3:1.1/0003:062A:4101.0003/input/input9
M: input9
R: 9
U: input
E: DEVPATH=/devices/pci0000:40/0000:40:07.1/0000:45:00.3/usb5/5-1/5-1.1/5-1.1.3/5-1.1.3:1.1/0003:062A:4101.0003/input/input9
E: SUBSYSTEM=input
E: PRODUCT=3/62a/4101/110
E: NAME="MOSART Semi. 2.4G Keyboard Mouse"
E: PHYS="usb-0000:45:00.3-1.1.3/input1"
E: UNIQ=""
E: PROP=0
E: EV=17
E: KEY=1f0000 0 0 0 0
E: REL=1943
E: MSC=10
E: MODALIAS=input:b0003v062Ap4101e0110-e0,1,2,4,k110,111,112,113,114,r0,1,6,8,B,C,am4,lsfw
E: USEC_INITIALIZED=15670208
E: ID_INPUT=1
E: ID_INPUT_MOUSE=1
E: ID_BUS=usb
E: ID_MODEL=2.4G_Keyboard_Mouse
E: ID_MODEL_ENC=2.4G\x20Keyboard\x20Mouse
E: ID_MODEL_ID=4101
E: ID_SERIAL=MOSART_Semi._2.4G_Keyboard_Mouse
E: ID_VENDOR=MOSART_Semi.
E: ID_VENDOR_ENC=MOSART\x20Semi.
E: ID_VENDOR_ID=062a
E: ID_REVISION=0105
E: ID_TYPE=hid
E: ID_USB_MODEL=2.4G_Keyboard_Mouse
E: ID_USB_MODEL_ENC=2.4G\x20Keyboard\x20Mouse
E: ID_USB_MODEL_ID=4101
E: ID_USB_SERIAL=MOSART_Semi._2.4G_Keyboard_Mouse
E: ID_USB_VENDOR=MOSART_Semi.
E: ID_USB_VENDOR_ENC=MOSART\x20Semi.
E: ID_USB_VENDOR_ID=062a
E: ID_USB_REVISION=0105
E: ID_USB_TYPE=hid
E: ID_USB_INTERFACES=:030101:030102:
E: ID_USB_INTERFACE_NUM=01
E: ID_USB_DRIVER=usbhid
E: ID_PATH=pci-0000:45:00.3-usb-0:1.1.3:1.1
E: ID_PATH_TAG=pci-0000_45_00_3-usb-0_1_1_3_1_1
E: ID_FOR_SEAT=input-pci-0000_45_00_3-usb-0_1_1_3_1_1
E: ID_SEAT=seat-main
E: TAGS=:seat-main:seat:
E: CURRENT_TAGS=:seat-main:seat:

P: /devices/pci0000:40/0000:40:07.1/0000:45:00.3/usb5/5-1/5-1.1/5-1.1.3/5-1.1.3:1.1/0003:062A:4101.0003/input/input9/event9
M: event9
R: 9
U: input
D: c 13:73
N: input/event9
L: 0
S: input/by-id/usb-MOSART_Semi._2.4G_Keyboard_Mouse-if01-event-mouse
S: input/by-path/pci-0000:45:00.3-usb-0:1.1.3:1.1-event-mouse
E: DEVPATH=/devices/pci0000:40/0000:40:07.1/0000:45:00.3/usb5/5-1/5-1.1/5-1.1.3/5-1.1.3:1.1/0003:062A:4101.0003/input/input9/event9
E: SUBSYSTEM=input
E: DEVNAME=/dev/input/event9
E: MAJOR=13
E: MINOR=73
E: USEC_INITIALIZED=15779366
E: ID_INPUT=1
E: ID_INPUT_MOUSE=1
E: ID_BUS=usb
E: ID_MODEL=2.4G_Keyboard_Mouse
E: ID_MODEL_ENC=2.4G\x20Keyboard\x20Mouse
E: ID_MODEL_ID=4101
E: ID_SERIAL=MOSART_Semi._2.4G_Keyboard_Mouse
E: ID_VENDOR=MOSART_Semi.
E: ID_VENDOR_ENC=MOSART\x20Semi.
E: ID_VENDOR_ID=062a
E: ID_REVISION=0105
E: ID_TYPE=hid
E: ID_USB_MODEL=2.4G_Keyboard_Mouse
E: ID_USB_MODEL_ENC=2.4G\x20Keyboard\x20Mouse
E: ID_USB_MODEL_ID=4101
E: ID_USB_SERIAL=MOSART_Semi._2.4G_Keyboard_Mouse
E: ID_USB_VENDOR=MOSART_Semi.
E: ID_USB_VENDOR_ENC=MOSART\x20Semi.
E: ID_USB_VENDOR_ID=062a
E: ID_USB_REVISION=0105
E: ID_USB_TYPE=hid
E: ID_USB_INTERFACES=:030101:030102:
E: ID_USB_INTERFACE_NUM=01
E: ID_USB_DRIVER=usbhid
E: ID_PATH=pci-0000:45:00.3-usb-0:1.1.3:1.1
E: ID_PATH_TAG=pci-0000_45_00_3-usb-0_1_1_3_1_1
E: ID_SEAT=seat-main
E: LIBINPUT_DEVICE_GROUP=3/62a/4101:usb-0000:45:00.3-1.1
E: DEVLINKS=/dev/input/by-id/usb-MOSART_Semi._2.4G_Keyboard_Mouse-if01-event-mouse /dev/input/by-path/pci-0000:45:00.3-usb-0:1.1.3:1.1-event-mouse
E: TAGS=:seat-main:
E: CURRENT_TAGS=:seat-main: