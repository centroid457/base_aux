import time
import serial
import pytest

from base_aux.ate.d3_aktakom_ael8430.m0_protocol import ProtocolScpi_Ael83xx
from base_aux.aux_eq.m4_eq_valid3_derivatives import *
from base_aux.buses.d1_addresses.m1_addresses_serial import *


# ======================================================================================================================
class AktakomAel8340_Serial:
    IDN_EQ: Base_EqValid = EqValid_ContainStrIc("Array,3754A")
    EOL: bytes = b"\r\n"
    BAUDRATE: int = 9600

    TIMEOUT_CONNECT: float = 1.0
    TIMEOUT_WRITE: float = 1.0
    # TIMEOUT_READ: float = 1.0   # нет такого!!!

    POST_WRITE_DELAY: float = 0.05

    _conn: serial.Serial = None
    _address: str
    idn: str | None = None

    def __init__(self, address: str):
        self._address = address
        self._mode_system = "CURR"

    # ==================================================================================================================
    @classmethod
    def _get_detected__first(cls) -> Self | None:
        for address in Addresses_Serial().ADDRESSES_CASHED:
            with cls(address) as dev:
                if dev is not None:
                    return dev
        print()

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
            print(f"[{self._address}]check_connected FAIL {exc!r}")
            return False

    def _connect(self, timeout: float = None) -> bool:
        try:
            print(f"[{self._address}]_connect TRY")
            self._conn = serial.Serial(
                self._address,
                baudrate=self.BAUDRATE,
                timeout=timeout or self.TIMEOUT_CONNECT,
                write_timeout=self.TIMEOUT_WRITE,
            )
            print(f"[{self._address}]_connect SUCCESS")
            # self._conn.open() # SerialException('Port is already open.')

            if not self._validate_connection():
                raise Exception(f"[{self._address}]_connection NOT VALIDATED")

            return True
        except Exception as exc:
            print(f"[{self._address}]_connect FAIL {exc!r}")

        return False

    def _disconnect(self) -> None:
        self.idn = None
        if self._conn:
            self._conn.close()

    def _validate_connection(self) -> bool:
        idn = self._query(ProtocolScpi_Ael83xx.IDN)
        if idn and self.IDN_EQ == idn:
            print(f"[{self._address}]_validate_connection OK [{idn=}]")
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

            print(f"[{self._address}]_write TRY [{data_bytes.hex(':').upper()}]")
            result = self._conn.write(data_bytes)
            print(f"[{self._address}]_write OK {result=}")
            time.sleep(_post_delay)
            return result

        except Exception as exc:
            print(f"[{self._address}]_write FAIL {exc!r}")
            return 0

    def _read(self) -> str | None:
        print(f"[{self._address}]_read TRY")
        result = None

        try:
            result_bytes = self._conn.readline()
            print(f"[{self._address}]_read bytes[{result_bytes}]")
            result = result_bytes.decode().strip()
            print(f"[{self._address}]_read str[{result}]")
        except Exception as exc:
            print(f"[{self._address}]_write FAIL {exc!r}")

        return result

    # ------------------------------------------------------------------------------------------------------------------
    def _check__last_cmd__success(self) -> bool | None:
        if not self._write(ProtocolScpi_Ael83xx.ERR):
            return

        response = self._read()
        return response == '+0,"No error"'

    # ------------------------------------------------------------------------------------------------------------------
    def _write_w_validation(self, data: str, _post_write_delay: float | None = None, _retry: int = 3, _retry_timeout: float = 1) -> bool | None:
        for i in range(_retry):
            print()
            if self._write(data, _post_write_delay):
                if self._check__last_cmd__success():
                    return True

            time.sleep(_retry_timeout)

    def _query(self, data: str, _post_write_delay: float | None = None, _retry: int = 3, _retry_timeout: float = 1, *, func_result: Callable[[str | None], Any | None] = None) -> str | None:
        for i in range(_retry):
            print()
            if self._write(data, _post_write_delay):
                result = self._read()
                if result is not None:
                    if func_result:
                        return func_result(result)
                    else:
                        return result

            time.sleep(_retry_timeout)

    def _query_float(self, *args, **kwargs) -> str | None:
        kwargs['func_result'] = float
        return self._query(*args, **kwargs)

    # ==================================================================================================================
    # USER METHs
    def get_ids(self) -> dict[str, str]:
        result = dict()
        result['IDN'] = self._query(ProtocolScpi_Ael83xx.IDN)
        result['VER_SCPI'] = self._query(ProtocolScpi_Ael83xx.VER_SCPI)
        result['VER_HARD'] = self._query(ProtocolScpi_Ael83xx.VER_HARD)
        return result

    # ------------------------------------------------------------------------------------------------------------------
    def reset_defaults(self) -> bool:
        return self._write_w_validation(ProtocolScpi_Ael83xx.RST)

    def beep(self) -> bool:
        return self._write_w_validation(ProtocolScpi_Ael83xx.BEEP)

    def selftest(self) -> bool:
        result = self._query(ProtocolScpi_Ael83xx.SELFTEST, func_result=int)
        return result == 0

    # ------------------------------------------------------------------------------------------------------------------
    def control_lock(self, local: bool = None, remote: bool = None, rwlock: bool = None) -> bool:
        if local is not None:
            if not self._write_w_validation(ProtocolScpi_Ael83xx.LOCAL): return False

        if remote:
            if not self._write_w_validation(ProtocolScpi_Ael83xx.REMOTE): return False

        if rwlock:
            if not self._write_w_validation(ProtocolScpi_Ael83xx.RWLOCK): return False

        # final ------
        return True

    # ------------------------------------------------------------------------------------------------------------------
    def control_ocp(self, lev: float = None, delay: float = None, state: bool = None, clear: bool = None) -> bool:
        if lev is not None:
            if not self._write_w_validation(ProtocolScpi_Ael83xx.OCP_LEV.format(lev)): return False

        if delay is not None:
            if not self._write_w_validation(ProtocolScpi_Ael83xx.OCP_DELAY.format(delay)): return False

        if state is not None:
            if not self._write_w_validation(ProtocolScpi_Ael83xx.OCP_STATE.format(state)): return False

        if clear:
            if not self._write_w_validation(ProtocolScpi_Ael83xx.OCP_CLR): return False

        # final ------
        return True

    # ------------------------------------------------------------------------------------------------------------------
    def control_onoff(self, state: bool | int) -> bool:
        return self._write_w_validation(ProtocolScpi_Ael83xx.INP_STATE.format(1 if state else 0))

    # ------------------------------------------------------------------------------------------------------------------
    def measure_a(self) -> float | None:
        return self._query_float(ProtocolScpi_Ael83xx.MEAS_CURR)

    def measure_v(self) -> float | None:
        return self._query_float(ProtocolScpi_Ael83xx.MEAS_VOLT)

    def measure_r(self) -> float | None:
        return self._query_float(ProtocolScpi_Ael83xx.MEAS_RES)

    def measure_p(self) -> float | None:
        return self._query_float(ProtocolScpi_Ael83xx.MEAS_POW)

    # ------------------------------------------------------------------------------------------------------------------
    def control_mode(
            self,
            mode: str = None,
            func: str = None,

            lim: float = None,
            lev: float = None,
            slewp: float = None,
            slewn: float = None,

            trig_lev: float = None,
            trig_tlev: float = None,
    ) -> bool | NoReturn:
        # MODE ---------------------------------------------
        if mode is not None:
            mode = mode.upper()
            if mode.startswith("CC"):
                mode_system = 'CURR'
            elif mode.startswith("CV"):
                mode_system = 'VOLT'
            elif mode.startswith("CR"):
                mode_system = 'RES'
            elif mode.startswith("CP"):
                mode_system = 'POW'

            self._mode_system = mode_system

            if mode not in ProtocolScpi_Ael83xx.MODE_VARIANTS:
                raise Exception(f"{mode=}! {ProtocolScpi_Ael83xx.MODE_VARIANTS}")

            if not self._write_w_validation(ProtocolScpi_Ael83xx.MODE.format(mode)): return False

        # ---------------------------------------------
        if func is not None:
            if not self._write_w_validation(ProtocolScpi_Ael83xx.FUNC.format(func)): return False

        # values ---------------------------------------------
        if lim is not None:
            if not self._write_w_validation(ProtocolScpi_Ael83xx.MODE_LIM.format(self._mode_system, lim)): return False
        if lev is not None:
            if not self._write_w_validation(ProtocolScpi_Ael83xx.MODE_LEV.format(self._mode_system, lim)): return False

        if slewp is not None:
            if not self._write_w_validation(ProtocolScpi_Ael83xx.MODE_SLEQ_P.format(self._mode_system, slewp)): return False
        if slewn is not None:
            if not self._write_w_validation(ProtocolScpi_Ael83xx.MODE_SLEQ_N.format(self._mode_system, slewn)): return False

        if trig_lev is not None:
            if not self._write_w_validation(ProtocolScpi_Ael83xx.MODE_TRIG_LEV.format(self._mode_system, trig_lev)): return False
        if trig_tlev is not None:
            if not self._write_w_validation(ProtocolScpi_Ael83xx.MODE_TRIG_TLEV.format(self._mode_system, trig_tlev)): return False

        # final ------
        return True

    # ------------------------------------------------------------------------------------------------------------------
    def control_trig(self, source: str = None, delay: float = None, call: bool = None) -> bool | NoReturn:
        if source is not None:
            if not self._write_w_validation(ProtocolScpi_Ael83xx.TRIG_SOUR.format(source)): return False

        if delay is not None:
            if not self._write_w_validation(ProtocolScpi_Ael83xx.TRIG_DEL.format(delay)): return False

        if call:
            if not self._write_w_validation(ProtocolScpi_Ael83xx.TRIG_CALL): return False

        # final ------
        return True


# ======================================================================================================================
class Test1:
    def test1__get_detected__first(self):
        dev = AktakomAel8340_Serial._get_detected__first()
        assert dev is not None

    def test2__values(self):
        dev = AktakomAel8340_Serial._get_detected__first()
        assert dev is not None
        dev.measure_a()
        dev.measure_v()
        dev.measure_r()
        dev.measure_p()


# ======================================================================================================================
class Test0_Examples:
    def test1__show_common(self):
        with AktakomAel8340_Serial("COM3") as dev:
            # 1. Инициализация
            dev._write_w_validation("*RST")
            dev._write_w_validation("*CLS")
            print(dev._query("*IDN?"))

            # 2. Режим стабилизации тока (CC), 2 А
            dev._write_w_validation("SOUR:MODE CURR")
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
        with AktakomAel8340_Serial("COM3") as dev:
            # пример использования триггера
            dev._write_w_validation("SOUR:MODE CURR")
            dev._write_w_validation("CURR:LEV 1.0")          # базовый 1 А
            dev._write_w_validation("CURR:LEV:TRIG 5.0")     # триггерный 5 А   (CURR_TRIG)
            dev._write_w_validation("CURR:TLEV 0.001")       # держать 1 мс    (CURR_TLEV)
            dev._write_w_validation("TRIG:SOUR IMM")         # источник — программный
            dev._write_w_validation("TRIG:DEL 0")            # без задержки
            dev._write_w_validation("INP ON")                # нагрузка на базовом 1 А
            time.sleep(0.1)
            dev._write_w_validation("TRIG:IMM")              # ВЫСТРЕЛ: 1 А → 5 А на 1 мс → 1 А


# ======================================================================================================================
