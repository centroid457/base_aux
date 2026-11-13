"""
# GitHub examples repository path: Oscilloscopes/Python/RsInstrument

This Python example shows how to transfer waveform data (ASCII and binary format)
+ screenshot from RTH oscilloscope to the controller PC. The RTH probe compensation
signal can be used for a simple test.

Preconditions:
# - Installed RsInstrument Python module from pypi.org
- Installed VISA e.g. R&S Visa 5.12.x or newer
"""


# ======================================================================================================================
from typing import *
from time import time, sleep
import matplotlib.pyplot as plt

from RsInstrument import *

from base_aux.base_types.m2_info import ObjectInfo
from base_aux.loggers.m4_print__obj_proc_msg import PrintOPM

import pytest
from random import randint

import ping3
ping3.EXCEPTIONS = True


# Make sure you have the last version of the RsInstrument
# RsInstrument.assert_minimum_version('1.53.0')


# ======================================================================================================================
class Rth1004:
    DIR_PYTEST: str = "/media/SD/pytest/"
    ip: str
    _conn: RsInstrument
    _exc__conn: Exception | None = None
    _opm: PrintOPM

    # ------------------------------------------------------------------------------------------------------------------
    def __init__(self, ip: str = f"192.168.75.80"):
        self.ip = ip
        self._opm = PrintOPM(self)

    # ------------------------------------------------------------------------------------------------------------------
    def __enter__(self) -> Self | None:
        if self.connect():
            return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.disconnect()

    # ------------------------------------------------------------------------------------------------------------------
    def connect(self) -> bool:
        """
        # rth = RsInstrument('USB0::0x0AAD::0x012F::1317.5000K02/103176::INSTR', True, False)
        # rth = RsInstrument('TCPIP::192.168.75.80::INSTR', True, False)
        rth = RsInstrument('TCPIP::192.168.75.80::5025::SOCKET', True, False, 'SelectVisa=socket')
        """
        self._exc__conn = None
        try:
            if ping3.ping(self.ip, timeout=1):
                self._opm.print_pm("ping", f"SUCCESS {self.ip}")

            self._opm.print_pm("connect", f"try {self.ip}")
            self._conn = RsInstrument(f'TCPIP::{self.ip}::5025::SOCKET', True, False, 'SelectVisa=socket')
        except Exception as exc:
            self._opm.print_pm("connect", f"FAIL {exc!r}")
            self._exc__conn = exc
            return False

        # EXPLORE ----------------------
        # ObjectInfo(self._conn).print()

        # LOG INTERNAL VALUES ----------
        print()
        self._opm.print_pm("connect", f"SUCCESS")
        self._opm.print_pm("connect", f"{self._conn.resource_name=}")       # 'TCPIP::192.168.75.80::5025::SOCKET'
        self._opm.print_pm("connect", f"{self._conn.idn_string=}")          # 'Rohde&Schwarz,RTH,1317.5000k04/107207,1.80.3.4'
        self._opm.print_pm("connect", f"{self._conn.instrument_options=}")  # ['K15']
        print()

        self.setup()
        return True

    def disconnect(self) -> None:
        print()
        self._opm.print_pm("disconnect", f"try")
        self._conn.close()
        self._opm.print_pm("disconnect", f"SUCCESS")
        print()

    # ------------------------------------------------------------------------------------------------------------------
    def setup(self) -> bool:
        """
        GOAL
        setup values/settings
        """
        self._conn.visa_timeout = 6000  # Timeout for VISA Read Operations
        self._conn.opc_timeout = 3000  # Timeout for opc-synchronised operations
        self._conn.instrument_status_checking = True  # Error check after each command

        self._conn.clear_status()

        self.cmd__setup("OP:MODE YT")

        # RST - не всегда это нужно! use manually! нужно только для PRODUCTION!!!
        # self._conn.reset()    # RsInstrument.Internal.InstrumentErrors.TimeoutException: Query '*STB?'
        # self.call__rst()

        return True

    def setup_scale(self, xtime: float = None, y: float = None) -> bool:
        """
        KEEP CAREFULL - not all scale could be TRIGGERED!
        UART
            0.01 - missed!
            0.001 - good!
        """
        result = True
        if xtime:
            self.cmd__query_value(f"TIMebase:SCALe?")
            result &= self.cmd__setup(f"TIMebase:SCALe {xtime}")
        if y:
            pass    # FIXME: FINISH

        return result

    # ------------------------------------------------------------------------------------------------------------------
    def screenshot_save(self, target: str = r'-rth1004screenshot.png') -> None:
        # file_path_instr = r'/media/SD/Rohde-Schwarz/RTH/Screenshots/pyScreen.png'
        source = rf'{self.DIR_PYTEST}screen.png'

        # self._conn.write_str("HCOPy:LANGuage PNG")  # [PNG (def) | JPG | BMP]
        self._conn.write_str(f"MMEMory:NAME '{source}'")
        self._conn.write_str_with_opc("HCOPy:IMMediate")
        self.file_download(source, target)
        self._opm.print_pm("screenshot", f"SUCCESS {__file__=}/{target=}")

    def file_download(self, source: str, target: str) -> bool | None:
        """
        GOAL
        download any file from instrument to PC
        """
        # file_path_pc = r'c:\temp\Device_Screenshot.png'
        self._conn.read_file_from_instrument_to_pc(source, target)
        return

    # ------------------------------------------------------------------------------------------------------------------
    def cmd__setup(self, *cmds: str) -> bool:
        """
        GOAL
        sent ony cmd with NOT expecting response
        if response - Exception

        "meas1:result:actual?"
        """
        for cmd in cmds:
            if not cmd:
                continue
            try:
                response = self._conn.write_str(cmd)
                response = True if response is None else response
                self._opm.print_pm("cmd__set_param", f"{cmd}--->{response}")
            except Exception as exc:
                self._opm.print_pm("cmd__set_param", f"INCORRECT USAGE {cmd=}/{exc!r}")
                return False

        return True

    def cmd__query_value(self, cmd: str) -> str | None:
        """
        GOAL
        sent ony cmd with expecting response
        if no response - Exception

        "meas1:result:actual?"
        """
        try:
            response = self._conn.query_str(cmd)
            # /media/SD/pytest/screen.png /'/media/SD/pytest/screen.png\x00'
            response = response.strip('\x00')
            self._opm.print_pm("cmd__query_value", f"SUCCESS {cmd}--->{response}")
            return response
        except Exception as exc:
            self._opm.print_pm("cmd__query_value", f"FAIL {cmd=}/{exc!r}")
            return

    def cmd__query_array(self, channel: int | None = 1, plot: bool = None) -> list[str | float]:
        """
        if wait trigger - then no data!
        """
        # Initiate a single acquisition and wait for it to finish
        # self._conn.write_str_with_opc("SINGle", 20000)

        # Query array of floats in ASCII format
        # t = time()
        # waveform = self._conn.query_bin_or_ascii_float_list(f'FORM ASC;:CHAN{channel}:DATA?')
        # print(f'Instrument returned {len(waveform)} points, query duration {time() - t:.3f} secs')
        # print(f"{waveform=}")
        # return waveform

        # ASCII -------------------------------------------------------------------
        start = time()
        self.cmd__setup("FORM:DATA ASC")        # ascii
        self._conn.data_chunk_size = 100000     # transfer in blocks of 100k bytes (default)

        cmd = f"CHAN:DATA?" if channel is None else f"CHAN{channel}:DATA?"
        try:
            result = self._conn.query_bin_or_ascii_float_list(cmd)
        except Exception as exc:
            self._opm.print_pm("cmd__query_array", f"wrong CHANNEL or no data? {cmd=}/{exc!r}")
            result = []

        self._opm.print_pm("cmd__query_array", f"{time() - start:.3f}sec/{len(result)=}/{result[:10]}...")

        # --------------------------------------------------------------------------
        if plot:
            self.plot(result, f"{channel=}")
        return result

    def plot(self, data: list, name: str = None) -> None:
        # FIXME use object!
        if not data:
            return
        plt.title(name or "NoName")
        plt.figure()
        plt.plot(data)
        plt.show()

    # ------------------------------------------------------------------------------------------------------------------
    def call__rst(self) -> bool:
        return self.cmd__setup("*RST")

    def call__autoscale(self) -> bool:
        """
        GOAL
        1. reset trigger!!! DANGER!!!
        2. autoscale screen
        """
        return self.cmd__setup("AUToscale")

    def call__trigger(self, level: float, channel: int | None = None) -> bool:
        """
        GOAL

        ПРОВЕРКА СРАБОТКИ ТРИГГЕРА - получение ARRAY непустого!!!
        """
        cmds = [
            # default -----------------------
            f"trig:source C{channel}" if channel else None,
            # # "trig:hold:mode OFF",

            # new ---------------------------
            "trig:type EDGE",
            "trig:edge:slope EITH",
            f"trig:lev1:val {level}",

            # RUN ---------------------------
            # f"RUN",       # DONT CALL HERE!!! it is started already!!!
            "trig:mode SINGle",     # СРАЗУ СТАРТУЕТ RUN - ИМЕННО ОТ ЭТОЙ КОМАНДЫ!!! если после нее еще раз запустить RUN - будет ошибка!!!
        ]
        return self.cmd__setup(*cmds)

    # ------------------------------------------------------------------------------------------------------------------
    def meas_set(self, index: int = 1, channel: int = 1, mtype: str = "DC", msleep: float = 1) -> bool:
        cmds = [
            f"MEAS{index}:ENABle ON",
            f"MEAS{index}:SOURce C{channel}",

            f"MEAS{index}:TYPE {mtype}",
                # MIN
                # MAX
                # DC - mean value

            # MODE

        ]
        result = self.cmd__setup(*cmds)

        # SLEEP - otherwise if read MEAS accuses right after setup - timeout error!!!
        if msleep:
            sleep(msleep)

        return result

    def meas_get(self, index: int = 1) -> float | None:
        """
        NOTE
        после триггера - значение считывается то что было вычислено на точке сработки триггера!!!
        и пока не сделаешь Autoscale - оно так и останется его отображать!!!
        """
        value = self.cmd__query_value(f"MEAS{index}:RESult:ACTual?")
        if value is None:
            return

        return float(value)

    # ------------------------------------------------------------------------------------------------------------------
    def cursor_set(self, index: int = 1, channel: int = 1, mtype: str = "DC", msleep: float = 1) -> bool:
        cmds = [
            f"CURSor:STATe ON",             # all!!!
            f"CURSor:FUNCtion MEASure",     # обязательно чтобы можно было использовать MEAS TYPE
            f"CURSor:SOURce C{channel}",

            f"CURSor:MEASurement{index}:TYPE {mtype}",
                # MIN
                # MAX
                # DC - mean value

            # MODE
        ]
        result = self.cmd__setup(*cmds)

        # SLEEP - otherwise if read MEAS accuses right after setup - timeout error!!!
        if msleep:
            sleep(msleep)

        return result

    def cursor_get(self, index: int = 1) -> float | None:
        """
        NOTE
        после триггера - значение считывается то что было вычислено на точке сработки триггера!!!
        и пока не сделаешь Autoscale - оно так и останется его отображать!!!
        """
        value = self.cmd__query_value(f"CURSor:MEAS{index}:RESult:ACTual?")
        if value is None:
            return

        return float(value)


# ======================================================================================================================
def test__manual():
    # Make sure you have the last version of the RsInstrument
    # RsInstrument.assert_minimum_version('1.53.0')
    try:
        # rth = RsInstrument('USB0::0x0AAD::0x012F::1317.5000K02/103176::INSTR', True, False)
        # rth = RsInstrument('TCPIP::192.168.75.80::INSTR', True, False)
        rth = RsInstrument('TCPIP::192.168.75.80::5025::SOCKET', True, False, 'SelectVisa=socket')
        rth.visa_timeout = 6000  # Timeout for VISA Read Operations
        rth.opc_timeout = 3000  # Timeout for opc-synchronised operations
        rth.instrument_status_checking = True  # Error check after each command
    except Exception as exc:
        print(f'{exc!r}')
        return

    # # REQUESTS ----------------------------------------------------------------------
    # # 1=WRITE_STR - нельзя получать значения!!! установка значений! если оно будет - Exception!
    # print(f'{rth.write("CHAN1:state on")=}')    # ????????
    # print(f'{rth.write_str("CHAN1:state on")=}')    # None
    # # print(f'{rth.write_str("*IDN?")=}')     # ValueError: invalid literal for int() with base 10: 'Rohde&Schwarz,RTH,1317.5000k04/107207,1.80.3.4'
    #
    # # 2=QUERY - запрос любого значения! если его не будет - Exception!
    # print(f'{rth.query('*IDN?')=}')   # Rohde&Schwarz,RTH,1317.5000k04/107207,1.80.3.4
    # # print(f'{rth.query("CHAN1:state on")=}')    # RsInstrument.Internal.InstrumentErrors.TimeoutException: Query 'CHAN1:state on' - VISA Timeout error occurred (6000 milliseconds)
    # # print(f'{rth.query('HELLO')=}')   # RsInstrument.Internal.InstrumentErrors.StatusException: 'TCPIP::192.168.75.80::5025::SOCKET': Query 'HELLO' - VISA Timeout error occurred (6000 milliseconds) and ... Instrument error detected: -113,"Undefined header;HELLO"
    # print()
    #
    # # 3=QUERY_STR/INT/FLOAT/
    # print(f'{rth.query("meas1:result:actual?")=}')      # '0'
    # print(f'{rth.query_str("meas1:result:actual?")=}')  # '0'
    # print(f'{rth.query_int("meas1:result:actual?")=}')  # 0
    # print(f'{rth.query_float("meas1:result:actual?")=}')  # 0.0
    # print()

    # # WORK --------------------------------------------------------------------------
    # # basic settings - to test with RTH probe compensation signal
    # rth.write_str("TIM:SCAL 0.001")
    # rth.write_str("ACQ:WAV FULL")  # relevant if time scale is ≥50 ms/div
    # # rth.write_str("CHAN1:SCAL 0.02")    # RsInstrument.Internal.InstrumentErrors.TimeoutException: Query '*STB?'
    # # rth.write_str("CHAN1:POS -2.5")       # RsInstrument.Internal.InstrumentErrors.TimeoutException: Query '*STB?'
    # # rth.write_str("TRIG:LEV1:VAL 0.05")   # RsInstrument.Internal.InstrumentErrors.TimeoutException: Query '*STB?'
    #
    # # rth.write_str("TRIG:MODE SING")   # RsInstrument.Internal.InstrumentErrors.TimeoutException: Query '*STB?'
    # start = time()
    # # rth.write_str_with_opc("RUN")
    # stop = time()
    # print('RTH triggered, capturing data ...')
    # print(f'Number of sample points: {rth.query_float("ACQ:POIN?")}')
    # print(f'Data capturing elapsed time: {stop - start:.3f}sec')

    # GET DATA ===================================================================
    # # 1=binary -------------------------------------------------------------------
    # start = time()
    # rth.write_str("FORMat:DATA INT,16")
    # rth.bin_int_numbers_format = BinIntFormat.Integer16_2bytes
    # rth.data_chunk_size = 100000  # transfer in blocks of 100k bytes (default)
    # data_bin = rth.query_bin_or_ascii_int_list("CHAN:DATA?")
    # print(f"{data_bin=}")
    #
    # # ch1_scale = rth.query_float("CHAN1:SCAL?")
    # # ch1_offs = rth.query_float("CHAN1:OFFS?")
    # # ch1_pos = rth.query_float("CHAN1:POS?")
    # #
    # # # see RTH manual for details -> Transfer of Waveform Data
    # # factor = ch1_scale * 8 / (255 * 256)
    # # offs = ch1_offs - ch1_pos * ch1_scale
    # # # apply multiplication factor and offset to the raw ADC values
    # # data_bin = [(x * factor + offs) for x in data_bin]
    #
    # print(f'Binary waveform transfer elapsed time: {time() - start:.3f}sec')
    #
    # plt.title('Binary waveform')
    # plt.figure(1)
    # plt.plot(data_bin)

    # 2=ASCII -------------------------------------------------------------------
    # start = time()
    # rth.write_str("FORM:DATA ASC")  # ascii
    # rth.data_chunk_size = 100000  # transfer in blocks of 100k bytes (default)
    # data_asc = rth.query_bin_or_ascii_float_list("CHAN:DATA?")
    # print(f"{data_asc=}")
    #
    # print(f'ASCII waveform transfer elapsed time: {time() - start:.3f}sec')
    #
    # plt.title('ASCII waveform')
    # plt.figure(2)
    # plt.plot(data_asc)
    # plt.show()

    # FINAL ===================================================================
    rth.close()


# ======================================================================================================================
@pytest.fixture(scope="session")
def rth1004() -> Rth1004:
    with Rth1004() as rth1004:
        yield rth1004


@pytest.fixture(scope="session")
def uart() -> 'SerialClient_FirstFree':
    from base_aux.buses.m1_serial2_client_derivatives import SerialClient_FirstFree

    uart = SerialClient_FirstFree()
    uart.connect()
    yield uart


# ----------------------------------------------------------------------------------------------------------------------
def test_1__screenshot(rth1004):
    rth1004.screenshot_save()


def test_2__chan_state(rth1004):
    rth1004.cmd__setup("chan1:state on")
    rth1004.cmd__query_value("chan1:state?")
    rth1004.cmd__setup("chan1:state off")
    rth1004.cmd__query_value("chan1:state?")


def test_3__array(rth1004):
    rth1004.cmd__query_array(1, plot=True)
    rth1004.cmd__query_array(2, plot=True)
    rth1004.cmd__query_array(3, plot=True)


def test_4__trigger(rth1004, uart):
    rth1004.call__autoscale()
    rth1004.call__trigger(2)
    rth1004.cmd__query_array(1, plot=True)
    uart.write_read(f"_{randint(100, 999)}rand")
    rth1004.cmd__query_array(1, plot=True)

def test_4__trigger_value(rth1004, uart):
    rth1004.call__autoscale()
    rth1004.setup_scale(0.001)

    rth1004.call__trigger(2)
    uart.write_read(f"qr12")
    rth1004.cmd__query_array(1, plot=True)


def test_5__meas(rth1004, uart):
    rth1004.call__autoscale()
    rth1004.meas_set()
    rth1004.meas_get()

    rth1004.call__trigger(2)
    rth1004.meas_get()
    rth1004.cmd__query_array(1, plot=True)
    rth1004.meas_get()
    uart.write_read(f"_{randint(100, 999)}rand")
    rth1004.meas_get()
    rth1004.cmd__query_array(1, plot=True)
    rth1004.meas_get()


def test_6__cursor(rth1004, uart):
    rth1004.call__autoscale()
    rth1004.setup_scale(0.001)

    rth1004.meas_set()
    rth1004.cursor_set()

    rth1004.meas_get()
    rth1004.cursor_get()

    rth1004.call__trigger(2)
    rth1004.meas_get()
    rth1004.cursor_get()
    # rth1004.cmd__query_array(1, plot=True)
    rth1004.meas_get()
    rth1004.cursor_get()
    uart.write_read(f"_{randint(100, 999)}rand")
    rth1004.meas_get()
    rth1004.cursor_get()
    rth1004.cmd__query_array(1, plot=True)
    rth1004.meas_get()
    rth1004.cursor_get()


# ======================================================================================================================
