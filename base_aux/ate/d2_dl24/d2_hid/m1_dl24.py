from typing import *
from types import SimpleNamespace
import pytest

import struct
import time
import hid
from collections import namedtuple
import re

from base_aux.bytes.m0_typing import TYPING__BYTES_DRAFT
from base_aux.base_lambdas.m1_lambda import *


# ======================================================================================================================
class BytePckgLayout:
    fmt: str
    names: tuple[str, ...]
    defaults: dict[str, Any | bytes | None]

    _base: dict[str, Any | bytes | None]

    # ------------------------------------------------------------------------------------------------------------------
    def __init__(self, fmt: str, names: tuple[str, ...], defaults: dict = None):
        self.fmt = fmt
        self.names = names
        self.defaults = defaults

        self._validate_inits()
        self._gen_base()

    # ------------------------------------------------------------------------------------------------------------------
    @staticmethod
    def count_unpack_fields(fmt):
        # Убираем префикс порядка байт
        if fmt and fmt[0] in '@=<>!':
            fmt = fmt[1:]

        count = 0
        # Ищем числа и следующие за ними символы формата
        for num_str, char in re.findall(r'(\d*)([a-zA-Z?])', fmt):
            num = int(num_str) if num_str else 1

            if char == 'x':
                continue  # padding, не возвращает значение
            elif char in ('s', 'p'):
                count += 1  # строка всегда одно поле, даже с числом
            else:
                count += num  # остальные символы с числом - это повторения

        return count

    # ------------------------------------------------------------------------------------------------------------------
    def _validate_inits(self) -> None | NoReturn:
        # 1=FMT
        expected_fields = self.count_unpack_fields(self.fmt)
        if len(self.names) != expected_fields:
            raise Exception(f"{len(self.names)=}/{expected_fields=}")

        # 2=DEFAULTS
        self._validate_or_raise__names_with_original(self.defaults)

    def _validate_or_raise__names_with_original(self, names: Iterable[str]) -> None | NoReturn:
        if not set(self.names).issuperset(set(names)):
            raise Exception(f"{self.names=} not upperset {names=}")

    def _gen_base(self) -> None | NoReturn:
        self._base = dict.fromkeys(self.names, 0)
        self._base.update(self.defaults)

    # ------------------------------------------------------------------------------------------------------------------
    def build(self, **kwargs) -> bytes | NoReturn:
        self._validate_or_raise__names_with_original(kwargs)

        fields_copy = dict(self._base)
        fields_copy.update(kwargs)
        return struct.pack(self.fmt, *fields_copy.values())

    # ------------------------------------------------------------------------------------------------------------------
    def parse__to_tuple(self, source: bytes) -> tuple[int | float | Any] | NoReturn:
        return struct.unpack(self.fmt, source)

    def parse__to_dict(self, source: bytes) -> dict[str, int | float | Any] | NoReturn:
        values = self.parse__to_tuple(source)
        return dict(zip(self.names, values))

    def parse__to_namedtuple(self, source: bytes) -> namedtuple | NoReturn:
        result = self.parse__to_dict(source)
        return namedtuple("Pkg", self.names)(**result)


# ----------------------------------------------------------------------------------------------------------------------
class Test0_BytePckgLayout():
    @pytest.mark.parametrize("fmt, expected", [
        (">e", 1),
        (">10sHHb", 4), # (10s - одно поле, H, H, b)
        (">4h", 4),
        (">2s3xI", 2),  # (2s - одно, 3x пропускаем, I - одно)
    ])
    def test__0_count_unpack_fields(self, fmt, expected):
        Lambda(BytePckgLayout.count_unpack_fields, fmt).check_expected__assert(expected)

    @pytest.mark.parametrize("fmt, names, defaults, init_exception, values, expected", [
        (">B", ("n1", ), dict(), None, dict(), b'\x00'),
        (">B", ("n1", ), dict(), None, dict(n1=1), b'\x01'),
        (">B", ("n1", ), dict(n1=1), None, dict(), b'\x01'),
        (">B", ("n1", ), dict(n1=1), None, dict(n1=2), b'\x02'),
        (">B", ("n1", ), dict(n1=1), None, dict(n1111=2), Exception),

        # raises
        (">B", ("n1",), dict(n111=1), Exception, dict(), b'\x00'),
    ])
    def test_1__init__and_pack(self, fmt, names, defaults, init_exception, values, expected):
        if init_exception is not None:
            with pytest.raises(init_exception):
                obj = BytePckgLayout(fmt, names, defaults)
            return

        obj = BytePckgLayout(fmt, names, defaults)
        Lambda(obj.build, **values).check_expected__assert(expected)

    @pytest.mark.parametrize("fmt, names, defaults, source, expected", [
        (">B", ("n1", ), dict(), b'\x00', dict(n1=0)),
        (">B", ("n1", ), dict(), b'\x01', dict(n1=1)),
        (">B", ("n1", ), dict(n1=9), b'\x01', dict(n1=1)),
        (">B", ("n1", ), dict(n1=9), b'\x02', dict(n1=2)),
    ])
    def test_2__unpack__tuple_dict(self, fmt, names, defaults, source, expected):
        obj = BytePckgLayout(fmt, names, defaults)
        Lambda(obj.parse__to_tuple, source).check_expected__assert(tuple(expected.values()))
        Lambda(obj.parse__to_dict, source).check_expected__assert(expected)


# ======================================================================================================================
class Cmds_Dl24Hid:
    """
    ПРОТОКОЛ реверс инжиниринга
    https://www.eevblog.com/forum/projects/reverse-engineering-the-atorch-dl24-(newer-usb-variant)-protocol-and-board-notes/msg6295226/?topicseen#msg6295226#1

    WEB версия программы - просто открой страницу этого сервера и управляй своим устройством
    https://crimson-grass-5279.binman-cloudflare.workers.dev/dl24

==========================================================================================
LAYOUTS (zero-padded to 64)
    REQUEST: <id> 55 05 <reg> <cmd> <args…> EE FF
    RESPONSE:<id> AA 05 <reg> <cmd> <payload…> EE FF

------------------------------------------------------------------------------------------
ID=00  - ВСЕГДА ОБЯЗАТЕЛЬНО!!! и=00 возможно можно любой НО без него не работает!!!
------------------------------------------------------------------------------------------
REG=01 - всегда 01!!!! этого достаточно! но поведение непонятно при отправке других значений!!!
------------------------------------------------------------------------------------------
ARGS=может быть пропущен! контрольная сумма и длина не проверяется!
------------------------------------------------------------------------------------------
CMD=
    1=SET VALUE
    0x21 set setpoint (BE float, unit follows mode), установка значения
    0x29 (discharge cutoff V),
    защита
    0x2C (over-current), OCP
    0x2D (over-power), OPP
    0x2E (over-temp ext),Запись OTP внешнего датчика
    0x2F (over-temp MOS).Запись OTP MOS

    2=SET MODE
    0x25 load on/off (01/00),

    3=MODE BY CMD
    0x47/48/49/4A = set mode CC/CV/CR/CP mode,

    4=SMTH ELSE
    0x45 back,
    0x46 settings, plus the settings writers

    5=TELEMETRY
    0x03 = settings/limits, fields are big-endian floats (setpoints, OCP/OPP/OTP limits, etc.)
    0x05 = live measurements, fields are little-endian integers (the actual V/I/W/temps/accumulators) = 4bytesLE

------------------------------------------------------------------------------------------
cmd0x05=RESPONSE MEASUREMENTS
There are two telemetry blocks with different encodings:
    0x03 = settings/limits, fields are big-endian floats (setpoints, OCP/OPP/OTP limits, etc.)
    0x05 = live measurements, fields are little-endian integers (the actual V/I/W/temps/accumulators) = 4bytesLE

live fields (all ÷1000 unless noted):
    field	    offset	scaling
    voltage	    o8	    ÷1000 (V)
    current	    o12	    ÷1000 (A)
    power	    o16	    ÷1000 (W)
    resist(V/I)	o20	    мОм (mΩ); 9999991 = no load
    energy	    o24	    ÷1000 (Wh)
    capacity	o28	    ÷1000 (mAh)
    extProbe temp o36	÷1000 (°C)
    MOS temp	o40	    ÷1000 (°C)
    fan RPM	    o44	    ÷1000
    ext-probe present flag	tail byte 60	0x20 = absent ("Wait.."), 0x00 = present




==========================================================================================
A few quirks worth knowing:
    1. The CV "battery mode" safety warning cannot be cleared over USB — the vendor app sends nothing when you bypass it; it's device-local only.
    2. The "Mini discharge Amp" setting (menu 17) accepts a USB write but the firmware silently ignores it — settable on the front panel only.
    3. Battery internal resistance shows on the LCD but isn't in the protocol (the PC app doesn't show it either) — appears to be a local estimate.

Bluetooth
    The new protocol is USB-only.
    Over BLE, the device exposes the channels but they only echo;
    real telemetry comes as the legacy FF 55 format on characteristic ffe1 (service ffe0), free-streaming.
    So BLE works with the existing Atorch tools but gives a reduced dataset
    (V/I + a temperature, no fan RPM / probe flag / split accumulators).
    Voltage = bytes[4:7]÷10, current = bytes[7:10]÷1000, confirmed.
    """
    # base    = bytearray([0x00, 0x55, 0x05, 0x01,   0x04, 0x0B, 0x00, 0x8C,         0xEE, 0xFF])

    # CONTROLS ---------------------------------------------------------------------------
    # отправка - beep и отработка и вклчюение вентилятора
    # повторная отправка - только beep!
    turnOFF = bytearray([0x00, 0x55, 0x05, 0x01,  0x25, 0x00,   0xEE, 0xFF])
    turnON  = bytearray([0x00, 0x55, 0x05, 0x01,  0x25, 0x01,   0xEE, 0xFF])

    # после каждой смены режима - устройство ухожит в OFF! +требуется включать заново turnON!!!
    # но если повторить смену - сброса не будет!!!
    modeCC  = bytearray([0x00, 0x55, 0x05, 0x01,  0x47,    0xEE, 0xFF])
    modeCV  = bytearray([0x00, 0x55, 0x05, 0x01,  0x48,    0xEE, 0xFF])     # OK но появляется какоето предупреждение на экране!!! которое программно не убрать! только кнопкой!
    modeCR  = bytearray([0x00, 0x55, 0x05, 0x01,  0x49,    0xEE, 0xFF])
    modeCP  = bytearray([0x00, 0x55, 0x05, 0x01,  0x4A,    0xEE, 0xFF])

    # REAUESTS ---------------------------------------------------------------------------
    request_meas = bytearray([0x00, 0x55, 0x05, 0x01,  0x05,    0xEE, 0xFF])     # запрос измерений
    """
    _write TRY [00:55:05:01:05:EE:FF]
    _write OK result=65
    _read TRY length=64/timeout=2000
    _read [AA:05:01:05:00:00:00:00:6C:14:00:00:00:00:00:00:00:00:00:00:77:96:98:00:07:43:06:00:8C:D1:46:01:60:6D:00:00:AD:C0:00:00:C7:70:00:00:00:00:00:00:00:00:00:00:00:00:00:00:00:00:00:00:20:00:EE:FF]
    """

    request_sets = bytearray([0x00, 0x55, 0x05, 0x01,  0x03,    0xEE, 0xFF])     # запрос настроек
    """
    _write TRY [00:55:05:01:03:EE:FF]
    _write OK result=65
    _read TRY length=64/timeout=2000
    _read [AA:05:01:03:3F:80:00:00:3F:80:00:00:3F:7E:7B:28:3F:79:D2:6D:40:40:00:00:42:10:00:00:3D:4C:CC:CD:41:C8:00:00:43:39:00:00:42:96:00:00:42:C8:00:00:00:03:09:03:3C:00:02:66:66:66:66:66:66:66:EE:FF]
    """

    # SETUP ---------------------------------------------------------------------------
    setUnit = bytearray([0x00, 0x55, 0x05, 0x01,  0x21, 0x3F, 0x80, 0x00, 0x00,   0xEE, 0xFF])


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

    # -----------------------------------------------------------------------------------------------------------------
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

    def query(self, data: TYPING__BYTES_DRAFT, _post_write_delay: float | None = None, _retry: int = 5, _retry_timeout: float = 1) -> bytes | None:
        for i in range(_retry):
            print()
            if self._write(data, _post_write_delay):
                result = self._read()
                if result:
                    return result

            time.sleep(_retry_timeout)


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

    def test3__query_meas_sets(self):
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
            assert dev.query(Cmds_Dl24Hid.request_sets)
            assert dev.query(Cmds_Dl24Hid.request_meas)


# ======================================================================================================================
