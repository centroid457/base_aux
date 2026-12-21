import time

import pytest
from base_aux.ate.d6_latr.m2_latr import Latr_SerialTxt


# ======================================================================================================================
class Test_Latr:
    def test_1__get_detected__first(self):
        with Latr_SerialTxt.get_detected__first() as dev:
            assert dev is not None
            print(f"-" * 100)

    # ------------------------------------------------------------------------------------------------------------------
    def test_2__relay(self):
        with Latr_SerialTxt.get_detected__first() as dev:
            assert dev is not None
            print(f"-" * 100)
            dev.set__relay(1)
            time.sleep(1)
            dev.set__relay(0)
            print(f"-" * 100)

    # ------------------------------------------------------------------------------------------------------------------
    def test_3__vout(self):
        with Latr_SerialTxt.get_detected__first() as dev:
            assert dev is not None
            print(f"-" * 100)
            for value in [100, 200, 300]:
                dev.set__vout(value)
                time.sleep(1)
            print(f"-" * 100)

    # ------------------------------------------------------------------------------------------------------------------
    def test_4__RST(self):
        with Latr_SerialTxt.get_detected__first() as dev:
            assert dev is not None
            print(f"-" * 100)
            dev.reset()
            time.sleep(1)
            assert dev.query_help()
            print(f"-" * 100)


# ======================================================================================================================
