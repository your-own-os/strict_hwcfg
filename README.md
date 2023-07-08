# strict_hwcfg

#### 介绍
Check and configure your hardware in a strict manner.



convert arm device tree to json
convert uefi to arm device tree, and verse versa
using device tree on PC
auto generate device tree
python parse arm device tree
convert device tree to udev list?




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


