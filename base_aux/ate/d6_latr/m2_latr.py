from base_aux.ate.m1_devconn import DevConn_SerialText
from base_aux.aux_eq.m4_eq_valid3_derivatives import *
from base_aux.buses.d1_addresses.m1_addresses_serial import *


# ======================================================================================================================
class Latr_SerialTxt(DevConn_SerialText):
    NAME: str = "LATR"

    EOL = b"\r\n"
    BAUDRATE = 115200

    # ------------------------------------------------------------------------------------------------------------------
    def _check__last_cmd__success(
            self,
            rtimeout: float = None,
    ) -> bool | None:
        response = self._read(rtimeout=rtimeout)
        return isinstance(response, str) and "OK" in response

    def _validate_connection(self) -> bool:
        response = self.query_help()
        if not response or EqValid_ContainStrIc("Restart MCU and stay in bootloader") != response:
            print(f"[{self._address}]_validate_connection Fail [{response=}]")
            return False

        # final
        return True

    # ==================================================================================================================
    # USER METHs
    def query_help(self) -> None:
        return self._query__all(f"HELP")

    def reset(self) -> None:
        self._query__all(f"RST", rtimeout=6)   # without check OK!!!

    def set__relay(self, state: bool | Any) -> None:
        value = "ON" if bool(state) else "OFF"
        self._write(f"RELAY {value}")   # without check OK!!!

    def set__vout(self, value: int) -> bool:
        if not isinstance(value, (int, float)):
            raise Exception(f"incorrect {value=}")
        return self._write_w_validation(f"VOUT={value}", _retry=0, rtimeout=10)

    # GEN FIRST


# ======================================================================================================================
