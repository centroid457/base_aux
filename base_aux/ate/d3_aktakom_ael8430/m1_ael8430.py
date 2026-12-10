import time
import serial
import pytest

from base_aux.ate.d3_aktakom_ael8430.m0_protocol import ProtocolScpi_Ael83xx
from base_aux.aux_eq.m4_eq_valid3_derivatives import *


# ======================================================================================================================
class AktakomAel8340_Serial:
    IDN_EQ: Base_EqValid = EqValid_ContainStrIc("Array,3754A")
    EOL: bytes = b"\r\n"
    BAUDRATE: int = 9600

    POST_WRITE_DELAY: float = 0.05

    _conn: serial.Serial
    _address: str
    idn: str | None = None

    def __init__(self, address: str):
        self._address = address

    # ==================================================================================================================
    def __enter__(self) -> Self | None:
        if self._connect():
            return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self._disconnect()

    # -----------------------------------------------------------------------------------------------------------------
    def check_connected(self) -> bool:
        try:
            return self._conn.is_open
        except Exception as exc:
            print(f"check_connected FAIL {exc!r}")
            return False

    def _connect(self) -> bool:
        try:
            print(f"_connect TRY")
            self._conn = serial.Serial(self._address, baudrate=self.BAUDRATE, timeout=2)
            print(f"_connect SUCCESS")
            self._conn.open()

            if not self._validate_connection():
                raise Exception(f"_connection NOT VALIDATED")

            return True
        except Exception as exc:
            print(f"_connect FAIL {exc!r}")

        return False

    def _disconnect(self) -> None:
        self.idn = None
        if self._conn:
            self._conn.close()

    def _validate_connection(self) -> bool:
        idn = self.query(ProtocolScpi_Ael83xx.IDN)
        if idn and self.IDN_EQ == idn:
            print(f"_validate_connection OK [{idn=}]")
            self.idn = idn
            return True

        return False

    # ==================================================================================================================
    def _write(self, data: str, _post_delay: float | None = None) -> int:
        if not data:
            return True

        _post_delay = _post_delay or self.POST_WRITE_DELAY

        try:
            data_bytes = data.encode() + self.EOL

            print(f"_write TRY [{data_bytes.hex(':').upper()}]")
            result = self._conn.write(data_bytes)
            print(f"_write OK {result=}")
            time.sleep(_post_delay)
            return result

        except Exception as exc:
            print(f"_write FAIL {exc!r}")
            return 0

    def _read(self, timeout: int = 2000) -> str | None:
        print(f"_read TRY {timeout=}")
        result = None

        try:
            result_bytes = self._conn.readline()
            print(f"_read bytes[{result_bytes}]")
            result = result_bytes.decode().strip()
            print(f"_read str[{result}]")
        except Exception as exc:
            print(f"_write FAIL {exc!r}")

        return result

    # ------------------------------------------------------------------------------------------------------------------
    def _check__last_cmd__success(self, timeout: int = 2000) -> bool | None:
        if not self._write(ProtocolScpi_Ael83xx.ERR):
            return

        response = self._read(timeout)
        return response == '+0,"No error"'

    # ------------------------------------------------------------------------------------------------------------------
    def write_w_validation(self, data: str, _post_write_delay: float | None = None, _retry: int = 3, _retry_timeout: float = 1) -> bool | None:
        for i in range(_retry):
            print()
            if self._write(data, _post_write_delay):
                if self._check__last_cmd__success():
                    return True

            time.sleep(_retry_timeout)

    def query(self, data: str, _post_write_delay: float | None = None, _retry: int = 3, _retry_timeout: float = 1) -> str | None:
        for i in range(_retry):
            print()
            if self._write(data, _post_write_delay):
                result = self._read()
                if result:
                    return result

            time.sleep(_retry_timeout)

    # ==================================================================================================================


# ======================================================================================================================
class Test0_Examples:
    def test1__show_common(self):
        with AktakomAel8340_Serial("COM3") as dev:
            # 1. Инициализация
            dev.write_w_validation("*RST")
            dev.write_w_validation("*CLS")
            print(dev.query("*IDN?"))

            # 2. Режим стабилизации тока (CC), 2 А
            dev.write_w_validation("SOUR:MODE CURR")
            dev.write_w_validation("CURR:LIM 5.0")
            dev.write_w_validation("CURR:LEV 2.0")
            dev.write_w_validation("CURR:SLEW:POS 1.0")
            dev.write_w_validation("CURR:SLEW:NEG 1.0")

            # 3. Защита по току 4.5 А, задержка 10 мс
            dev.write_w_validation("CURR:PROT:LEV 4.5")
            dev.write_w_validation("CURR:PROT:DEL 0.01")
            dev.write_w_validation("CURR:PROT:STAT ON")

            # 4. Включить нагрузку
            dev.write_w_validation("INP ON")
            time.sleep(0.2)

            # 5. Измерения
            print("I =", dev.query("MEAS:CURR?"), "A")
            print("V =", dev.query("MEAS:VOLT?"), "V")
            print("P =", dev.query("MEAS:POW?"),  "W")

            # 6. Выключить
            dev.write_w_validation("INP OFF")
            print(dev.query("SYST:ERR?"))

    # ==================================================================================================================
    def test2__show_trigger(self):
        with AktakomAel8340_Serial("COM3") as dev:
            # пример использования триггера
            dev.write_w_validation("SOUR:MODE CURR")
            dev.write_w_validation("CURR:LEV 1.0")          # базовый 1 А
            dev.write_w_validation("CURR:LEV:TRIG 5.0")     # триггерный 5 А   (CURR_TRIG)
            dev.write_w_validation("CURR:TLEV 0.001")       # держать 1 мс    (CURR_TLEV)
            dev.write_w_validation("TRIG:SOUR IMM")         # источник — программный
            dev.write_w_validation("TRIG:DEL 0")            # без задержки
            dev.write_w_validation("INP ON")                # нагрузка на базовом 1 А
            time.sleep(0.1)
            dev.write_w_validation("TRIG:IMM")              # ВЫСТРЕЛ: 1 А → 5 А на 1 мс → 1 А


# ======================================================================================================================
