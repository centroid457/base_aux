from typing import *
import pytest
from random import randint

from RsInstrument import *

from base_aux.ate.m1_rth1004 import Rth1004
from base_aux.base_types.m2_info import ObjectInfo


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
