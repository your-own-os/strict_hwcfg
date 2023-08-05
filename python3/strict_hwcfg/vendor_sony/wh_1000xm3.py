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


class TheComponent(Component):

    class InputDevice(Device):

        def __init__(self, owner):
            super().__init__(None, None, None, DeviceType.INPUT)
            self._owner = owner

        def get_udev_device(self):


            
                "udev_env{NAME}=='WH-1000XM3 (AVRCP)'",
                "udev_env{PHYS}==component.id"


        def _isDumb(self):
            return False

        def _isOnline(self):
            return self._owner._isOnline()

        def _getOfflineReason(self):
            return None

    def __init__(self, context):
        super().__init__(context.vendor, context.model, context.block, context.component_type)

    def _isDumb(self):
        return False

    def _getDevices(self):
        return [
            DumbDevice(None, None, None, DeviceType.LOUDSPEAKER),
            DumbDevice(None, None, None, DeviceType.MICROPHONE),
            self.InputDevice(self),
            DumbDevice(None, None, None, DeviceType.MALE_CONNECTOR_BLUETOOTH_4_2),
        ])

    def _isOnline(self):
        pass

    def _getOfflineReason(self):
        return None


        

, straits=[DeviceStraitUdevDev("env{NAME}=='WH-1000XM3 (AVRCP)', udev_env{PHYS}==%s")]






{
    "component_type": "headset",
    "is_peripheral": true,
    "devices": [
        {
            "device_type": "loudspeaker"
        },
        {
            "device_type": "microphone"
        },
        {
            "device_type": "input",
            "instance_match_expression": [
                "udev_env{NAME}=='WH-1000XM3 (AVRCP)'",
                "udev_env{PHYS}==component.id"
            ]
        }
    ],
    "product_match_expression": [
        "bluetooth{NAME}=='WH-1000XM3'"
    ],
    "instance_id_expression": "bluetooth{MAC_ADDRESS}",
    "model_name": "WH-1000XM3"
}