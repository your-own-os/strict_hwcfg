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
from ...types import ConnectorType
from ...machine import Component, DumbConnector


class TheComponent(Component):

    _MODEL_MAP = {
        "hc550-16t": "WDC_WUH721816ALE6L4",
        "hc550-18t": "WDC_WUH721818ALE6L4",
    }

    def __init__(self, model, block, componentType, sysSnapshot, probeException):
        # probe
        udevDevice = sysSnapshot.udev.query_first_device([
                    lambda x: x.dev.get("DEVTYPE", "") == 'disk',
                    lambda x: x.dev.get("ID_MODEL", "") == self._MODEL_MAP[model],
                    lambda x: "ID_SERIAL" in x.dev,
                ])
        if udevDevice is None:
            raise probeException()
        sysSnapshot.udev.use_device_tree_by_dev(udevDevice)

        # create object
        super().__init__(model, block, ret.dev["ID_SERIAL"], componentType)
        if True:
            self._addConnectors([
                DumbConnector(ConnectorType.MALE_CONNECTOR_SATA_3)
            ])
            self.__mainDevPath = Util.sysDevPathGetMain("sata-target", udevDevice.dev["DEVPATH"])
            self.__udevDev = udevDevice.dev

    def compare_with_saved_component(self, saved_component):
        return self.get_serial() == saved_component["serial"]

    def get_main_devpath(self):
        return self.__mainDevPath

    def get_udev_device(self):
        return self.__udevDev















# class TheComponent(Component):

#     _MODEL_MAP = {
#         "hc550-16t": "WDC_WUH721816ALE6L4",
#         "hc550-18t": "WDC_WUH721818ALE6L4",
#     }

#     def __init__(self, model, block, componentType):
#         super().__init__(model, block, None, componentType)

#         devices = [
#         ]
#         connectors = [
#             DumbConnector(ConnectorType.MALE_CONNECTOR_SATA_3)
#         ]
#         super().__init__(model, block, componentType, devices, connectors)

#     def _evaluate(self, component_id, location, is_dumb, default_offline_reason):
#         if is_dumb:
#             return (component_id, location, True, None)                                # dumb

#         sysSnapshot = self._getMachine()._sysSnapshot

#         dev = sysSnapshot.udev.query_first_device([
#                     lambda x: x.dev.get("DEVTYPE", "") == 'disk',
#                     lambda x: x.dev.get("ID_MODEL", "") == self._MODEL_MAP[self.get_model()],
#                     lambda x: "ID_SERIAL" in x.dev and Util.compareAndNoneForAll(x.dev["ID_SERIAL"], component_id),
#                 ])
#         if dev is None:
#             return (component_id, location, False, default_offline_reason)             # offline

#         self.set_serial(dev.dev["ID_SERIAL"])

#         self.__mainDevPath = Util.sysDevPathGetMain("sata-target", dev.dev["DEVPATH"])
#         sysSnapshot.use_udev_device_tree_by_devpath(self.__mainDevPath)

#         self.__udevDev = dev.dev
#         return (dev.dev["ID_SERIAL"], location, False, None)                       # online

#     def get_main_devpath(self):
#         return self.__mainDevPath

#     def get_udev_device(self):
#         return self.__udevDev
