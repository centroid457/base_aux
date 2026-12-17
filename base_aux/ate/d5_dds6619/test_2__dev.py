import pytest
import time
from base_aux.ate.d5_dds6619.m2_dds6619 import Dds6619_SerialModbus


# ======================================================================================================================
class Test_Dds6619:
    def test_1__get_detected__first(self):
        with Dds6619_SerialModbus._get_detected__first() as dev:
            assert dev is not None
            print("-" * 100)
            dev.get_ids()

    # ------------------------------------------------------------------------------------------------------------------
    def test_2__meas(self):
        with Dds6619_SerialModbus._get_detected__first() as dev:
            assert dev is not None
            print("-" * 100)
            dev.get_meas()

    # ------------------------------------------------------------------------------------------------------------------
    def test_3__setts(self):
        with Dds6619_SerialModbus._get_detected__first() as dev:
            assert dev is not None
            print("-" * 100)
            dev.get_setts()

    # ==================================================================================================================
    def test_4__log_meas(self):
        with Dds6619_SerialModbus._get_detected__first() as dev:
            count = 0
            t0 = time.time()

            while True:
                count += 1
                print()
                print(f"-"*100)
                print(f"t[{count:03d}]={time.time()}")
                meas = dev.get_meas()
                print(f"energy={meas['energy_total_kWh']}  dt={time.time()-t0:.1f}s")
                time.sleep(60)


# ======================================================================================================================
