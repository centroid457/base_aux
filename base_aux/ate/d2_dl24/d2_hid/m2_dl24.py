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

    def _query(self, data: TYPING__BYTES_DRAFT, _post_write_delay: float | None = None, _retry: int = 5, _retry_timeout: float = 1) -> bytes | None:
        for i in range(_retry):
            print()
            if self._write(data, _post_write_delay):
                result = self._read()
                if result:
                    return result

            time.sleep(_retry_timeout)

    # ==================================================================================================================
    def _send__cmd_arg(self, cmd: int, cmd_kwargs: dict[str, int | float | bytes | Any] | None = None, layout: BytePkgLayoutSimple1 = None, use_query: bool = None, **kwargs) -> None | bytes:
        layout = layout or Layouts_Dl24Hid.request_int8
        cmd_kwargs = cmd_kwargs or dict()
        response = layout.build(cmd=cmd, **cmd_kwargs)
        if use_query:
            return self._query(response, **kwargs)
        else:
            self._write(response, **kwargs)

    # ------------------------------------------------------------------------------------------------------------------
    def get_meas(self) -> dict | NoReturn:
        cmd, layout = CmdsSchema_Dl24Hid.getMeas

        while True:
            response = self._send__cmd_arg(cmd=cmd, layout=layout, use_query=True)
            if not response:
                raise Exception(f"cant read response!")
            result = Layouts_Dl24Hid.response__meas.parse__to_dict(response)

            if result.get("cmd") != cmd:
                print(f"INCORRECT answer wait {cmd=}")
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
        cmd, layout = CmdsSchema_Dl24Hid.getSetts

        while True:
            response = self._send__cmd_arg(cmd=cmd, layout=layout, use_query=True)
            if not response:
                raise Exception(f"cant read response!")
            result = Layouts_Dl24Hid.response__settings.parse__to_dict(response)

            if result.get("cmd") != cmd:
                print(f"INCORRECT answer wait {cmd=}")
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
        cmd, layout = CmdsSchema_Dl24Hid.setOnOff
        self._send__cmd_arg(cmd=cmd, cmd_kwargs=dict(arg=1), layout=layout)

    def set_off(self) -> None:
        cmd, layout = CmdsSchema_Dl24Hid.setOnOff
        self._send__cmd_arg(cmd=cmd, cmd_kwargs=dict(arg=0), layout=layout)

    def set_modeCC(self) -> None:
        cmd, layout = CmdsSchema_Dl24Hid.activateCC
        self._send__cmd_arg(cmd=cmd, layout=layout)

    def set_modeCV(self) -> None:
        cmd, layout = CmdsSchema_Dl24Hid.activateCV
        self._send__cmd_arg(cmd=cmd, layout=layout)

    def set_modeCR(self) -> None:
        cmd, layout = CmdsSchema_Dl24Hid.activateCR
        self._send__cmd_arg(cmd=cmd, layout=layout)

    def set_modeCP(self) -> None:
        cmd, layout = CmdsSchema_Dl24Hid.activateCP
        self._send__cmd_arg(cmd=cmd, layout=layout)

    # FLOATS
    def set_target(self, value: float) -> None:
        cmd, layout = CmdsSchema_Dl24Hid.setTarget
        self._send__cmd_arg(cmd=cmd, layout=layout, cmd_kwargs=dict(arg=value))

    def set_uvp(self, value: float) -> None:
        cmd, layout = CmdsSchema_Dl24Hid.setUvp
        self._send__cmd_arg(cmd=cmd, layout=layout, cmd_kwargs=dict(arg=value))

    # def set_ovp(self, value: float) -> None:
    #     cmd, layout = CmdsSchema_Dl24Hid.setOvp
    #     self._send__cmd_arg(cmd=cmd, layout=layout, cmd_kwargs=dict(arg=value))

    # def set_ucp(self, value: float) -> None:
    #     cmd, layout = CmdsSchema_Dl24Hid.setUcp
    #     self._send__cmd_arg(cmd=cmd, layout=layout, cmd_kwargs=dict(arg=value))

    def set_ocp(self, value: float) -> None:
        """
        ocp_A:[1.100000023841858] - значения неточные!!! и нужно подтверждение!!!
        не с первого раза устанавливается! - ИЛИ СКОРЕЕ ВСЕГО НУЖНО ЖДАТЬ ПАУЗУ ПОСЛЕ УСТАНОВКИ ПЕРД СЧИТЫВАНИЕМ!!!
        """
        cmd, layout = CmdsSchema_Dl24Hid.setOcp
        self._send__cmd_arg(cmd=cmd, layout=layout, cmd_kwargs=dict(arg=value))

    def set_opp(self, value: float) -> None:
        """
        [1.1, 1.2, 155] - все отработают!!!
        """
        cmd, layout = CmdsSchema_Dl24Hid.setOpp
        self._send__cmd_arg(cmd=cmd, layout=layout, cmd_kwargs=dict(arg=value))

    def set_otp_ext(self, value: float) -> None:
        """
        [50, 75,] - все отработают!!!
        """
        cmd, layout = CmdsSchema_Dl24Hid.setOtpExt
        self._send__cmd_arg(cmd=cmd, layout=layout, cmd_kwargs=dict(arg=value))

    def set_otp_mos(self, value: float) -> None:
        """
        [50, 100] - все отработают!!!
        """
        cmd, layout = CmdsSchema_Dl24Hid.setOtpMos
        self._send__cmd_arg(cmd=cmd, layout=layout, cmd_kwargs=dict(arg=value))

    def set_time_disch_h(self, value: int) -> None:
        cmd, layout = CmdsSchema_Dl24Hid.setTimeDischH
        self._send__cmd_arg(cmd=cmd, layout=layout, cmd_kwargs=dict(arg=value, arg2=1))

    def set_time_disch_m(self, value: int) -> None:
        cmd, layout = CmdsSchema_Dl24Hid.setTimeDischM
        self._send__cmd_arg(cmd=cmd, layout=layout, cmd_kwargs=dict(arg=value, arg2=2))

    def set__lang(self, value: int) -> None:
        """
        [1, 2, 3, 4]
        """
        cmd, layout = CmdsSchema_Dl24Hid.setLang
        self._send__cmd_arg(cmd=cmd, layout=layout, cmd_kwargs=dict(arg=value))

    def set__bright_display(self, value: int) -> None:
        """
        [1-9]
        """
        cmd, layout = CmdsSchema_Dl24Hid.setBrDisplay
        self._send__cmd_arg(cmd=cmd, layout=layout, cmd_kwargs=dict(arg2=value))

    def set__bright_standby(self, value: int) -> None:
        """
        [1-9]
        """
        cmd, layout = CmdsSchema_Dl24Hid.setBrStadby
        self._send__cmd_arg(cmd=cmd, layout=layout, cmd_kwargs=dict(arg2=value))

    def set__time_standby_enter(self, value: int) -> None:
        """
        [10-60]
        """
        cmd, layout = CmdsSchema_Dl24Hid.setTimeStadbyEnter
        self._send__cmd_arg(cmd=cmd, layout=layout, cmd_kwargs=dict(arg2=value))

    def send__data_clear(self) -> None:
        cmd, layout = CmdsSchema_Dl24Hid.clearData
        self._send__cmd_arg(cmd=cmd, layout=layout)

    def send__restore_settings(self) -> None:
        cmd, layout = CmdsSchema_Dl24Hid.restoreSetts
        self._send__cmd_arg(cmd=cmd, layout=layout)


# ======================================================================================================================
