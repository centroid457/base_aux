from typing import *
import time

import serial

from base_aux.aux_eq.m4_eq_valid1_base import Base_EqValid
from base_aux.buses.d1_addresses.m1_addresses_serial import Addresses_Serial
from base_aux.aux_text.m1_text_aux import TextAux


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
    def _check__last_cmd__success(self, **kwargs) -> bool | None: return True

    def _connect(self, timeout: float = None) -> bool: ...

    def _disconnect(self) -> None: ...

    def check_connected(self) -> bool: ...

    def _validate_connection(self) -> bool: ...

    def get_ids(self) -> dict[str, str]: ...

    @classmethod
    def _get_detected__first(cls, *init_args, **init_kwargs) -> Self | None: ...

    def _write(self, data: str, _post_delay: float | None = None) -> int: ...

    def _read(self) -> str | None: ...

    ...


# ======================================================================================================================
class DevConn_SerialText(Base_DevConn):
    EOL: bytes = b"\r\n"
    BAUDRATE: int = 9600

    TIMEOUT_CONNECT: float = 1.0
    TIMEOUT_WRITE: float = 1.0
    # TIMEOUT_READ: float = 1.0   # нет такого!!! есть! это тоде что и CONNECT!!! любой ответ от обьекта!!!

    _conn: serial.Serial | None = None
    _address: str

    def __init__(self, address: str):
        self._address = address

    # ==================================================================================================================
    @classmethod
    def _get_detected__first(cls, *init_args, **init_kwargs) -> Self | None:
        for address in Addresses_Serial().ADDRESSES_CASHED:
            dev = cls(address, *init_args, **init_kwargs)
            if dev._connect():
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
        print(f"[{self._address}]_connect TRY")
        if self.check_connected():
            return True

        try:
            if self._conn is None:
                print(f"[{self._address}]_connect TRY NEW timeout={timeout or self.TIMEOUT_CONNECT}")
                self._conn = serial.Serial(
                    self._address,
                    baudrate=self.BAUDRATE,
                    timeout=timeout or self.TIMEOUT_CONNECT,
                    write_timeout=self.TIMEOUT_WRITE,
                )
                print(f"[{self._address}]_connect SUCCESS")
                # self._conn.open() # SerialException('Port is already open.')

                if not self._validate_connection():
                    self._conn.close()
                    self._conn = None
                    raise Exception(f"[{self._address}]_connection NOT VALIDATED")

            else:
                print(f"[{self._address}]_connect TRY OLD timeout={timeout or self._conn.open()}")
                if timeout:
                    self._conn.timeout = timeout
                self._conn.open()
            return True
        except Exception as exc:
            print(f"[{self._address}]_connect FAIL {exc!r}")

        return False

    def _disconnect(self) -> None:
        self.idn = None
        if self._conn:
            self._conn.close()

    # ==================================================================================================================
    def _write(self, data: str, _post_delay: float | None = None) -> int:
        if not data:
            return True

        _post_delay = _post_delay or self.POST_WRITE_DELAY

        try:
            # self._conn.flush()  # это буфер отправки!!! а нем нужен прием!!!
            self._conn.reset_input_buffer()  # USE ALWAYS!!!

            data_bytes = data.encode() + self.EOL

            data_str = repr(data_bytes.decode(errors="replace"))

            print(f"[{self._address}]_write TRY [{data_str}=={data_bytes.hex(':').upper()}]")
            result = self._conn.write(data_bytes)
            print(f"[{self._address}]_write OK {result=}")
            time.sleep(_post_delay)
            return result

        except Exception as exc:
            print(f"[{self._address}]_write FAIL {exc!r}")
            return 0

    def _read(
            self,
            rtimeout: float = None,
    ) -> str | None:
        print(f"[{self._address}]_read TRY")
        result = None

        rtimeout_old = None
        if rtimeout is not None and isinstance(rtimeout, (int, float)):
            rtimeout_old = self._conn.timeout
            self._conn.timeout = rtimeout

        try:
            result_bytes = self._conn.readline()
            print(f"[{self._address}]_read bytes[{result_bytes}]")
            result = result_bytes.decode().strip()
            print(f"[{self._address}]_read str[{result}]")
        except Exception as exc:
            print(f"[{self._address}]_write FAIL {exc!r}")

        if rtimeout is not None:
            self._conn.timeout = rtimeout_old

        return result

    # ------------------------------------------------------------------------------------------------------------------
    def _write_w_validation(
            self,
            data: str,
            _post_write_delay: float | None = None,
            _retry: int = 2,
            _retry_timeout: float = 1,

            rtimeout: float = None,
    ) -> bool | None:
        for i in range(_retry+1):
            print()
            if self._write(data, _post_write_delay):
                if self._check__last_cmd__success(rtimeout=rtimeout):
                    return True
            if i !=_retry+1:
                time.sleep(_retry_timeout)

    def _query(
            self,
            data: str,
            _post_write_delay: float | None = None,
            _retry: int = 3,
            _retry_timeout: float = 1,
            *,
            rtimeout: float = None,
            read_lines: bool = None,
    ) -> list[str] | str | None:
        for i in range(_retry):
            print()
            if self._write(data, _post_write_delay):
                result = []
                while True:
                    line = self._read(rtimeout=rtimeout)
                    # if line is not None:
                    if line:
                        if read_lines:
                            result.append(line)
                            continue
                        else:
                            return line
                    else:
                        if read_lines and result:
                            return result
                    break

            time.sleep(_retry_timeout)

    def _query__lines(self, *args, **kwargs) -> list[str] | None:
        kwargs["read_lines"] = True
        return self._query(*args, **kwargs)

    def _query__float(self, *args, **kwargs) -> float | None:
        """
        CREATED SPECIALLY FOR
        ael8430
        """
        result = self._query(*args, **kwargs)
        if result is not None:
            return TextAux(result).parse__number_single()

    def _query__bool(self, *args, **kwargs) -> bool | None:
        """
        CREATED SPECIALLY FOR
        ptb
        """
        result = self._query(*args, **kwargs)
        if result is not None:
            return bool(int(result))


# ======================================================================================================================
