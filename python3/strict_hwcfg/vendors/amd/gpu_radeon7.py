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


from ...vendor import ComponentImpl, ConnectorImpl


class Component(ComponentImpl):

    def __init__(self, sysSnapshot, vendorImpl, componentInfo, inlineData):
        # probe
        udevDevice = sysSnapshot.udev.query_first_device([
                        lambda x: x.dev.get("ID_PCI_CLASS_FROM_DATABASE", "") == 'Display controller',
                        lambda x: x.dev.get('ID_MODEL_FROM_DATABASE', '') == 'Vega 20 [Radeon VII]',
                    ])
        if udevDevice is None:
            raise self.ProbeFailed()
        mainDevPath = udevDevice.dev["DEVPATH"]
        mainDevTree = sysSnapshot.udev.query_device_tree_by_devpath(mainDevPath)

        # probe renderer device
        rendererDev = sysSnapshot.udev.query_first_device([
                    lambda x: x.dev["DEVPATH"] == mainDevPath + "/drm/renderD128",
                ])
        if rendererDev is None:
            raise self.ProbeFailed()

        # probe audio device
        audioDev = None
        audioDevTree = None
        if True:
            assert mainDevPath[-2:] == ".0"
            audioDevPath = mainDevPath[:-2] + ".1"
            audioDevTree = sysSnapshot.udev.query_device_tree_by_devpath(audioDevPath)
            audioDev = sysSnapshot.udev.query_first_device_in_devices(audioDevTree, [
                        lambda x: x.dev["DEVPATH"] == audioDevPath + "/sound/card0",
                    ])
            if audioDev is None:
                raise self.ProbeFailed()

        # create instance
        super().__init__(sysSnapshot, vendorImpl, componentInfo, inlineData, id=mainDevPath)
        self.__renderDev = rendererDev.dev
        self.__audioDev = audioDev.dev

        # use
        sysSnapshot.udev.use_devices(mainDevTree)       # we don't use rendererDev since it is in mainDevTree
        sysSnapshot.udev.use_devices(audioDevTree)

    def get_renderer_udev_device(self):
        return self.__renderDev

    def get_audio_udev_device(self):
        return self.__audioDev

    def get_memory_size_in_gb(self):
        return 16                                       # 16GiB

    def get_flops_in_gb(self, flops_type):
        if flops_type == "fp64":
            return int(3.46 * 1024)                     # 3.46 TFLOPs
        elif flops_type == "fp32":
            return int(13.8 * 1024)                     # 13.8 TFLOPs
        elif flops_type == "fp16":
            return int(27.7 * 1024)                     # 27.7 TFLOPs
        else:
            assert False


class Connector(ConnectorImpl):

    def __init__(self, sysSnapshot, machineOrComponent, inlineData):
        # probe
        udevDevice = sysSnapshot.udev.query_first_device([
                        lambda x: x.dev["DEVPATH"] == machineOrComponent.get_id() + "/drm/card0/card0-" + inlineData["id"],
                    ])
        if udevDevice is None:
            raise self.ProbeFailed()

        # create instance
        super().__init__(sysSnapshot, machineOrComponent, inlineData, id=inlineData["id"])
        self.__udevDev = udevDevice.dev

        # we don't use it since it is in mainDevTree
        pass

    def get_udev_device(self):
        return self.__udevDev

# FIXME
# should add properties:
# AMD Radeon VII, https://www.amd.com/en/products/graphics/amd-radeon-vii
# return {
#     "mem": 16 * 1024 * 1024 * 1024,                # 16GiB
#     "fp64": int(3.46 * 1024),                      # 3.46 TFLOPs
#     "fp32": int(13.8 * 1024),                      # 13.8 TFLOPs
#     "fp16": int(27.7 * 1024),                      # 27.7 TFLOPs
# }
