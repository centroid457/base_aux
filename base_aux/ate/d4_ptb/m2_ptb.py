import pytest
import json

# from base_aux.ate.d3_aktakom_ael8430.m1_protocol import ProtocolScpi_Ael83xx
from base_aux.ate.m1_devconn import DevConn_Serial
from base_aux.aux_eq.m4_eq_valid3_derivatives import *
from base_aux.buses.d1_addresses.m1_addresses_serial import *


# ======================================================================================================================
class Ptb_Serial(DevConn_Serial):
    NAME: str = "PTB"
    ADDR: int | None = None

    EOL = b"\n"
    BAUDRATE = 115200

    def __init__(self, *args, addr: int = None, **kwargs):
        if addr is not None:
            self.ADDR = addr

        super().__init__(*args, **kwargs)

    # ------------------------------------------------------------------------------------------------------------------
    def _fix_prefix(self, data: str) -> str:
        if not data.startswith("*:"):
            data = f"{self.NAME}:{self.ADDR}:{data}"
        return data

    def _write(self, data: str, _post_delay: float | None = None) -> int:
        return super()._write(self._fix_prefix(data), _post_delay)

    # ------------------------------------------------------------------------------------------------------------------
    def _check__last_cmd__success(self) -> bool | None:
        response = self._read()
        return isinstance(response, str) and "OK" in response

    def _validate_connection(self) -> bool:
        name = self._query(f"*:get NAME")
        if not name or EqValid_EQ_StrIc(self.NAME) != name:
            print(f"[{self._address}]_validate_connection Fail [{self.NAME=}/{name=}]")
            return False

        addr = self._query(f"*:get ADDR")
        if self.ADDR is None:
            self.ADDR = addr
        else:
            if not addr or EqValid_NumParsedSingle_EQ(self.ADDR) != addr:
                print(f"[{self._address}]_validate_connection Fail [{self.ADDR=}/{addr=}]")
                return False

        # final
        return True

    def get_ids(self) -> dict[str, str]:
        result = dict()
        result['NAME'] = self._query(f"*:get NAME")
        result['ADDR'] = int(self._query(f"*:get ADDR"))
        result['FW'] = self._query(f"*:get FW")
        result['MODEL'] = self._query(f"*:get MODEL")
        print(json.dumps(result, indent=2))
        return result

    # ==================================================================================================================
    # USER METHs

    # ------------------------------------------------------------------------------------------------------------------
    def get__help(self) -> str:
        return self._query(f"get HELP")     # fixme: use query lines!!!!

    def get__status(self) -> str:
        return self._query(f"get STATUS")     # fixme: use query lines!!!!

    # ------------------------------------------------------------------------------------------------------------------
    def relay_pson(self, state: bool | Any = True) -> bool:
        state = "ON" if bool(state) else "OFF"
        return self._write_w_validation(f"set PSON={state}")

    def relay_hv(self, state: bool | Any = True) -> bool:
        state = "ON" if bool(state) else "OFF"
        return self._write_w_validation(f"set HV={state}")

    def relay_ext12(self, state: bool | Any = True) -> bool:
        state = "ON" if bool(state) else "OFF"
        return self._write_w_validation(f"set EXT12={state}")

    def relay_extbus(self, state: bool | Any = True) -> bool:
        state = "ON" if bool(state) else "OFF"
        return self._write_w_validation(f"set EXTBUS={state}")

    def relay_load(self, value: int | str = 0) -> bool | NoReturn:
        if EqValid_EQ_StrIc(0, 100, 300, 400, 800, "BUS") != value:
            raise Exception(f"incorrect {value=}")

        return self._write_w_validation(f"set LOAD={value}")

    # ------------------------------------------------------------------------------------------------------------------
    def check__prsnt(self) -> bool:
        return self._query_bool(f"get PRSNT")

    def check__pwok(self) -> bool:
        return self._query_bool(f"get PWOK")

    def check__hv_i(self, index: int) -> bool | NoReturn:
        if index not in [0, 1]:
            raise Exception(f"incorrect {index=}")
        return self._query_bool(f"get HV{index}")

    # ------------------------------------------------------------------------------------------------------------------
    def meas__v12m(self) -> float | None:
        return self._query_float(f"get V12M")

    def meas__v12s(self) -> float | None:
        return self._query_float(f"get V12S")

    def meas__iin(self) -> float | None:
        return self._query_float(f"get IIN")

    def meas__iout(self) -> float | None:
        return self._query_float(f"get IOUT")

    def meas__temp1(self) -> float | None:
        return self._query_float(f"get TEMP1")


# ======================================================================================================================
class Test1:
    def test1__get_detected__first(self):
        with Ptb_Serial._get_detected__first() as dev:
            assert dev is not None
            dev.get_ids()

            dev.relay_pson()
            dev.relay_hv()
            dev.relay_ext12()
            dev.relay_extbus()


# ======================================================================================================================
