import time

from base_aux.ate.d2_dl24.d2_hid.m1_protocol import Cmds_Dl24Hid
from base_aux.ate.d2_dl24.d2_hid.m2_dl24 import AtorchDl24Hid


# ======================================================================================================================
class Test1_Dl24Hid:
    def test1__explore_cmds_order(self):
        with AtorchDl24Hid() as dev:
            cmds = dict(
                # base=Cmds_Dl24Hid.base,

                turnOFF1=Cmds_Dl24Hid.turnOFF,
                turnOFF2=Cmds_Dl24Hid.turnOFF,

                turnON1=Cmds_Dl24Hid.turnON,
                turnON2=Cmds_Dl24Hid.turnON,

                modeCC1=Cmds_Dl24Hid.set_modeCC,
                modeCC2=Cmds_Dl24Hid.set_modeCC,
                turnON3=Cmds_Dl24Hid.turnON,

                modeCV=Cmds_Dl24Hid.set_modeCV,
                turnON4=Cmds_Dl24Hid.turnON,

                modeCR=Cmds_Dl24Hid.set_modeCR,
                turnON5=Cmds_Dl24Hid.turnON,

                modeCP=Cmds_Dl24Hid.set_modeCP,
                turnON6=Cmds_Dl24Hid.turnON,

                # return def --------
                modeCC3=Cmds_Dl24Hid.set_modeCC,
                turnOFF=Cmds_Dl24Hid.turnOFF,
            )

            print()
            for name, cmd in cmds.items():
                print()
                input(f"{name}->...")
                dev._write(cmd)
                # time.sleep(2)

    def test2__query(self):
        with AtorchDl24Hid() as dev:
            for index in range(1, 15):
                print(f"{index}...")
                request = bytearray(Cmds_Dl24Hid.request_meas)
                request[3] = index
                dev.query(request)
                time.sleep(0.1)

    def test3__query__meas_setts__direct(self):
        """
        _write TRY [00:55:05:01:03:EE:FF]
        _write OK result=65
        _read TRY length=64/timeout=2000
        _read [AA:05:01:03:3F:80:00:00:3F:80:00:00:3F:7E:7B:28:3F:79:D2:6D:40:40:00:00:42:10:00:00:3D:4C:CC:CD:41:C8:00:00:43:39:00:00:42:96:00:00:42:C8:00:00:00:03:09:03:3C:00:02:66:66:66:66:66:66:66:EE:FF]

        _write TRY [00:55:05:01:05:EE:FF]
        _write OK result=65
        _read TRY length=64/timeout=2000
        _read [AA:05:01:05:00:00:00:00:6C:14:00:00:00:00:00:00:00:00:00:00:77:96:98:00:07:43:06:00:8C:D1:46:01:60:6D:00:00:AD:C0:00:00:C7:70:00:00:00:00:00:00:00:00:00:00:00:00:00:00:00:00:00:00:20:00:EE:FF]
        PASSED
        """
        with AtorchDl24Hid() as dev:
            assert dev.query(Cmds_Dl24Hid.request_setts)
            assert dev.query(Cmds_Dl24Hid.request_meas)

    def test4__query__meas_setts__parse(self):
        """
        _write TRY [00:55:05:01:03:EE:FF]
        _write OK result=65
        _read TRY length=64/timeout=2000
        _read [AA:05:01:03:3F:80:00:00:3F:80:00:00:3F:7E:7B:28:3F:79:D2:6D:40:40:00:00:42:10:00:00:3D:4C:CC:CD:41:C8:00:00:43:39:00:00:42:96:00:00:42:C8:00:00:00:03:09:03:3C:00:02:66:66:66:66:66:66:66:EE:FF]

        _write TRY [00:55:05:01:05:EE:FF]
        _write OK result=65
        _read TRY length=64/timeout=2000
        _read [AA:05:01:05:00:00:00:00:6C:14:00:00:00:00:00:00:00:00:00:00:77:96:98:00:07:43:06:00:8C:D1:46:01:60:6D:00:00:AD:C0:00:00:C7:70:00:00:00:00:00:00:00:00:00:00:00:00:00:00:00:00:00:00:20:00:EE:FF]
        PASSED
        """
        with AtorchDl24Hid() as dev:
            assert dev.query_meas()
            assert dev.query_setts()


# ======================================================================================================================
