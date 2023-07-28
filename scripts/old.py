        # use udev to recognize vendor and model
        if vendor is None:
            ret = udevContext.list_devices(path="/devices/virtual/dmi/id")
            if len(ret) > 0:
                assert len(ret) == 1
                ret = ret[0]
                vendor = ret.properties("ID_VENDOR")
                model = ret.properties("ID_MODEL")



    def set_machine_id(self, machine_id):
        assert MachineId.checkMachineId(machine_id)

        if machine_id == self._machineId:
            return

        self._machineId = machine_id
        MachineId.saveMachineId(machine_id)


    # def get_monitor_layout(self):
    #     pass

    # def get_loudspeaker_layout(self):
    #     pass
