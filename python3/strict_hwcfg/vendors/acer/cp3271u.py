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
            DumbDevice(None, None, None, DeviceType.SCREEN),
            DumbDevice(None, None, None, DeviceType.LOUDSPEAKER),
            DumbDevice(None, None, None, DeviceType.LIGHT_SENSOR),
            DumbDevice(None, None, None, DeviceType.USB_HOST_CONTROLLER_3_0),
        ]
        connectors = [
            DumbConnector(None, None, None, ConnectorType.MALE_CONNECTOR_USB_3_0),
            DumbConnector(None, None, None, ConnectorType.FEMALE_CONNECTOR_USB_3_0, real_id="left_above"),
            DumbConnector(None, None, None, ConnectorType.FEMALE_CONNECTOR_USB_3_0, real_id="left_below"),
            DumbConnector(None, None, None, ConnectorType.FEMALE_CONNECTOR_USB_3_0, real_id="back_inside"),
            DumbConnector(None, None, None, ConnectorType.FEMALE_CONNECTOR_USB_3_0, real_id="back_outside"),

            DumbConnector(None, None, None, ConnectorType.MALE_CONNECTOR_HDMI_2_0, real_id="main_hdmi"),
            DumbConnector(None, None, None, ConnectorType.MALE_CONNECTOR_HDMI_2_0, real_id="secondary_hdmi"),
            DumbConnector(None, None, None, ConnectorType.MALE_CONNECTOR_DP_1_4),
        ]
        super().__init__(*kargs, devices, connectors)

    def _evaluate(self, component_id, is_dumb, default_offline_reason):
        return (component_id, is_dumb, default_offline_reason)
