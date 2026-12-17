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
            assert dev.get_setts()
            assert dev.get_meas()

    def test3__user_methods_1__on_off(self):
        with AtorchDl24Hid() as dev:
            for _ in range(2):
                dev.set_on()
                time.sleep(1)
                dev.set_off()
                time.sleep(1)
            # input(f"...")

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

    def test3__user_methods_3__values(self):
        with AtorchDl24Hid() as dev:
            # TARGET
            for value in [1.1, 1.2, 1.3]:
                time.sleep(1)
                dev.set_target(value)
                assert dev.get_setts()

            # UVP
            for value in [1.1, 1.2]:
                time.sleep(1)
                dev.set_uvp(value)
                assert dev.get_setts()

            # OVP/UCP - will not work!
            for value in [1.1, 1.2 ]:
                time.sleep(1)
                with pytest.raises(Exception):
                    dev.set_ovp(value)    # ---
                with pytest.raises(Exception):
                    dev.set_ucp(value)    # ---
                assert dev.get_setts()

            # OCP
            for value in [1.1, 1.2 ]:
                time.sleep(1)
                dev.set_ocp(value)
                assert dev.get_setts()

            # OPP
            for value in [1.1, 155, 185]:
                time.sleep(1)
                dev.set_opp(value)
                assert dev.get_setts()

            # OTP_EXT
            for value in [50, 75]:
                time.sleep(1)
                dev.set_otp_ext(value)
                assert dev.get_setts()

            # OTP_MOS
            for value in [50, 100]:
                time.sleep(1)
                dev.set_otp_mos(value)
                assert dev.get_setts()

    def test4__time_disch(self):
        with AtorchDl24Hid() as dev:
            for value in [1, 8, 50]:
                time.sleep(1)
                dev.set_time_disch_m(value)
                time.sleep(1)
                assert dev.get_setts()

    def test4__lang(self):
        with AtorchDl24Hid() as dev:
            for value in [1, 2, 3, 4]:
                time.sleep(1)
                dev.set__lang(value)
                time.sleep(1)
                assert dev.get_setts()

    def test4__bright_dislay(self):
        with AtorchDl24Hid() as dev:
            for value in [1, 3, 6, 9]:
                time.sleep(1)
                dev.set__bright_display(value)
                time.sleep(1)
                assert dev.get_setts()

    def test4__bright_standby(self):
        with AtorchDl24Hid() as dev:
            for value in [1, 3, 6, 9]:
                time.sleep(1)
                dev.set__bright_standby(value)
                time.sleep(1)
                assert dev.get_setts()

    def test4__time_standby_enter(self):
        with AtorchDl24Hid() as dev:
            for value in [10, 60, 100]:
                time.sleep(1)
                dev.set__time_standby_enter(value)
                time.sleep(1)
                assert dev.get_setts()


# ======================================================================================================================
