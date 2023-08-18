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


from ...types import DeviceType, ConnectorType
from ...machine import Component, DumbDevice, DumbConnector


class TheComponent(Component):

    def __init__(self, *kargs):
        devices = [
            DumbDevice(None, None, None, DeviceType.POWER_BUTTON),
            DumbDevice(None, None, None, DeviceType.RESET_BUTTON),
            DumbDevice(None, None, None, DeviceType.FAN, real_id="front_1_from_top"),
            DumbDevice(None, None, None, DeviceType.FAN, real_id="front_2_from_top"),
            DumbDevice(None, None, None, DeviceType.FAN, real_id="front_3_from_top"),
            DumbDevice(None, None, None, DeviceType.FAN, real_id="rear"),
            DumbDevice(None, None, None, DeviceType.PANEL_COVER, real_id="front_door"),
        ]

        connectors = [
            DumbConnector(None, None, None, ConnectorType.MALE_CONNECTOR_POWER_SWITH),
            DumbConnector(None, None, None, ConnectorType.MALE_CONNECTOR_RESET_SWITH),

            DumbConnector(None, None, None, ConnectorType.FEMALE_CONNECTOR_TRS_3_5_AUDIO),
            DumbConnector(None, None, None, ConnectorType.FEMALE_CONNECTOR_TRS_3_5_MICROPHONE),
            DumbConnector(None, None, None, ConnectorType.FEMALE_CONNECTOR_USB_2_0, real_id="panel_1_from_left"),
            DumbConnector(None, None, None, ConnectorType.FEMALE_CONNECTOR_USB_2_0, real_id="panel_2_from_left"),
            DumbConnector(None, None, None, ConnectorType.FEMALE_CONNECTOR_USB_3_0, real_id="panel_3_from_left"),
            DumbConnector(None, None, None, ConnectorType.FEMALE_CONNECTOR_USB_3_0, real_id="panel_4_from_left"),
        ]

        connectors[0].set_peer_connector_matcher("component.get_type() == 'mother_board' and connector.get_type() == 'female_connector_power_switch'")
        connectors[1].set_peer_connector_matcher("component.get_type() == 'mother_board' and connector.get_type() == 'female_connector_reset_switch'")

        super().__init__(*kargs, devices, connectors)

    def _evaluate(self, component_id, is_dumb, default_offline_reason):
        return (component_id, True, None)

    def get_power_button(self):
        return self._devices[0]
