from typing import *
import pytest

import time
import hid

from base_aux.bytes.m0_typing import TYPING__BYTES_DRAFT


# ======================================================================================================================
class Cmds_Dl24Hid:
    """
    ПРОТОКОЛ реверс инжиниринга
    https://www.eevblog.com/forum/projects/reverse-engineering-the-atorch-dl24-(newer-usb-variant)-protocol-and-board-notes/msg6295226/?topicseen#msg6295226#1

    WEB версия программы - просто открой страницу этого сервера и управляй своим устройством
    https://crimson-grass-5279.binman-cloudflare.workers.dev/dl24

все пакеты zero-padded to 64
    Host→device: 55 05 <reg> <cmd> <args…> EE FF
    Device→host: AA 05 <reg> <cmd> <payload…> EE FF

REG - всегда 01!!!!

There are two telemetry blocks with different encodings:
    cmd 0x03 = settings/limits, fields are big-endian floats (setpoints, OCP/OPP/OTP limits, etc.)
    cmd 0x05 = live measurements, fields are little-endian integers (the actual V/I/W/temps/accumulators) = 4bytesLE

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

Commands (reg 0x01):
    0x21 set setpoint (BE float, unit follows mode), установка значения
    0x25 load on/off (01/00),
    0x47/48/49/4A = set mode CC/CV/CR/CP mode,
    0x45 back,
    0x46 settings, plus the settings writers
    0x29 (discharge cutoff V),
    защита
    0x2C (over-current), OCP
    0x2D (over-power), OPP
    0x2E (over-temp ext),Запись OTP внешнего датчика
    0x2F (over-temp MOS).Запись OTP MOS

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
    # ВСЕ РАЗМЕМЫ ОБРЕЗАЕТ САМ hid.Device

    # почемуто байт один перенесен в последующие нули!!!
    base    = bytearray([0x55, 0x05, 0x01,   0x04, 0x0B, 0x00, 0x8C,         0xEE, 0xFF])
    # ничего не происходит! видимо это просто шаблон!
    request_meas = bytearray([0x55, 0x05, 0x01,  0x05, 0x00, 0x00, 0x00,        0xEE, 0xFF])     # запрос измерений
    request_sets = bytearray([0x55, 0x05, 0x01,  0x03, 0x00, 0x00, 0x00,        0xEE, 0xFF])     # запрос измерений

    # request0 = bytearray([0x55, 0x05, 0x01,  0x05, 0x00, 0x00, 0x00,        0xEE, 0xFF])     # запрос измерений
    # request1 = bytearray([0x55, 0x05, 0x01,  0x05, 0x0B, 0x00, 0x8C,        0xEE, 0xFF])     # запрос измерений
    # request2 = bytearray([0x55, 0x05, 0x02,  0x05, 0x0B, 0x00, 0x8C,        0xEE, 0xFF])     # 1-10!!! непонятные запросы!

    setUnit = bytearray([0x55, 0x05, 0x01,  0x21, 0x3F, 0x80, 0x00, 0x00,   0xEE, 0xFF])

    # отправка - beep и отработка и вклчюение вентилятора
    # повторная отправка - только beep!
    turnOFF = bytearray([0x55, 0x05, 0x01,  0x25, 0x00, 0x00, 0x00, 0x00,   0xEE, 0xFF])
    turnON  = bytearray([0x55, 0x05, 0x01,  0x25, 0x01, 0x00, 0x00, 0x00,   0xEE, 0xFF])

    # после каждой смены режима - устройство ухожит в OFF! +требуется включать заново turnON!!!
    # но если повторить смену - сброса не будет!!!
    modeCC  = bytearray([0x55, 0x05, 0x01,  0x47,    0xEE, 0xFF])
    modeCV  = bytearray([0x55, 0x05, 0x01,  0x48,    0xEE, 0xFF])     # OK но появляется какоето предупреждение на экране!!!
    modeCR  = bytearray([0x55, 0x05, 0x01,  0x49,    0xEE, 0xFF])
    modeCP  = bytearray([0x55, 0x05, 0x01,  0x4A,    0xEE, 0xFF])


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

    def test3__query_meas(self):
        with AtorchDl24Hid() as dev:
            assert dev.query(Cmds_Dl24Hid.request_sets)


# ======================================================================================================================
