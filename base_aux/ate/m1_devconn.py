from typing import *
import time

import serial

from base_aux.ate.d3_aktakom_ael8430.m0_protocol import ProtocolScpi_Ael83xx
from base_aux.aux_eq.m4_eq_valid1_base import Base_EqValid
from base_aux.buses.d1_addresses.m1_addresses_serial import Addresses_Serial


# ======================================================================================================================
class Base_DevConn:
    IDN_EQ: Base_EqValid = None
    idn: str | None = None

    _conn: Any = None
    POST_WRITE_DELAY: float = 0.05

    # ==================================================================================================================
    def __enter__(self) -> Self | None:
        if self._connect():
            return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self._disconnect()

    # ------------------------------------------------------------------------------------------------------------------
    def _check__last_cmd__success(self) -> bool | None: return True

    def _connect(self, timeout: float = None) -> bool: ...

    def _disconnect(self) -> None: ...

    def check_connected(self) -> bool: ...

    def _validate_connection(self) -> bool: ...

    @classmethod
    def _get_detected__first(cls) -> Self | None: ...

    def _write(self, data: str, _post_delay: float | None = None) -> int: ...

    def _read(self) -> str | None: ...

    ...


# ======================================================================================================================
class DevConn_Serial(Base_DevConn):
    EOL: bytes = b"\r\n"
    BAUDRATE: int = 9600

    TIMEOUT_CONNECT: float = 1.0
    TIMEOUT_WRITE: float = 1.0
    # TIMEOUT_READ: float = 1.0   # нет такого!!!

    _conn: serial.Serial = None
    _address: str

    def __init__(self, address: str):
        self._address = address

    # ==================================================================================================================
    @classmethod
    def _get_detected__first(cls) -> Self | None:
        for address in Addresses_Serial().ADDRESSES_CASHED:
            with cls(address) as dev:
                if dev is not None:
                    print(f"_get_detected__first OK [{address}]")
                    return dev

        print(f"_get_detected__first FAIL")

    # ------------------------------------------------------------------------------------------------------------------
    def check_connected(self) -> bool:
        try:
            return self._conn.is_open
        except Exception as exc:
            print(f"[{self._address}]check_connected FAIL {exc!r}")
            return False

    # ------------------------------------------------------------------------------------------------------------------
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


# ======================================================================================================================
