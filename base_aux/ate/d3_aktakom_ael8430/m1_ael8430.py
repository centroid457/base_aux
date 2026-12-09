import time
import serial
import pytest

from base_aux.ate.d3_aktakom_ael8430.m0_protocol import ProtocolScpi_Ael83xx


# ======================================================================================================================
class AktakomAel8340_Serial:
    _conn: serial.Serial
    _address: str

    EOL: bytes = b"\r\n"
    BAUDRATE: int = 9600

    POST_WRITE_DELAY: float = 0.05

    def __init__(self, address: str):
        self._address = address

    # -----------------------------------------------------------------------------------------------------------------
    def __enter__(self):
        self._connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self._disconnect()

    # -----------------------------------------------------------------------------------------------------------------
    def _connect(self) -> bool:
        result = False
        try:
            print(f"_connect TRY")
            self._conn = serial.Serial(self._address, baudrate=self.BAUDRATE, timeout=2)
            print(f"_connect SUCCESS")

            if not self._validate_connection():
                raise Exception(f"_connection NOT VALIDATED")

            # print(f'{self._conn.manufacturer=}')
            # print(f'{self._conn.product=}')
            # print(f'{self._conn.serial=}')

            result = True
        except Exception as exc:
            print(f"_connect FAIL {exc!r}")

        if result:
            pass
        return result

    def _disconnect(self) -> None:
        if self._conn:
            self._conn.close()

    def _validate_connection(self) -> bool:
        pass
        # TODO: FINISH
        # TODO: FINISH
        # TODO: FINISH
        # TODO: FINISH

    # ------------------------------------------------------------------------------------------------------------------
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
    def send_cmd(self, data: str, _post_write_delay: float | None = None, _retry: int = 5, _retry_timeout: float = 1) -> bool:
        pass
        # TODO: FINISH
        # TODO: FINISH
        # TODO: FINISH
        # TODO: FINISH
        # TODO: FINISH
        # TODO: FINISH
        # TODO: FINISH
        # TODO: FINISH
        # TODO: FINISH
        # TODO: FINISH

    def query(self, data: str, _post_write_delay: float | None = None, _retry: int = 5, _retry_timeout: float = 1) -> str | None:
        for i in range(_retry):
            print()
            if self._write(data, _post_write_delay):
                result = self._read()
                if result:
                    return result

            time.sleep(_retry_timeout)


# ======================================================================================================================
def test1__show_base():
    with AktakomAel8340_Serial("COM3") as dev:
        # 1. Инициализация
        dev.send_cmd("*RST")
        dev.send_cmd("*CLS")
        print(dev.query("*IDN?"))

        # 2. Режим стабилизации тока (CC), 2 А
        dev.send_cmd("SOUR:MODE CURR")
        dev.send_cmd("CURR:LIM 5.0")
        dev.send_cmd("CURR:LEV 2.0")
        dev.send_cmd("CURR:SLEW:POS 1.0")
        dev.send_cmd("CURR:SLEW:NEG 1.0")

        # 3. Защита по току 4.5 А, задержка 10 мс
        dev.send_cmd("CURR:PROT:LEV 4.5")
        dev.send_cmd("CURR:PROT:DEL 0.01")
        dev.send_cmd("CURR:PROT:STAT ON")

        # 4. Включить нагрузку
        dev.send_cmd("INP ON")
        time.sleep(0.2)

        # 5. Измерения
        print("I =", dev.query("MEAS:CURR?"), "A")
        print("V =", dev.query("MEAS:VOLT?"), "V")
        print("P =", dev.query("MEAS:POW?"),  "W")

        # 6. Выключить
        dev.send_cmd("INP OFF")
        print(dev.query("SYST:ERR?"))


# ======================================================================================================================
def test2__show_trigger():
    with AktakomAel8340_Serial("COM3") as dev:
        # пример использования триггера
        dev.send_cmd("SOUR:MODE CURR")
        dev.send_cmd("CURR:LEV 1.0")          # базовый 1 А
        dev.send_cmd("CURR:LEV:TRIG 5.0")     # триггерный 5 А   (CURR_TRIG)
        dev.send_cmd("CURR:TLEV 0.001")       # держать 1 мс    (CURR_TLEV)
        dev.send_cmd("TRIG:SOUR IMM")         # источник — программный
        dev.send_cmd("TRIG:DEL 0")            # без задержки
        dev.send_cmd("INP ON")                # нагрузка на базовом 1 А
        time.sleep(0.1)
        dev.send_cmd("TRIG:IMM")              # ВЫСТРЕЛ: 1 А → 5 А на 1 мс → 1 А


# ======================================================================================================================
