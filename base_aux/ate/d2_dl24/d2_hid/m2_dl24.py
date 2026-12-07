import time

import hid

from base_aux.ate.d2_dl24.d2_hid.m1_protocol import Cmds_Dl24Hid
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
    def query(self, data: TYPING__BYTES_DRAFT, _post_write_delay: float | None = None, _retry: int = 5, _retry_timeout: float = 1) -> bytes | None:
        for i in range(_retry):
            print()
            if self._write(data, _post_write_delay):
                result = self._read()
                if result:
                    return result

            time.sleep(_retry_timeout)

    def query_meas(self) -> dict:
        response = self.query(Cmds_Dl24Hid.request_meas)
        result = Cmds_Dl24Hid.layout_response__meas.parse__to_dict(response)
        for name, value in result.items():
            if isinstance(value, bytes):
                value = value.hex(':')
            print(f"\t{name}:[{value}]")
        return result

    def query_setts(self) -> dict:
        response = self.query(Cmds_Dl24Hid.request_setts)
        result = Cmds_Dl24Hid.layout_response__settings.parse__to_dict(response)
        for name, value in result.items():
            if isinstance(value, bytes):
                value = value.hex(':')
            print(f"\t{name}:[{value}]")
        return result


# ======================================================================================================================
class Test1_Dl24Hid:
    def test1__explore_cmds_order(self):
        with AtorchDl24Hid() as dev:
            cmds = dict(
                # base=Cmds_Dl24Hid.base,

                turnOFF1=Cmds_Dl24Hid.turnOFF,
                turnOFF2=Cmds_Dl24Hid.turnOFF,

                turnON1=Cmds_Dl24Hid.turnON,
                turnON2=Cmds_Dl24Hid.turnON,

                modeCC1=Cmds_Dl24Hid.set_modeCC,
                modeCC2=Cmds_Dl24Hid.set_modeCC,
                turnON3=Cmds_Dl24Hid.turnON,

                modeCV=Cmds_Dl24Hid.set_modeCV,
                turnON4=Cmds_Dl24Hid.turnON,

                modeCR=Cmds_Dl24Hid.set_modeCR,
                turnON5=Cmds_Dl24Hid.turnON,

                modeCP=Cmds_Dl24Hid.set_modeCP,
                turnON6=Cmds_Dl24Hid.turnON,

                # return def --------
                modeCC3=Cmds_Dl24Hid.set_modeCC,
                turnOFF=Cmds_Dl24Hid.turnOFF,
            )

            print()
            for name, cmd in cmds.items():
                print()
                input(f"{name}->...")
                dev._write(cmd)
                # time.sleep(2)

    def test2__query(self):
        with AtorchDl24Hid() as dev:
            for index in range(1, 15):
                print(f"{index}...")
                request = bytearray(Cmds_Dl24Hid.request_meas)
                request[3] = index
                dev.query(request)
                time.sleep(0.1)

    def test3__query__meas_setts__direct(self):
        """
        _write TRY [00:55:05:01:03:EE:FF]
        _write OK result=65
        _read TRY length=64/timeout=2000
        _read [AA:05:01:03:3F:80:00:00:3F:80:00:00:3F:7E:7B:28:3F:79:D2:6D:40:40:00:00:42:10:00:00:3D:4C:CC:CD:41:C8:00:00:43:39:00:00:42:96:00:00:42:C8:00:00:00:03:09:03:3C:00:02:66:66:66:66:66:66:66:EE:FF]

        _write TRY [00:55:05:01:05:EE:FF]
        _write OK result=65
        _read TRY length=64/timeout=2000
        _read [AA:05:01:05:00:00:00:00:6C:14:00:00:00:00:00:00:00:00:00:00:77:96:98:00:07:43:06:00:8C:D1:46:01:60:6D:00:00:AD:C0:00:00:C7:70:00:00:00:00:00:00:00:00:00:00:00:00:00:00:00:00:00:00:20:00:EE:FF]
        PASSED
        """
        with AtorchDl24Hid() as dev:
            assert dev.query(Cmds_Dl24Hid.request_setts)
            assert dev.query(Cmds_Dl24Hid.request_meas)

    def test4__query__meas_setts__parse(self):
        """
        _write TRY [00:55:05:01:03:EE:FF]
        _write OK result=65
        _read TRY length=64/timeout=2000
        _read [AA:05:01:03:3F:80:00:00:3F:80:00:00:3F:7E:7B:28:3F:79:D2:6D:40:40:00:00:42:10:00:00:3D:4C:CC:CD:41:C8:00:00:43:39:00:00:42:96:00:00:42:C8:00:00:00:03:09:03:3C:00:02:66:66:66:66:66:66:66:EE:FF]

        _write TRY [00:55:05:01:05:EE:FF]
        _write OK result=65
        _read TRY length=64/timeout=2000
        _read [AA:05:01:05:00:00:00:00:6C:14:00:00:00:00:00:00:00:00:00:00:77:96:98:00:07:43:06:00:8C:D1:46:01:60:6D:00:00:AD:C0:00:00:C7:70:00:00:00:00:00:00:00:00:00:00:00:00:00:00:00:00:00:00:20:00:EE:FF]
        PASSED
        """
        with AtorchDl24Hid() as dev:
            assert dev.query_meas()
            # assert dev.query_setts()


# ======================================================================================================================
