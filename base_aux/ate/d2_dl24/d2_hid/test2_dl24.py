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

    def test2__query__meas_setts__parse(self):
        with AtorchDl24Hid() as dev:
            assert dev._query(Layouts_Dl24Hid.request_int8.build(cmd=CmdsInts_Dl24Hid.getSetts))
            assert dev._send__cmd_arg(cmd=CmdsInts_Dl24Hid.getSetts, use_query=True)
            assert dev.get_setts()

            # assert dev.query(Layouts_Dl24Hid.request_int8.build(cmd=CmdsInts_Dl24Hid.getMeas))
            # assert dev.send__cmd_arg(cmd=CmdsInts_Dl24Hid.getMeas, use_query=True)
            # assert dev.query_meas()

    def test3__user_methods_1__on_off(self):
        with AtorchDl24Hid() as dev:
            for _ in range(2):
                dev.set_on()
                time.sleep(1)
                dev.set_off()
                time.sleep(1)
            input(f"...")

    def test3__user_methods_2__modes(self):
        with AtorchDl24Hid() as dev:
            dev.set_modeCC()
            time.sleep(1)
            dev.set_modeCV()
            time.sleep(1)
            dev.set_modeCR()
            time.sleep(1)
            dev.set_modeCP()

            time.sleep(1)
            dev.set_modeCC()

    def test3__user_methods_3__floats(self):
        with AtorchDl24Hid() as dev:
            for value in [1.1, 1.2, 1.3]:
                time.sleep(1)
                # dev.set_target(value)
                dev.set_uvp(value)


# ======================================================================================================================
