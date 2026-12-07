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
            stop=b'\xEE\xFF',
        ),
        bigendian=False)   # little-endian!

    layout_response__meas = BytePkgLayout(
        dict(
            # _write TRY [00:55:05:01:05:00:00:00:00:EE:FF]
            # _write OK result=65
            # _read TRY length=64/timeout=2000

            # OFF
            # _read [AA:05:01:05:00:00:00:00:7D:14:00:00:00:00:00:00:00:00:00:00:77:96:98:00:1F:43:06:00:9C:E3:46:01:18:79:00:00:A6:C0:00:00:E1:75:00:00:00:00:00:00:00:00:00:00:00:00:00:00:00:00:00:00:20:00:EE:FF]
            # ON
            # _read [AA:05:01:05:00:00:00:00:E6:13:00:00:E7:03:00:00:E6:13:00:00:E6:13:00:00:28:43:06:00:F8:EA:46:01:00:7D:00:00:A2:C0:00:00:E1:75:00:00:C0:27:09:00:00:00:00:00:01:00:00:00:00:00:00:00:A0:00:EE:FF]

            # 	start:b'\xaa\x05'
            # 	reg:1
            # 	cmd:5
            # 	_pad:0                  +всегда 0
            # 	voltage_mV:5245         +отображается 5,245v
            # 	current_mA:999          +отображается 0.999A
            # 	power_mW:5094           +отображается 5.09w
            # 	resistance_mOhm:9999991 +отображается 9999.99ohm OFF
            # 	resistance_mOhm:5094    +отображается 5.09ohm   ON
            # 	energy_mWh:410399       +отображается ENE 410.399Wh
            # 	capacity_mmAh:21423004  +отображается 214230mAh (004 даже не отображается!)
            # 	temp_cpu_mC:31000       +только PC! и только целые числа!!! 29,0С 30,0С 31,0С 32,0С
            # 	temp_ext_mC:49318       *вероятно OverHi
            # 	temp_mos_mC:30177       +отображается 030,1C
            # 	fan_mRPM:600000         +вообще не отображается!!! но в PC 600RPM
            # 	unk48:0                 +всегда 0
            # 	stateON:0               +ВЕРОЯТНО РЕЖИМ ON/OFF!!!
            # 	unk56:0                 +всегда 0
            # 	unk60:32                ***это точно не PROBE_FLAG!!! меняется в зависимости от ON/OFF
            #                   скорее всего это битовое поле!!! НО не меняется от CC/CV/CR/
            # 	_tail:0                 +всегда 0
            # 	stop:b'\xee\xff'

            # modeCC OFF
            #   start:[aa:05]
            # 	reg:[1]
            # 	cmd:[5]
            # 	_pad:[0]
            # 	voltage_mV:[5241]
            # 	current_mA:[0]
            # 	power_mW:[0]
            # 	resistance_mOhm:[9999991]
            # 	energy_mWh:[410915]
            # 	capacity_mmAh:[21525020]
            # 	temp_cpu_mC:[28000]
            # 	temp_ext_mC:[49307]
            # 	temp_mos_mC:[30446]
            # 	fan_mRPM:[0]
            # 	unk48:[0]
            # 	stateON:[0]
            # 	unk56:[0]
            # 	unk60:[20]      0010 0000
            # 	_tail:[0]
            # 	stop:[ee:ff]

            # modeCC ON
            #   start:[aa:05]
            # 	reg:[1]
            # 	cmd:[5]
            # 	_pad:[0]
            # 	voltage_mV:[5085]
            # 	current_mA:[999]
            # 	power_mW:[5086]
            # 	resistance_mOhm:[5087]
            # 	energy_mWh:[410943]
            # 	capacity_mmAh:[21530520]
            # 	temp_cpu_mC:[31000]
            # 	temp_ext_mC:[49304]
            # 	temp_mos_mC:[31256]
            # 	fan_mRPM:[660000]
            # 	unk48:[0]
            # 	stateON:[1]
            # 	unk56:[0]
            # 	unk60:[a0]      1010 0000
            # 	_tail:[0]
            # 	stop:[ee:ff]

            # _read [AA:05:01:05:00:00:00:00:80:14:00:00:00:00:00:00:00:00:00:00:77:96:98:00:3B:46:06:00:8C:49:49:01:60:6D:00:00:9D:C0:00:00:E1:75:00:00:00:00:00:00:00:00:00:00:00:00:00:00:00:00:00:00:20:00:EE:FF]

            start='2s',           # o0..o1   b'\xAA\x05'
            reg='B',              # o2       1
            cmd='B',              # o3       0x05
            _pad='I',             # o4..o7   всегда 0

            voltage_mV='I',       # o8       LE, ÷1000 -> V
            current_mA='I',       # o12      LE, ÷1000 -> A
            power_mW='I',         # o16      LE, ÷1000 -> W
            resistance_mOhm='I',  # o20      LE, mΩ; 9999991 = no load
            energy_mWh='I',       # o24      LE, ÷1000 -> Wh
            capacity_mmAh='I',    # o28      LE, ÷1000^2 -> mAh

            temp_cpu_mC='I',            # o32
            temp_ext_mC='I',      # o36      LE, ÷1000 -> °C (внешний щуп)
            temp_mos_mC='I',      # o40      LE, ÷1000 -> °C (MOS)
            fan_mRPM='I',         # o44      LE (в дампе 0; деление уточнить)

            unk48='I',            # o48
            stateON='I',          # o52
            unk56='I',            # o56

            unk60='s',            # o60      0x20 = щуп отсутствует, 0x00 = есть - ВРАНЬЕ!!! это не оно!!!
            _tail='B',            # o61
            stop='2s',            # o62..o63 b'\xEE\xFF'
        ), dict(
            start=b'\xAA\x05',
            reg=1,
            cmd=0x05,
            _pad=0,
            # ...
            _tail=0,
            stop=b'\xEE\xFF',
        ),
        bigendian=False)   # measurements — little-endian!

    layout_response__settings = BytePkgLayout(
        dict(
            # _read [AA:05:01:03:3F:80:00:00:3F:80:00:00:3F:7E:7B:28:3F:79:D2:6D:40:40:00:00:42:10:00:00:3D:4C:CC:CD:41:C8:00:00:43:39:00:00:42:96:00:00:42:C8:00:00:00:03:09:03:3C:00:02:66:66:66:66:66:66:66:EE:FF]
            # 		start:[aa:05]
            # 	reg:[1]
            # 	cmd:[3]
            # 	main_value:[1.0]
            # 	NOcutoff_voltage:[1.0]
            # 	ocp:[0.9940667152404785]
            # 	opp:[0.9758670926094055]
            # 	cutoff_voltage:[13.0]
            # 	otp_mos:[36.0]
            # 	unk28:[0.05000000074505806]
            # 	unk32:[25.0]
            # 	unk36:[185.0]
            # 	unk40:[75.0]
            # 	unk44:[100.0]
            # 	unk_tail:[00:03:09:03:3c:01:02:66:66:66:66:66:66:66]
            # 	stop:[ee:ff]

            # time discharge=00 02
            # _read [AA:05:01:03:40:00:00:00:3F:80:00:00:3F:7E:7B:28:3F:79:D2:6D:41:50:00:00:42:10:00:00:3D:4C:CC:CD:41:C8:00:00:43:39:00:00:42:96:00:00:42:C8:00:00:00:03:09:03:3C:00:02:66:66:66:66:66:66:66:EE:FF]
            # 	start:[aa:05]
            # 	reg:[1]
            # 	cmd:[3]
            # 	main_value:[2.0]
            # 	NOcutoff_voltage:[1.0]
            # 	ocp:[0.9940667152404785]
            # 	opp:[0.9758670926094055]
            # 	cutoff_voltage:[13.0]
            # 	otp_mos:[36.0]
            # 	unk28:[0.05000000074505806]
            # 	unk32:[25.0]
            # 	unk36:[185.0]
            # 	unk40:[75.0]
            # 	unk44:[100.0]
            # 	unk_tail:[00:03:09:03:3c:00:02:66:66:66:66:66:66:66]
            # 	stop:[ee:ff]

            # standby_brightness=1 [1-9]
            # _read [AA:05:01:03:40:00:00:00:3F:80:00:00:3F:7E:7B:28:3F:79:D2:6D:41:50:00:00:42:10:00:00:3D:4C:CC:CD:41:C8:00:00:43:39:00:00:42:96:00:00:42:C8:00:00:00:03:09:01:0B:00:01:66:66:66:66:66:66:66:EE:FF]
            # standby_brightness=2                                                                                                                                            --
            # _read [AA:05:01:03:40:00:00:00:3F:80:00:00:3F:7E:7B:28:3F:79:D2:6D:41:50:00:00:42:10:00:00:3D:4C:CC:CD:41:C8:00:00:43:39:00:00:42:96:00:00:42:C8:00:00:00:03:09:02:0B:00:01:66:66:66:66:66:66:66:EE:FF]

            # time_standby=11 [10-60]
            # _read [AA:05:01:03:40:00:00:00:3F:80:00:00:3F:7E:7B:28:3F:79:D2:6D:41:50:00:00:42:10:00:00:3D:4C:CC:CD:41:C8:00:00:43:39:00:00:42:96:00:00:42:C8:00:00:00:03:09:01:0B:00:01:66:66:66:66:66:66:66:EE:FF]
            # time_standby=10                                                                                                                                                    --
            # _read [AA:05:01:03:40:00:00:00:3F:80:00:00:3F:7E:7B:28:3F:79:D2:6D:41:50:00:00:42:10:00:00:3D:4C:CC:CD:41:C8:00:00:43:39:00:00:42:96:00:00:42:C8:00:00:00:03:09:02:0A:00:01:66:66:66:66:66:66:66:EE:FF]

            # time_discharge=00 01 [0-255][0-255]
            # _read [AA:05:01:03:40:00:00:00:3F:80:00:00:3F:7E:7B:28:3F:79:D2:6D:41:50:00:00:42:10:00:00:3D:4C:CC:CD:41:C8:00:00:43:39:00:00:42:96:00:00:42:C8:00:00:00:03:09:03:3C:00:01:66:66:66:66:66:66:66:EE:FF]
            # time discharge=00 100                                                                                                                                                 -----
            # _read [AA:05:01:03:40:00:00:00:3F:80:00:00:3F:7E:7B:28:3F:79:D2:6D:41:50:00:00:42:10:00:00:3D:4C:CC:CD:41:C8:00:00:43:39:00:00:42:96:00:00:42:C8:00:00:00:03:09:03:3C:00:64:66:66:66:66:66:66:66:EE:FF]
            # time discharge=01 00
            # 256 00 -> FF 00
            # 255 00 -> 00 00

            # lang=1/3=CN/EN    0=CN-A 1=CN-B (оба варианта дают 1!!!) 3=EN-A 3=EN-B (оба дают 3!!!)
            # _read [AA:05:01:03:40:00:00:00:3F:80:00:00:3F:7E:7B:28:3F:79:D2:6D:41:50:00:00:42:10:00:00:3D:4C:CC:CD:41:C8:00:00:43:39:00:00:42:96:00:00:42:C8:00:00:00:03:09:01:0A:00:01:66:66:66:66:66:66:66:EE:FF]

            ## ЕСЛИ TAIL6666 - НЕ такой - ТО ЭТО ЛОЖНЫЙ НЕКОРРЕКТНЫЙ ПАКЕТ!!!
            # _read [AA:05:01:05:00:00:00:00:7B:14:00:00:00:00:00:00:00:00:00:00:E0:13:00:00:E6:46:06:00:38:CD:49:01:00:7D:00:00:9C:C0:00:00:F6:7C:00:00:00:00:00:00:00:00:00:00:00:00:00:00:00:00:00:00:20:00:EE:FF]
            # 	start:[aa:05]
            # 	reg:[1]
            # 	cmd:[5]
            # 	main_value:[0.0]
            # 	calibrate_temp_ext_C:[7.684599350631545e+35]
            # 	calibrate_ref_V:[0.0]
            # 	calibrate_ref_A:[0.0]
            # 	cutoff_volt_down_V:[-4.236986529430163e+19]
            # 	cutoff_volt_up_V:[-2.33784811018158e+23]
            # 	cutoff_amp_c_A:[9.78875978034921e-05]
            # 	full_amp_A:[1.1479437019748901e-38]
            # 	opp_W:[-1.2705494208814505e-21]
            # 	otp_ext_C:[-1.2777918050300552e+33]
            # 	otp_mos_C:[0.0]
            # 	modeCVRP:[0]
            # 	lang:[0]
            # 	brightness_display:[0]
            # 	brightness_standby:[0]
            # 	time_standby_enter:[0]
            # 	time_discharge_h:[0]
            # 	time_discharge_m:[0]
            # 	tail6666:[00:00:00:00:00:20:00]
            # 	stop:[ee:ff]

            start='2s',             # o0..o1  b'\xAA\x05'
            reg='B',                # o2      1
            cmd='B',                # o3      0x03

            main_value='f',         # o4      BE float, setpoint (UNIT FOLLOWS MODE) +изменяемое значение - зависит от РЕЖИМА!!!

            calibrate_temp_ext_C='f',   # o8
            calibrate_ref_V='f',        # o12
            calibrate_ref_A='f',        # o16

            cutoff_volt_low_V='f',  # o20   # ОТКЛЮЧЕННИЕ OFF если снизится ниже!!! МОЖНО! изменить через PC!!!
            ovp_V='f',              # o24 нельзя изменить через PC!!!

            cutoff_amp_low_A='f',     # o28     нельзя изменить через PC!!!
            ocp_A='f',              # o32     =25.0
            opp_W='f',              # o36     =185.0
            otp_ext_C='f',          # o40     =75.0
            otp_mos_C='f',          # o44   =100.0
            modeCVRP='B',           # o48   0=CC 1=CV 2=CR 3=CP
            lang='B',               # o49   1=CN/3EN

            brightness_display='B', # o50   [1-9]
            brightness_standby='B', # o51   [1-9]
            time_standby_enter='B', # o52   [10-60]
            time_discharge_h='B',   # o53   [0-255]
            time_discharge_m='B',   # o54   [0-255]

            tail6666='7s',          # o55..o61 — постоянный
            stop='2s',              # o62..o63 b'\xEE\xFF'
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
