from typing import *

import hid


# ======================================================================================================================
class AtorchDl24Hid:
    VID: int = 1155
    PID: int = 22352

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
            print(f"connect FAIL")

        return False

    def disconnect(self) -> None:
        if self._conn:
            self._conn.close()

    # -----------------------------------------------------------------------------------------------------------------
    def write(self, data: bytes) -> int | NoReturn:
        return self._conn.write(data)

    def read(self, length: int, timeout: int = 2000) -> bytes | NoReturn:
        return self._conn.read(length, timeout)


# ======================================================================================================================
