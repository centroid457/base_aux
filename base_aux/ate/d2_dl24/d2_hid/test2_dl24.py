import time

from base_aux.ate.d2_dl24.d2_hid.m1_protocol import *
from base_aux.ate.d2_dl24.d2_hid.m2_dl24 import AtorchDl24Hid


# ======================================================================================================================
class Test1_Dl24Hid:
    def test1__explore_cmds_order(self):
        with AtorchDl24Hid() as dev:
            cmds = dict(
                # base=PkgCmds_Dl24Hid.base,

                # turnOFF1=PkgCmds_Dl24Hid.turnOFF,
                # turnOFF2=PkgCmds_Dl24Hid.turnOFF,
                #
                # turnON1=PkgCmds_Dl24Hid.turnON,
                # turnON2=PkgCmds_Dl24Hid.turnON,
                #
                # modeCC1=PkgCmds_Dl24Hid.modeCC,
                # modeCC2=PkgCmds_Dl24Hid.modeCC,
                # turnON3=PkgCmds_Dl24Hid.turnON,
                #
                # modeCV=PkgCmds_Dl24Hid.modeCV,
                # turnON4=PkgCmds_Dl24Hid.turnON,
                #
                # modeCR=PkgCmds_Dl24Hid.modeCR,
                # turnON5=PkgCmds_Dl24Hid.turnON,
                #
                # modeCP=PkgCmds_Dl24Hid.modeCP,
                # turnON6=PkgCmds_Dl24Hid.turnON,
                #
                # # return def --------
                # modeCC3=PkgCmds_Dl24Hid.modeCC,
                # turnOFF=PkgCmds_Dl24Hid.turnOFF,
            )

            print()
            for name, cmd in cmds.items():
                print()
                input(f"{name}->...")
                dev._write(cmd)
                # time.sleep(2)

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
            assert dev.query(Layouts_Dl24Hid.request.build(cmd=CmdsInts_Dl24Hid.getSetts))
            assert dev.send__cmd_arg(cmd=CmdsInts_Dl24Hid.getSetts, use_query=True)
            assert dev.query_setts()

            # assert dev.query(Layouts_Dl24Hid.request.build(cmd=CmdsInts_Dl24Hid.getMeas))
            # assert dev.send__cmd_arg(cmd=CmdsInts_Dl24Hid.getMeas, use_query=True)
            # assert dev.query_meas()


# ======================================================================================================================
