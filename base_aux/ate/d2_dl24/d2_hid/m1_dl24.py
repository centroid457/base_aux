from typing import *
import pytest

import time
import hid

from base_aux.bytes.m0_typing import TYPING__BYTES_DRAFT


# ======================================================================================================================
class Cmds_Dl24Hid:
    # почемуто байт один перенесен в последующие нули!!!
    base    = bytearray([0x00, 0x55, 0x05, 0x01,  0x04, 0x0B, 0x00, 0x8C,         0xEE, 0xFF] + [0]*55)
    # ничего не происходит! видимо это просто шаблон!

    # отправка - beep и отработка и вклчюение вентилятора
    # повторная отправка - только beep!
    turnOFF = bytearray([0x00, 0x55, 0x05, 0x01,  0x25, 0x00, 0x00, 0x00, 0x00,   0xEE, 0xFF] + [0]*54)     # OK
    turnON  = bytearray([0x00, 0x55, 0x05, 0x01,  0x25, 0x01, 0x00, 0x00, 0x00,   0xEE, 0xFF] + [0]*54)     # OK

    # после каждой смены режима - устройство ухожит в OFF! +требуется включать заново turnON!!!
    # но если повторить смену - сброса не будет!!!
    modeCC  = bytearray([0x00, 0x55, 0x05, 0x01,  0x47, 0x00, 0x00, 0x00, 0x00,   0xEE, 0xFF] + [0]*54)     # OK
    modeCV  = bytearray([0x00, 0x55, 0x05, 0x01,  0x48, 0x00, 0x00, 0x00, 0x00,   0xEE, 0xFF] + [0]*54)     # OK но появляется какоето предупреждение на экране!!!
    modeCR  = bytearray([0x00, 0x55, 0x05, 0x01,  0x49, 0x00, 0x00, 0x00, 0x00,   0xEE, 0xFF] + [0]*54)     # OK
    modeCP  = bytearray([0x00, 0x55, 0x05, 0x01,  0x4A, 0x00, 0x00, 0x00, 0x00,   0xEE, 0xFF] + [0]*54)     # OK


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

    def read(self, length: int = 64, timeout: int = 2000) -> bytes | None:
        print(f"read TRY {length=}/{timeout=}")
        result = self._conn.read(length, timeout)
        if result:
            print(f"read [{result.hex(':').upper()}]")
        return result

    def query(self, data: TYPING__BYTES_DRAFT) -> bytes | None:
        if self.write(data):
           return self.read()


# ======================================================================================================================
class Test1_Dl24Hid:
    def test__explore_cmds_order(self):
        with AtorchDl24Hid() as dev:
            cmds = dict(
                base=Cmds_Dl24Hid.base,

                turnOFF1=Cmds_Dl24Hid.turnOFF,
                turnOFF2=Cmds_Dl24Hid.turnOFF,

                turnON1=Cmds_Dl24Hid.turnON,
                turnON2=Cmds_Dl24Hid.turnON,

                modeCC1=Cmds_Dl24Hid.modeCC,
                modeCC2=Cmds_Dl24Hid.modeCC,
                turnON3=Cmds_Dl24Hid.turnON,

                modeCV=Cmds_Dl24Hid.modeCV,
                turnON4=Cmds_Dl24Hid.turnON,

                modeCR=Cmds_Dl24Hid.modeCR,
                turnON5=Cmds_Dl24Hid.turnON,

                modeCP=Cmds_Dl24Hid.modeCP,
                turnON6=Cmds_Dl24Hid.turnON,

                # return def --------
                modeCC3=Cmds_Dl24Hid.modeCC,
                turnOFF=Cmds_Dl24Hid.turnOFF,
            )

            print()
            for name, cmd in cmds.items():
                print()
                input(f"{name}->...")
                dev.write(cmd)
                # time.sleep(2)

            for i in range(5):
                dev.read(1)


# ======================================================================================================================
