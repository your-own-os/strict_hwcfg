# strict_hwcfg

#### 介绍
Check and configure your hardware in a strict manner.


Don't support pure dynamic PnP and seat. Aka, we have a pre-configured device and seat range, all dynamics should be in this range.
If we want to have a controlled and user-friendly environment, we must adopt the above specification.

We don't support multi-seat yet, API would comlicate.

去掉networkd的udev变量：ID_NET_LINK_FILE

涉及配置文件：
/etc/machine-id
/etc/machine-info

/etc/libinput/local-overrides.quirks


1. component支持获取save_info和比较save_info。但我觉得也应该有maybe-offline标志？
2. 确认SR300, mouse有错，加上joystick，丰富keyboard的device
3. printer的network-service
4. 但所有类型的component、device都该有not-exist状态。用于vendor说有，但实际没有的情况
5. 我觉得fpemud-os-sysman可以开始适配了


1. strict_hwcfg
     2. 搞清楚connector的概念，是否可以把所有的component都堆到machine里，每个connector上加hint，然后统一计算实际connector关系
        1. connector可以有matcher函数，是每个connector独立，还是没类connector独立？
     3. 其他模块适配SysSnapshot
          1. 如何从offline record中还原对象？
          2. 去掉property？
     5. 声卡
2. 画图功能
3. VendorPluginStandardDumbComponent



acer
adesso
     ComponentType.KEYBOARD /devices/pci0000:40/0000:40:07.1/0000:45:00.3/usb5/5-4
aliyun
amd
     ComponentType.CPU 0
antec
asrock
     ComponentType.MOTHER_BOARD 0
asus
cannon
corsair
     ComponentType.POWER 0
hp
intel
issc
logitech
     ComponentType.MOUSE usb-0000:45:00.3-1.1.1.4/input2:1
orico
     ComponentType.BLUETOOTH_DONGLE /devices/pci0000:40/0000:40:07.1/0000:45:00.3/usb5/5-1/5-1.1/5-1.1.4
plextor
     ComponentType.HARDDISK /devices/pci0000:40/0000:40:01.1/0000:41:00.0
realtek
     ComponentType.USB_HUB /devices/pci0000:40/0000:40:07.1/0000:45:00.3/usb5/5-1
     ComponentType.USB_HUB /devices/pci0000:40/0000:40:07.1/0000:45:00.3/usb5/5-1/5-1:1.0
sony
vivistand
wd
     ComponentType.HARDDISK /devices/pci0000:00/0000:00:01.1/0000:01:00.1/ata6/host5/target5:0:0
     ComponentType.HARDDISK /devices/pci0000:00/0000:00:01.1/0000:01:00.1/ata7/host6/target6:0:0
     ComponentType.HARDDISK /devices/pci0000:00/0000:00:01.1/0000:01:00.1/ata8/host7/target7:0:0





Changing those lines eradicate all the cracking/popping everywhere (removing the comments and substituting the numbers):
/usr/share/pipewire/pipewire.conf
default.clock.quantum = 2048 #1024
default.clock.min-quantum = 1024 #32
default.clock.max-quantum = 4096 #2048


wine control joy.cpl
sdl2-jstest-gitAUR
run sdl2-jstest --test 0
fftest from linuxconsole
evdev-joystick tool from the linuxconsole package
fftest /dev/input/by-id/usb-*event-joystick
https://gamepad-tester.com
https://github.com/Ryochan7/sc-controller


strict_hwcfg：
*1. 顾名思义，仅操作配置；如果配置保存在硬件里，可以操作硬件；写配置只写文件，读配置可以结合udev api，也只能结合udev api，因为需要udev hwdb中的信息
*2. 所有外设由管理员管理，管理员负责为外设命名，外设属于seat不属于用户，由管理员配置一个外设固定属于某个seat或多个seat或所有seat。谁登录了seat，谁对该seat的外设有权限。即把电脑变成一台高级网吧电脑。
*3. 对于可插拔（removable）部件、可disable（disableable）部件（通过硬件或bios）、dumb部件，会单独记录。这样才能和probe到的信息一起生成完整的硬件表，能probe尽量probe。
*4. 不处理插拔事件，先获取硬件全量快照，在快照中操作。
*5. 不可以修改硬件配置, change is the responsiblility of project richman


component/device/connector只能靠解析出来，不可修改
对于dumb类component，会采用另外的接口维护
vendor要负责解析和消耗saved、dumb component



2. 能运行，并且生成seat-main的udev rule，sysman做适配
5. 允许指定的sata口和设备加入seat（即在配置文件中标识该接口上连着一个硬盘盒），生成对应udev rule。
7. 将显卡的不用的接口disable
8. 检测显卡的接口是否连线，然后设置SCREEN_CONNECTED tag
9. 检测音箱接口是否连线，然后设置LOUDSPEAKER_CONNECTED tag？


两套match
一套用于match udev, bluetooth等系统设备，vendor内都是这一套match，用于自动发现component和device
另一套用于match component/device，配置文件中都是这一套match




    KNOWLEDGE_TYPE_PURCHASE = "purchase"
    KNOWLEDGE_TYPE_PURCHASE_SERVICE = "purchase-service"
    KNOWLEDGE_TYPE_OEM_REPAIR = "oem-repair"
    KNOWLEDGE_TYPE_SELF_REPAIR = "self-repair"
    KNOWLEDGE_TYPE_SELL = "sell"
    KNOWLEDGE_TYPE_DESTROY = "destroy"

    # FIXME: should not be in this project
    def query_service_for(self, model, block, serial_number):
        return self._i.query_service_for(model, block, serial_number)

    # FIXME: should not be in this project
    def query_knowledge_for(self, model, block, knowledge_type):
        # these knowledge is in text format, can show to user, can also feed to GPT
        assert knowledge_type in [
            self.KNOWLEDGE_TYPE_PURCHASE,
            self.KNOWLEDGE_TYPE_PURCHASE_SERVICE,
            self.KNOWLEDGE_TYPE_OEM_MAINTENANCE,
            self.KNOWLEDGE_TYPE_SELF_REPAIR,
            self.KNOWLEDGE_TYPE_SELL,
            self.KNOWLEDGE_TYPE_DESTROY,
        ]
        return self._i.get_knowledge(model, block, knowledge_type)

    # FIXME: should not be in this project
    def apply_oem_repair(self, model, block, serial_number):
        return self._i.apply_oem_repair(model, block, serial_number)



# 如果要写作python表达式格式之外的表达式，参考：https://github.com/axiacore/py-expression-eval
