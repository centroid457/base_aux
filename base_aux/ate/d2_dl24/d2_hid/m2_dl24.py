import time

import hid

from base_aux.ate.d2_dl24.d2_hid.m1_protocol import *
from base_aux.bytes.m0_typing import TYPING__BYTES_DRAFT


# ======================================================================================================================
class AtorchDl24Hid:
    VID: int = 1155     # 0x0483
    PID: int = 22352    # 0x5750

    POST_WRITE_DELAY: float = 0.5

    _conn: hid.Device = None

    def __init__(self):
        pass

    # -----------------------------------------------------------------------------------------------------------------
    def __enter__(self):
        self._connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self._disconnect()

    # -----------------------------------------------------------------------------------------------------------------
    def _connect(self) -> bool:
        try:
            print(f"_connect TRY")
            self._conn = hid.Device(vid=self.VID, pid=self.PID)
            print(f"_connect SUCCESS")
            print(f'{self._conn.manufacturer=}')
            print(f'{self._conn.product=}')
            print(f'{self._conn.serial=}')
            return True
        except Exception as exc:
            print(f"_connect FAIL {exc!r}")

        return False

    def _disconnect(self) -> None:
        if self._conn:
            self._conn.close()

    # ------------------------------------------------------------------------------------------------------------------
    def _write(self, data: TYPING__BYTES_DRAFT, _post_delay: float | None = None) -> int:
        _post_delay = _post_delay or self.POST_WRITE_DELAY

        data = bytes(data)
        if not data:
            return 0

        try:
            print(f"_write TRY [{data.hex(':').upper()}]")
            result = self._conn.write(data)
            print(f"_write OK {result=}")
            time.sleep(_post_delay)
            return result

        except Exception as exc:
            print(f"_write FAIL {exc!r}")
            return 0

    def _read(self, timeout: int = 2000) -> bytes | None:
        length = 64     # ВСЕГДА!!
        print(f"_read TRY {length=}/{timeout=}")
        result = self._conn.read(length, timeout)
        if result:
            print(f"_read [{result.hex(':').upper()}]")
        return result

    # ------------------------------------------------------------------------------------------------------------------
    def _query(self, data: TYPING__BYTES_DRAFT, _post_write_delay: float | None = None, _retry: int = 5, _retry_timeout: float = 1) -> bytes | None:
        for i in range(_retry):
            print()
            if self._write(data, _post_write_delay):
                result = self._read()
                if result:
                    return result

            time.sleep(_retry_timeout)

    def _send__cmd_arg(self, cmd: int, arg: int | float | bytes | Any | None = None, layout: BytePkgLayout = None, use_query: bool = None, **kwargs) -> None | bytes:
        layout = layout or Layouts_Dl24Hid.request_int8
        response = layout.build(cmd=cmd, arg=arg)
        if use_query:
            return self._query(response, **kwargs)
        else:
            self._write(response, **kwargs)

    # ==================================================================================================================
    def get_meas(self) -> dict:
        response = self._query(Layouts_Dl24Hid.request_int8.build(cmd=CmdsInts_Dl24Hid.getMeas))
        result = Layouts_Dl24Hid.response__meas.parse__to_dict(response)
        for name, value in result.items():
            if isinstance(value, bytes):
                value = f"hex'{value.hex(':')}'"
            print(f"\t{name}:[{value}]")

        # result = Layouts_Dl24Hid.response__meas.parse__to_namedtuple(response)
        # print(f"{result=}")

        return result

    def get_setts(self) -> dict:
        result = dict()
        tail66x7 = None
        while tail66x7 != b'\x66\x66\x66\x66\x66\x66\x66':
            response = self._query(Layouts_Dl24Hid.request_int8.build(cmd=CmdsInts_Dl24Hid.getSetts))
            result = Layouts_Dl24Hid.response__settings.parse__to_dict(response)
            tail66x7 = result['tail66x7']

        for name, value in result.items():
            if isinstance(value, bytes):
                value = f"hex'{value.hex(':')}'"
            print(f"\t{name}:[{value}]")
        return result

    # INTS/NONE
    def set_on(self) -> None:
        self._send__cmd_arg(cmd=CmdsInts_Dl24Hid.setOnOff, arg=1)

    def set_off(self) -> None:
        self._send__cmd_arg(cmd=CmdsInts_Dl24Hid.setOnOff, arg=0)

    def set_modeCC(self) -> None:
        self._send__cmd_arg(cmd=CmdsInts_Dl24Hid.activateCC)

    def set_modeCV(self) -> None:
        self._send__cmd_arg(cmd=CmdsInts_Dl24Hid.activateCV)

    def set_modeCR(self) -> None:
        self._send__cmd_arg(cmd=CmdsInts_Dl24Hid.activateCR)

    def set_modeCP(self) -> None:
        self._send__cmd_arg(cmd=CmdsInts_Dl24Hid.activateCP)

    # FLOATS
    def set_target(self, value: float) -> None:
        self._send__cmd_arg(cmd=CmdsInts_Dl24Hid.setTarget, arg=value, layout=Layouts_Dl24Hid.request_float64)

    def set_uvp(self, value: float) -> None:
        self._send__cmd_arg(cmd=CmdsInts_Dl24Hid.setUvp, arg=value, layout=Layouts_Dl24Hid.request_float64)


# ======================================================================================================================
