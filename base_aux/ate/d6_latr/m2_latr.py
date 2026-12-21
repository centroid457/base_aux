from base_aux.ate.m1_devconn import DevConn_SerialText
from base_aux.aux_eq.m4_eq_valid3_derivatives import *
from base_aux.buses.d1_addresses.m1_addresses_serial import *


# ======================================================================================================================
class Latr_SerialTxt(DevConn_SerialText):
    NAME: str = "LATR"

    EOL = b"\n"
    BAUDRATE = 115200

    def _check__last_cmd__success(
            self,
            rtimeout: float = None,
    ) -> bool | None:
        response = self._read(rtimeout=rtimeout)
        return isinstance(response, str) and "OK" in response

    # ==================================================================================================================
    # USER METHs
    def reset(self) -> None:
        self._write(f"RST")   # without check OK!!!
        self._conn.read_until(b"SET Vout default voltage 230V")

    def set__relay(self, state: bool) -> None:
        value = "ON" if bool(state) else "OFF"
        self._write(f"RELAY {value}")   # without check OK!!!

    def set__vout(self, value: int) -> bool:
        if not isinstance(value, (int, float)):
            raise Exception(f"incorrect {value=}")
        return self._write_w_validation(f"VOUT={value}", _retry=0, rtimeout=10)

    # GEN FIRST
    # validade


# ======================================================================================================================
