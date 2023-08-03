# strict_hwcfg

#### 介绍
Check and configure your hardware in a strict manner.


Don't support pure dynamic PnP and seat. Aka, we have a pre-configured device and seat range, all dynamics should be in this range.
If we want to have a controlled and user-friendly environment, we must adopt the above specification.

We don't support multi-seat yet, API would comlicate.



涉及配置文件：
/etc/machine-id
/etc/machine-info

/etc/libinput/local-overrides.quirks


Changing those lines eradicate all the cracking/popping everywhere (removing the comments and substituting the numbers):
/usr/share/pipewire/pipewire.conf
default.clock.quantum = 2048 #1024
default.clock.min-quantum = 1024 #32
default.clock.max-quantum = 4096 #2048


strict_hwcfg：
*1. 顾名思义，仅操作配置；如果配置保存在硬件里，可以操作硬件；写配置只写文件，读配置可以结合udev api，也只能结合udev api，因为需要udev hwdb中的信息
*2. 所有外设由管理员管理，管理员负责为外设命名，外设属于seat不属于用户，由管理员配置一个外设固定属于某个seat或多个seat或所有seat。谁登录了seat，谁对该seat的外设有权限。即把电脑变成一台高级网吧电脑。
*3. 对于可插拔（removable）部件、可disable（disableable）部件（通过硬件或bios）、dumb部件，会单独记录。这样才能和probe到的信息一起生成完整的硬件表，能probe尽量probe。

strict_hwcfg：
1. 解决name重复性问题，machine中，带name的component和device，match_rule必须不一样
2. 


2. 能运行，并且生成seat-main的udev rule，sysman做适配
5. 允许指定的sata口和设备加入seat（即在配置文件中标识该接口上连着一个硬盘盒），生成对应udev rule。
7. 将显卡的不用的接口disable
8. 检测显卡的接口是否连线，然后设置SCREEN_CONNECTED tag
9. 检测音箱接口是否连线，然后设置LOUDSPEAKER_CONNECTED tag？


component_type, vendor, model, block, serial, is_dumb, devices, default_offline_reason 客观属性, only has _setXxx(), no set_xxx()
name, is_peripheral 主观属性, has _setXxx() and set_xxx()
is_online, offline_reason 运行时属性, only has get_xxx() and can be only called when object is ready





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


