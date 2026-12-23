import time
import pytest
from base_aux.ate.d3_aktakom_ael8430.m2_ael8430 import AktakomAel8340_SerialTextScpi


# ======================================================================================================================
class Test_Aktakom:
    def test_1__get_detected__first(self):
        with AktakomAel8340_SerialTextScpi.get_detected__first() as dev:
            assert dev is not None
            print(f"-" * 100)
            dev.beep()

    def test_2__get_ids(self):
        with AktakomAel8340_SerialTextScpi.get_detected__first() as dev:
            assert dev is not None
            print(f"-" * 100)

            print(f"{dev._query__all('*IDN?;SYST:VERS?')=}")
            dev.beep()

    def test_2__several_(self):
        with AktakomAel8340_SerialTextScpi.get_detected__first() as dev:
            assert dev is not None
            print(f"-" * 100)

            print(f"{dev.get_ids()=}")
            dev.beep()

    def test_3__meas(self):
        with AktakomAel8340_SerialTextScpi.get_detected__first() as dev:
            assert dev is not None
            print(f"-" * 100)

            print(f"{dev.measure_a()=}")
            print(f"{dev.measure_v()=}")
            print(f"{dev.measure_r()=}")
            print(f"{dev.measure_p()=}")

            print(f"-" * 100)
            dev.beep()

    @pytest.mark.parametrize("kwargs", [
        dict(remote=True),
        dict(rwlock=True),
        dict(local=True),
    ])
    def test_4__locks(self, kwargs):
        with AktakomAel8340_SerialTextScpi.get_detected__first() as dev:
            assert dev is not None
            print(f"-" * 100)

            print(f"select {kwargs=}")
            assert dev.control_lock(**kwargs)
            assert dev.beep()
            input("press Enter! ...")

    @pytest.mark.parametrize("kwargs", [
        # FIXME: ВНЕСТИ ТЕ ЗНАЧЕНИЯ ЧТО ЕСТЬ СЕЙЧАС ДЛЯ СОХРАНЕНИЯ!!! И ПРОВЕРИТЬ реальную защиту и отключение
        dict(lev=8),
        dict(delay=2),
        dict(state=True),
        dict(clear=True),
    ])
    def test_5__ocp(self, kwargs):
        with AktakomAel8340_SerialTextScpi.get_detected__first() as dev:
            assert dev is not None
            print(f"-" * 100)

            print(f"select {kwargs=}")
            assert dev.control_ocp(**kwargs)
            assert dev.beep()
            input("press Enter! ...")


# ======================================================================================================================
# ======================================================================================================================
# ======================================================================================================================
# ======================================================================================================================
# ======================================================================================================================
# ======================================================================================================================
class Test0_Examples:
    def test1__show_common(self):
        with AktakomAel8340_SerialTextScpi("COM3") as dev:
            # 1. Инициализация
            dev._write_w_validation("*RST")
            dev._write_w_validation("*CLS")
            print(dev._query("*IDN?"))

            # 2. Режим стабилизации тока (CC), 2 А
            dev._write_w_validation("SOUR:SOURCE_MODE CURR")
            dev._write_w_validation("CURR:LIM 5.0")
            dev._write_w_validation("CURR:LEV 2.0")
            dev._write_w_validation("CURR:SLEW:POS 1.0")
            dev._write_w_validation("CURR:SLEW:NEG 1.0")

            # 3. Защита по току 4.5 А, задержка 10 мс
            dev._write_w_validation("CURR:PROT:LEV 4.5")
            dev._write_w_validation("CURR:PROT:DEL 0.01")
            dev._write_w_validation("CURR:PROT:STAT ON")

            # 4. Включить нагрузку
            dev._write_w_validation("INP ON")
            time.sleep(0.2)

            # 5. Измерения
            print("I =", dev._query("MEAS:CURR?"), "A")
            print("V =", dev._query("MEAS:VOLT?"), "V")
            print("P =", dev._query("MEAS:POW?"), "W")

            # 6. Выключить
            dev._write_w_validation("INP OFF")
            print(dev._query("SYST:ERR?"))

    # ==================================================================================================================
    def test2__show_trigger(self):
        with AktakomAel8340_SerialTextScpi("COM3") as dev:
            # пример использования триггера
            dev._write_w_validation("SOUR:SOURCE_MODE CURR")
            dev._write_w_validation("CURR:LEV 1.0")          # базовый 1 А
            dev._write_w_validation("CURR:LEV:TRIG 5.0")     # триггерный 5 А   (CURR_TRIG)
            dev._write_w_validation("TRIG:SOUR IMM")         # источник — программный
            dev._write_w_validation("TRIG:DEL 0")            # без задержки
            dev._write_w_validation("INP ON")                # нагрузка на базовом 1 А
            time.sleep(0.1)
            dev._write_w_validation("INIT")                  # инициализация перез запуском
            dev._write_w_validation("TRIG:IMM")              # ВЫСТРЕЛ: 1 А → 5 А
            time.sleep(0.1)
            dev._write_w_validation("ABORT")                  # инициализация перез запуском

            """
ABORT
This command only affects the trigger fuction. It clears all pending trigger settings, all pending trigger operation in
transient or sequence test. It causes the trigger system return to the idel status. It also resets the WTG Bit of the
Operation Condition Register.
Command Syntax: ABORt

Example: 
    SOURCE_MODE CCH        Set the electronic load to enter into CCH mode;
    CURR:TRIG 4     Set the trigger current value to 4A;
    INIT            Perform a trigger initialization;
    CURR:TRIG?      Query the trigger current level;
        4.000E+0 The returned value is 4A;
    TRIG            Send a trigger signal to conduct a trigger operation;
                    The immediate current level is 4A;
    CURR:TRIG 6     Set the trigger current level to 6A;
    INIT            Perform a trigger initialization;
    ABOR            Abort all peding trigger settings and return the trigger system to the idle status;
    CURR:TRIG?      Query the trigger current level;
        4.000E+0 The returned value is still 4A
    TRIG            Send a trigger signal to conduct a trigger operation;
        The trigger current value cannot be trigger and is needed to be reset
            """


# ======================================================================================================================
