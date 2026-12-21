import time

import hid

from base_aux.ate.d2_dl24.d2_hid.m1_protocol import *
from base_aux.bytes.m1_typing import TYPING__BYTES_DRAFT


# ======================================================================================================================
class AtorchDl24Hid:
    VID: int = 1155     # 0x0483
    PID: int = 22352    # 0x5750

    POST_WRITE_DELAY: float = 0.5

    _conn: hid.Device = None

    def __init__(self):
        pass

    # -----------------------------------------------------------------------------------------------------------------
    def __enter__(self) -> Self | None:
        if self._connect():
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

    def _query(self, data: TYPING__BYTES_DRAFT, _post_write_delay: float | None = None, _retry: int = 5, _retry_timeout: float = 1) -> bytes | None:
        for i in range(_retry):
            print()
            if self._write(data, _post_write_delay):
                result = self._read()
                if result:
                    return result

            time.sleep(_retry_timeout)

    # ==================================================================================================================
    def get_meas(self) -> dict | NoReturn:
        while True:
            response = self._query(Layouts_Dl24Hid.getMeas())
            if not response:
                raise Exception(f"cant read response!")
            result = Layouts_Dl24Hid.response__meas.parse__to_dict(response)

            if result.get("cmd") != 0x05:
                print(f"INCORRECT answer wait {0x05}")
                continue
            else:
                break

        for name, value in result.items():
            if isinstance(value, bytes):
                value = f"hex'{value.hex(':')}'"
            print(f"\t{name}:[{value}]")

        # result = Layouts_Dl24Hid.response__meas.parse__to_namedtuple(response)
        # print(f"{result=}")

        return result

    def get_setts(self) -> dict:
        while True:
            response = self._query(Layouts_Dl24Hid.getSetts())
            if not response:
                raise Exception(f"cant read response!")
            result = Layouts_Dl24Hid.response__settings.parse__to_dict(response)

            if result.get("cmd") != 0x03:
                print(f"INCORRECT answer wait {0x03}")
                continue
            else:
                break

        for name, value in result.items():
            if isinstance(value, bytes):
                value = f"hex'{value.hex(':')}'"
            print(f"\t{name}:[{value}]")
        return result

    # ------------------------------------------------------------------------------------------------------------------
    # INTS/NONE
    def set_on(self) -> None:
        self._write(Layouts_Dl24Hid.setOnOff(1))

    def set_off(self) -> None:
        self._write(Layouts_Dl24Hid.setOnOff(0))

    def set_modeCC(self) -> None:
        self._write(Layouts_Dl24Hid.activateCC())

    def set_modeCV(self) -> None:
        self._write(Layouts_Dl24Hid.activateCV())

    def set_modeCR(self) -> None:
        self._write(Layouts_Dl24Hid.activateCR())

    def set_modeCP(self) -> None:
        self._write(Layouts_Dl24Hid.activateCP())

    # FLOATS
    def set_target(self, value: float) -> None:
        self._write(Layouts_Dl24Hid.setTarget(value))

    def set_uvp(self, value: float) -> None:
        self._write(Layouts_Dl24Hid.setUvp(value))

    # def set_ovp(self, value: float) -> None:
    #     self._write(Layouts_Dl24Hid.setOvp(value))

    # def set_ucp(self, value: float) -> None:
    #     self._write(Layouts_Dl24Hid.setUcp(value))

    def set_ocp(self, value: float) -> None:
        """
        ocp_A:[1.100000023841858] - значения неточные!!! и нужно подтверждение!!!
        не с первого раза устанавливается! - ИЛИ СКОРЕЕ ВСЕГО НУЖНО ЖДАТЬ ПАУЗУ ПОСЛЕ УСТАНОВКИ ПЕРД СЧИТЫВАНИЕМ!!!
        """
        self._write(Layouts_Dl24Hid.setOcp(value))

    def set_opp(self, value: float) -> None:
        """
        [1.1, 1.2, 155] - все отработают!!!
        """
        self._write(Layouts_Dl24Hid.setOpp(value))

    def set_otp_ext(self, value: float) -> None:
        """
        [50, 75,] - все отработают!!!
        """
        self._write(Layouts_Dl24Hid.setOtpExt(value))

    def set_otp_mos(self, value: float) -> None:
        """
        [50, 100] - все отработают!!!
        """
        self._write(Layouts_Dl24Hid.setOtpMos(value))

    def set_time_disch_h(self, value: int) -> None:
        self._write(Layouts_Dl24Hid.setTimeDischH(value))

    def set_time_disch_m(self, value: int) -> None:
        self._write(Layouts_Dl24Hid.setTimeDischM(value))

    def set__lang(self, value: int) -> None:
        """
        [1, 2, 3, 4]
        """
        self._write(Layouts_Dl24Hid.setLang(value))

    def set__bright_display(self, value: int) -> None:
        """
        [1-9]
        """
        self._write(Layouts_Dl24Hid.setBrDisplay(value))

    def set__bright_standby(self, value: int) -> None:
        """
        [1-9]
        """
        self._write(Layouts_Dl24Hid.setBrStadby(value))

    def set__time_standby_enter(self, value: int) -> None:
        """
        [10-60]
        """
        self._write(Layouts_Dl24Hid.setTimeStadbyEnter(value))

    def send__data_clear(self) -> None:
        self._write(Layouts_Dl24Hid.clearData())

    def send__restore_settings(self) -> None:
        self._write(Layouts_Dl24Hid.restoreSetts())


# ======================================================================================================================
