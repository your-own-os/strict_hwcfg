# strict_hwcfg

#### 介绍
Check and configure your hardware in a strict manner.


Don't support pure dynamic PnP and seat. Aka, we have a pre-configured device and seat range, all dynamics should be in this range.
If we want to have a controlled and user-friendly environment, we must adopt the above specification.

We don't support multi-seat yet, API would comlicate.

去掉networkd的udev变量：ID_NET_LINK_FILE
通过snapshot，为udev等加check（例如上面这个），是否可以把fpemud-os-sysman的check移植一些过来？

涉及配置文件：
/etc/machine-id
/etc/machine-info
/etc/machine-hwcfg

/etc/libinput/local-overrides.quirks

1. component order
2. component check, and some async check for component category
4. 但所有类型的component、device都该有not-exist状态。用于vendor说有，但实际没有的情况
3. 丰富keyboard的device
4. 解决硬盘连接硬盘盒的问题
6. printer的network-service
7. 声卡
8. fan has weak.strong property, graphics_card has tfops property



1. strict_hwcfg
     2. 搞清楚connector的概念，是否可以把所有的component都堆到machine里，每个connector上加hint，然后统一计算实际connector关系
        1. connector可以有matcher函数，是每个connector独立，还是没类connector独立？
    2. 去掉property？
2. 画图功能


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
*5. 不可以修改硬件配置, change is the responsiblility of project richman
*6. 只有全局类运维工具才应该使用strict_hwcfg，业务应用都应该直接访问udev等，udev等中应该包含足够的信息


2. 能运行，并且生成seat-main的udev rule，sysman做适配
5. 允许指定的sata口和设备加入seat（即在配置文件中标识该接口上连着一个硬盘盒），生成对应udev rule。
7. 将显卡的不用的接口disable
8. 检测显卡的接口是否连线，然后设置SCREEN_CONNECTED tag
9. 检测音箱接口是否连线，然后设置LOUDSPEAKER_CONNECTED tag？


两套match
另一套用于match component/device，配置文件中都是这一套match，这套match可能需要分phrase1，phrase2等层次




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

https://forum.manjaro.org/t/dell-7285-webcam-ipu3-cio2-not-working/25177


掉电保护：
三星 970 EVO Plus（2TB）和西数 WD RED SN700（1TB）都没有问题。（怎么做到的？）
SK 海力士 Gold P31（2TB）和 Sabrent Rocket（512GB）有问题
金士顿NV1 没有问题（怎么做到的？）
s3700通过大电容解决？

