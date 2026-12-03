from typing import *
import pytest

import hid

from base_aux.bytes.m0_typing import TYPING__BYTES_DRAFT


# ======================================================================================================================
class Cmds_Dl24Hid:
    # почемуто байт один перенесен в последующие нули!!!
    base    = bytearray([0x00, 0x55, 0x05, 0x01,  0x04, 0x0B, 0x00, 0x8C,         0xEE, 0xFF] + [0x0, ]*55)

    turnOFF = bytearray([0x00, 0x55, 0x05, 0x01,  0x25, 0x00, 0x00, 0x00, 0x00,   0xEE, 0xFF] + [0x0, ]*54)
    turnON  = bytearray([0x00, 0x55, 0x05, 0x01,  0x25, 0x01, 0x00, 0x00, 0x00,   0xEE, 0xFF] + [0x0, ]*54)

    modeCC  = bytearray([0x00, 0x55, 0x05, 0x01,  0x47, 0x00, 0x00, 0x00, 0x00,   0xEE, 0xFF] + [0x0, ]*54)
    modeCV  = bytearray([0x00, 0x55, 0x05, 0x01,  0x48, 0x00, 0x00, 0x00, 0x00,   0xEE, 0xFF] + [0x0, ]*54)
    modeCR  = bytearray([0x00, 0x55, 0x05, 0x01,  0x49, 0x00, 0x00, 0x00, 0x00,   0xEE, 0xFF] + [0x0, ]*54)
    modeCP  = bytearray([0x00, 0x55, 0x05, 0x01,  0x4A, 0x00, 0x00, 0x00, 0x00,   0xEE, 0xFF] + [0x0, ]*54)


# ======================================================================================================================
class AtorchDl24Hid:
    VID: int = 1155     # 0x0483
    PID: int = 22352    # 0x5750

    _conn: hid.Device = None

    def __init__(self):
        pass

    # -----------------------------------------------------------------------------------------------------------------
    def __enter__(self):
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.disconnect()

    # -----------------------------------------------------------------------------------------------------------------
    def connect(self) -> bool:
        try:
            print(f"connect TRY")
            self._conn = hid.Device(vid=self.VID, pid=self.PID)
            print(f"connect SUCCESS")
            print(f'{self._conn.manufacturer=}')
            print(f'{self._conn.product=}')
            print(f'{self._conn.serial=}')
            return True
        except Exception as exc:
            print(f"connect FAIL {exc!r}")

        return False

    def disconnect(self) -> None:
        if self._conn:
            self._conn.close()

    # -----------------------------------------------------------------------------------------------------------------
    def write(self, data: TYPING__BYTES_DRAFT) -> int:
        data = bytes(data)
        if not data:
            return 0

        try:
            print(f"write TRY {data=}")
            result = self._conn.write(data)
            print(f"write OK {result=}")
            return result

        except Exception as exc:
            print(f"write FAIL {exc!r}")
            return 0

    def read(self, length: int, timeout: int = 2000) -> bytes | None:
        try:
            print(f"read TRY {length=}/{timeout=}")
            result = self._conn.read(length, timeout)
            print(f"read OK [{result.hex(':').upper()}]")
            return result

        except Exception as exc:
            print(f"read FAIL {exc!r}")
            return


# ======================================================================================================================
def test__dl24():
    with AtorchDl24Hid() as dev:
        dev.
        pass


# ======================================================================================================================
