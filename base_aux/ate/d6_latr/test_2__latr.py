import pytest
from base_aux.ate.d6_latr.m2_latr import Latr_SerialTxt


# ======================================================================================================================
class Test_Latr:
    def test_1__get_detected__first(self):
        with Latr_SerialTxt._get_detected__first() as dev:
            assert dev is not None
            # dev.get_ids()
            print(f"-" * 100)
            dev.get_ids_psu()

    # ------------------------------------------------------------------------------------------------------------------
    def test_2__relay1(self):
        with Ptb_SerialTxt._get_detected__first() as dev:
            assert dev is not None
            # for value in [
            #     0,
            #     1,
            # ]:
            #     dev.relay_pson(value)
            #     dev.relay_hv(value)
            #     dev.relay_ext12(value)
            #     dev.relay_extbus(value)

            for func in [
                # dev.relay_pson,
                dev.relay_hv,
                dev.relay_ext12,
                dev.relay_extbus,
            ]:
                print(f"-"*100)
                func(0)
                func(1)

    def test_2__relay2(self):
        with Ptb_SerialTxt._get_detected__first() as dev:
            assert dev is not None
            print(f"-" * 100)
            for value in [0, 100, 300, 400, 800, "BUS"]:
                dev.relay_load(value)

    # ------------------------------------------------------------------------------------------------------------------
    def test_3__check_bool(self):
        with Ptb_SerialTxt._get_detected__first() as dev:
            assert dev is not None
            print(f"-" * 100)

            for func in [
                dev.check__prsnt,
                dev.check__pwok,
                lambda: dev.check__hv_i(0),
                lambda: dev.check__hv_i(1),
            ]:
                assert isinstance(func(), bool)

    # ------------------------------------------------------------------------------------------------------------------
    def test_4__meas(self):
        with Ptb_SerialTxt._get_detected__first() as dev:
            assert dev is not None
            print(f"-" * 100)

            for func in [
                dev.meas__v12m,
                dev.meas__v12s,
                dev.meas__iin,
                dev.meas__iout,
                dev.meas__temp1,
            ]:
                print(f"result={func()}")

    # ------------------------------------------------------------------------------------------------------------------
    def test_5__psaddr(self):
        with Ptb_SerialTxt._get_detected__first() as dev:
            assert dev is not None
            print(f"-" * 100)

            for value in [
                "00", "01", "10", "11"
            ]:
                dev.set__psaddr(value)

    # ------------------------------------------------------------------------------------------------------------------
    def test_6__multylines(self):
        with Ptb_SerialTxt._get_detected__first() as dev:
            assert dev is not None
            print(f"-" * 100)

            dev.get__help()
            dev.get__status()


# ======================================================================================================================
