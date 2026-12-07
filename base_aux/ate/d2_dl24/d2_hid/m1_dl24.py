from typing import *
import pytest

import json
import time
import hid

from base_aux.bytes.m0_typing import TYPING__BYTES_DRAFT
from base_aux.base_lambdas.m1_lambda import *

from base_aux.ate.d2_dl24.d2_hid.m0_byte_layout import *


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
    0x03 = request settings/limits
    0x05 = request live measurements

------------------------------------------------------------------------------------------
RESPONSES
There are two telemetry blocks with different encodings:
    0x03 = settings/limits, fields are big-endian floats (setpoints, OCP/OPP/OTP limits, etc.)
    0x05 = live measurements, fields are little-endian integers (the actual V/I/W/temps/accumulators) = 4bytesLE

cmd0x05=RESPONSE MEASUREMENTS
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
    # NEW_STYLE -----------------------------
    layout_request = BytePkgLayout(
        dict(
            id='B',
            start='2s',
            reg='B',
            cmd='B',
            arg='I',
            stop='2s',
        ), dict(
            id=0,
            start=b'\x55\x05',
            reg=1,
            cmd=0,
            arg=0,
            stop=b'\xEE\xFF',
        ),
        bigendian=False)   # little-endian!

    layout_response__meas = BytePkgLayout(
        dict(
            start='2s',           # o0..o1   b'\xAA\x05'
            reg='B',              # o2       1
            cmd='B',              # o3       0x05
            _pad='I',             # o4..o7   всегда 0

            voltage_mV='I',       # o8       LE, ÷1000 -> V
            current_mA='I',       # o12      LE, ÷1000 -> A
            power_mW='I',         # o16      LE, ÷1000 -> W
            resistance_mOhm='I',  # o20      LE, mΩ; 9999991 = no load
            energy_mWh='I',       # o24      LE, ÷1000 -> Wh
            capacity_mAh='I',     # o28      LE, ÷1000 -> mAh

            unk32='I',            # o32
            ext_temp_mC='I',      # o36      LE, ÷1000 -> °C (внешний щуп)
            mos_temp_mC='I',      # o40      LE, ÷1000 -> °C (MOS)
            fan_rpm='I',          # o44      LE (в дампе 0; деление уточнить)

            unk48='I',            # o48
            unk52='I',            # o52
            unk56='I',            # o56

            probe_flag='B',       # o60      0x20 = щуп отсутствует, 0x00 = есть
            _tail='B',            # o61
            stop='2s',            # o62..o63 b'\xEE\xFF'
        ), dict(
            start=b'\xAA\x05',
            reg=1,
            cmd=0x05,
            # ...
            stop=b'\xEE\xFF',
        ),
        bigendian=False)   # measurements — little-endian!

    layout_response__settings = BytePkgLayout(
        dict(
            start='2s',            # o0..o1  b'\xAA\x05'
            reg='B',               # o2      1
            cmd='B',               # o3      0x03

            setpoint='f',          # o4      BE float, setpoint (unit follows mode)
            cutoff_voltage='f',    # o8      BE float, discharge cutoff V
            ocp='f',               # o12     BE float, over-current
            opp='f',               # o16     BE float, over-power
            otp_ext='f',           # o20     BE float, over-temp ext probe
            otp_mos='f',           # o24     BE float, over-temp MOS

            unk28='f',             # o28     ≈0.05 в дампе
            unk32='f',             # o32     =25.0
            unk36='f',             # o36     =185.0
            unk40='f',             # o40     =75.0
            unk44='f',             # o44     =100.0

            unk_tail='14s',        # o48..o61 — неразобранный хвост
            stop='2s',             # o62..o63 b'\xEE\xFF'
        ), dict(
            start=b'\xAA\x05',
            reg=1,
            cmd=0x03,
            # ...
            stop=b'\xEE\xFF',
        ),
        bigendian=True)

    # CONTROLS ---------------------------------------------------------------------------
    # отправка - beep и отработка и вклчюение вентилятора
    # повторная отправка - только beep!
    turnOFF = layout_request.build(cmd=0x25, arg=0)   # bytearray([0x00, 0x55, 0x05, 0x01,  0x25, 0x00,   0xEE, 0xFF])
    turnON  = layout_request.build(cmd=0x25, arg=1)    # bytearray([0x00, 0x55, 0x05, 0x01,  0x25, 0x01,   0xEE, 0xFF])

    # после каждой смены режима - устройство ухожит в OFF! +требуется включать заново turnON!!!
    # но если повторить смену - сброса не будет!!!
    set_modeCC = layout_request.build(cmd=0x47)   # bytearray([0x00, 0x55, 0x05, 0x01,  0x47,    0xEE, 0xFF])
    set_modeCV = layout_request.build(cmd=0x48)   # bytearray([0x00, 0x55, 0x05, 0x01,  0x48,    0xEE, 0xFF])     # OK но появляется какоето предупреждение на экране!!! которое программно не убрать! только кнопкой!
    set_modeCR = layout_request.build(cmd=0x49)   # bytearray([0x00, 0x55, 0x05, 0x01,  0x49,    0xEE, 0xFF])
    set_modeCP = layout_request.build(cmd=0x4A)   # bytearray([0x00, 0x55, 0x05, 0x01,  0x4A,    0xEE, 0xFF])

    # REAUESTS ---------------------------------------------------------------------------
    request_meas = layout_request.build(cmd=0x05)   # bytearray([0x00, 0x55, 0x05, 0x01,  0x05,    0xEE, 0xFF])     # запрос измерений
    """
    _write TRY [00:55:05:01:05:EE:FF]
    _write OK result=65
    _read TRY length=64/timeout=2000
    _read [AA:05:01:05:00:00:00:00:6C:14:00:00:00:00:00:00:00:00:00:00:77:96:98:00:07:43:06:00:8C:D1:46:01:60:6D:00:00:AD:C0:00:00:C7:70:00:00:00:00:00:00:00:00:00:00:00:00:00:00:00:00:00:00:20:00:EE:FF]
    """

    request_setts = layout_request.build(cmd=0x03)   # bbytearray([0x00, 0x55, 0x05, 0x01,  0x03,    0xEE, 0xFF])     # запрос настроек
    """
    _write TRY [00:55:05:01:03:EE:FF]
    _write OK result=65
    _read TRY length=64/timeout=2000
    _read [AA:05:01:03:3F:80:00:00:3F:80:00:00:3F:7E:7B:28:3F:79:D2:6D:40:40:00:00:42:10:00:00:3D:4C:CC:CD:41:C8:00:00:43:39:00:00:42:96:00:00:42:C8:00:00:00:03:09:03:3C:00:02:66:66:66:66:66:66:66:EE:FF]
    """

    # SETUP ---------------------------------------------------------------------------
    # setUnit = bytearray([0x00, 0x55, 0x05, 0x01,  0x21, 0x3F, 0x80, 0x00, 0x00,   0xEE, 0xFF])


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

    def query_meas(self) -> dict:
        response = self.query(Cmds_Dl24Hid.request_meas)
        result = Cmds_Dl24Hid.layout_response__meas.parse__to_dict(response)
        for name, value in result.items():
            print(f"\t{name}:{value}")
        return result

    def query_setts(self) -> dict:
        response = self.query(Cmds_Dl24Hid.request_setts)
        result = Cmds_Dl24Hid.layout_response__settings.parse__to_dict(response)
        for name, value in result.items():
            print(f"\t{name}:{value}")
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

    def test3__query__meas_setts(self):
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


# ======================================================================================================================
