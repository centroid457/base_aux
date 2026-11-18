import time
from datetime import datetime
import json
from struct import pack
from time import sleep
import serial


# ======================================================================================================================
DEFAULT_ADDRESS = 'COM5'
DEFAULT_BAUDRATE = 9600
CURRENT_LIMIT = 24.1


# ======================================================================================================================
PKG_SCHEMAS = dict(
    monitor={
            # name: (index, count, validator, be),
            "start_bytes": (0, 2, [0xFF, 0x55]),
            "msg_type": (2, 1, 0x01),
            "dev_type": (3, 1),
            "voltage": (4, 3),
            "current": (7, 3),
            "power": (10, 3),
            "power_counter": (13, 4),
            "price": (17, 3),
            "frequency": (20, 2),
            "pfactor": (22, 2),
            "temp": (24, 2),
            "h": (26, 2),
            "m": (28, 1),
            "s": (29, 1),
            "backlight": (30, 1),
            "unk1": (31, 1),
            "unk2": (32, 1),
            "unk3": (33, 1),
            "unk4": (34, 1),
            "crc": (35, 1),
        },
    cmd_request={
        "start_bytes": (0, 2, [0xB1, 0xB2]),
        "cmd": (2, 1),
        "value": (3, 2),
        "stop_bytes": (5, 1, [0xb6,]),
    },
    cmd_responce={
        "start_bytes": (0, 2, [0xCA, 0xCB]),
        "value": (2, 3),
        "stop_bytes": (35, 1, [0xCE, 0xCF]),
    }
)


class Base_BytePackage:
    def __init__(self, source: list[int] | bytes, schema):
        self.source: list[int] | bytes = source
        self.schema: dict[str, tuple[int, int] | tuple[int, int, bool]] = schema

    @property
    def length_expected(self) -> int:
        pass

    @property
    def source_bytes(self) -> bytes:
        pass

    @property
    def source_ints(self) -> list[int]:
        pass

    def __str__(self):
        pass


# ======================================================================================================================
class NameBytes:
    # ATORCH ---------------------------------------------
    START_BYTE: int = 0xFF

    # PX100 ----------------------------------------------
    SINGLEBYTE_ACK: int = 0x6F  # one byte acknowledgment - подтверждение команды установки

    # CMDS -------------
    CMD_A_CLRALL = 0x01
    CMD_A_CLRCAP = 0x02
    CMD_A_CLRTIME = 0x03
    CMD_A_SETBACKLIGHT = 0x21
    CMD_A_SETCOST = 0x22
    CMD_A_BUTTON_SET = 0x31
    CMD_A_BUTTON_OK = 0x32
    CMD_A_BUTTON_RIGHT = 0x33
    CMD_A_BUTTON_LEFT = 0x34

    BUTTON_SETUP = CMD_A_BUTTON_SET
    BUTTON_ONOFF = CMD_A_BUTTON_OK
    BUTTON_PLUS = CMD_A_BUTTON_RIGHT
    BUTTON_MINUS = CMD_A_BUTTON_LEFT

    CMD_SET__ONOFF = 0x01
    CMD_SET__CURRENT = 0x02
    CMD_SET__CUTOFF = 0x03
    CMD_SETTIMEOUT = 0x04
    CMD_RESET__COUNTERS = 0x05

    CMD_GET__ONOFF = 0x10
    CMD_GETV = 0x11
    CMD_GETA = 0x12
    CMD_GETTIMER = 0x13
    CMD_GETMAH = 0x14
    CMD_GETMWH = 0x15
    CMD_GETTEMP = 0x16
    CMD_GET__PRESETCUTOFF = 0x18
    CMD_GET__PRESETCURRENT = 0x17
    CMD_GETSETTIMER = 0x19


# ======================================================================================================================
class LowLevelSerial:
    address: str = None
    baudrate: int = 0

    port: serial.Serial = None
    timeout=3
    connretries=5

    def __init__(self, address=DEFAULT_ADDRESS, baudrate=DEFAULT_BAUDRATE):
        self.address = address
        self.baudrate = baudrate

    # ------------------------------------------------------------------------------------------------------------------
    def connect(self) -> bool:
        print('SERPORT:connecting to',self.address,'@',self.baudrate)
        for t in range(0,self.connretries):
            try:
                if t>0: print('retrying...',t)
                #self.port=self.serial.Serial(self.address,self.baudrate, timeout=self.timeout)
                self.port = serial.serial_for_url(self.address,self.baudrate, timeout=self.timeout)
                break
            except Exception as e:
                print('PORTCONN_ERR:',e)
                sleep(1)

        if self.port is None:
            print(f'[{self.address}.connect()] FAIl cannot connect to', self.address, '- too many retries. Aborting.')
            return False

        print(f'[{self.address}.connect()] OK')
        return True

    def disconnect(self) -> None:
        if self.port is None:
            print(f'[{self.address}.disconnect()]neverOpened')
            return
        self.port.close()
        print(f'[{self.address}.disconnect()]closed')
        return

    # ------------------------------------------------------------------------------------------------------------------
    def write(self, data: bytes) -> bool:
        print(f"[{self.address}.write()]{data.hex(':')}")
        sent_bytes = self.port.write(data)
        return sent_bytes > 0

    def read(self,l=1) -> bytes:
        data=self.port.read(l)
        print(f"[{self.address}.read()]len={len(data)}/{data.hex(':')}")
        return data

    # ------------------------------------------------------------------------------------------------------------------
    def rbuf_flush(self) -> None:
        # self.in_waiting()
        self.port.reset_input_buffer()

    def in_waiting(self) -> int:
        in_waiting = self.port.in_waiting
        # print(f"[{self.address}.in_waiting()]{in_waiting}")
        return in_waiting


# ======================================================================================================================
def int__from_bytes(source: bytes | list[int], start: int = 0, count: int = 1, bigendian: bool = True):
    return int.from_bytes(source[start:start+count], 'big' if bigendian else "little")


def float__split_integer_and_fraction(source: float | int) -> tuple[int, int]:
    """
    GOAL
    prepare float value to use in bytes
    """
    p1_int = int(source)
    p2_fract = int((source-p1_int)*100)
    return (p1_int, p2_fract)


# ======================================================================================================================
class AtorchDl24:
    con: LowLevelSerial = None

    timeout=3
    retries=3 # command send retries, low level
    retriescmd_verify=3 # setting command retries
    waitretries=50 # response wait retries
    retrydelay=0.05 # response wait

    offoff=False        # switch output off at program close

    ADU=2       # read from instrtype, this is default; possibly specify in config

    # ------------------------------------------------------------------------------------------------------------------
    def __init__(self, address: str = DEFAULT_ADDRESS):
        self.con = LowLevelSerial(address, DEFAULT_BAUDRATE)
        self._px100_last_reply: list[int] = []

    # ------------------------------------------------------------------------------------------------------------------
    def connect(self):
        self.con.connect()

    def disconnect(self):
        if self.offoff:
            self.cmd_set__off()
        self.con.disconnect()

    # ------------------------------------------------------------------------------------------------------------------
    def get_crc(self, data: bytes):
        sum=0
        #for x in range(2,len(data)-1): sum+=data[x]
        for x in range(0,len(data)):
            sum+=data[x]
        sum=(sum^0x44) & 0xff
        return sum # dummy function

    def check_crc(self, data: bytes):
        sum=self.get_crc(data[2:-1])
        if sum==data[-1]:
            return True

    # _WRITE -----------------------------------------------------------------------------------------------------------
    def _send_px100__cmd(self, cmd: int, value: float | int = 0) -> bool:
        """
        SET OR QUERY
        """
        value_paired = float__split_integer_and_fraction(value)
        print(f"[_write_px100]{cmd.to_bytes()}/{value=}/{value_paired=}")
        packet=pack('>BBBBBB',0xb1,0xb2,cmd,value_paired[0],value_paired[1],0xb6)
        # packet=pack('>BBBBBBBB', 0xFF, 0x55,0xb1,0xb2,cmd,d[0],d[1],0xb6)     # НЕ БУДЕТ ТАК РАБОТАТЬ не ответит устройство
        print(f"[_write_px100]{packet.hex(':')=}")
        for t in range(0,self.retries):
            self.con.write(packet)
            if self._wait_px100__reply():
                return True
            sleep(self.retrydelay)

        print('[_write_px100] FAIL')
        return False

    def _wait_px100__reply(self) -> bool:
        """
        GOAL
        wait both reply variants for px100
        1. setup
        2. singleByte ack
        """
        data_read = b''
        for _ in range(self.waitretries):
            sleep(self.retrydelay)

            in_waiting = self.con.in_waiting()
            if in_waiting:
                data_read += self.con.read(in_waiting)

            if data_read[:1] == bytes([NameBytes.SINGLEBYTE_ACK]):
                self._px100_last_reply = [NameBytes.SINGLEBYTE_ACK]
                return True

            i = data_read.find(b'\xca\xcb')
            if i >= 0 and len(data_read) >= i + 7:
                cand = data_read[i:i + 7]
                if cand[-2:] == b'\xce\xcf':
                    self._px100_last_reply = list(cand)
                    return True
        return False

    def _query_px100__value(self, cmd, div: int = 1) -> float | int | None:
        if not self._send_px100__cmd(cmd):
            return
        if self._px100_last_reply[:2] != [0xCA, 0xCB] or self._px100_last_reply[-2:] != [0xCE, 0xCF]:
            self._px100_last_reply=[]
            return None
        val = int__from_bytes(self._px100_last_reply, 2, 3)
        self._px100_last_reply=[]
        if div != 1:
            return val/div
        return val

    def _write_atorch(self, cmd, d=[0, 0, 0, 0]) -> bool:    # second byte, d[1], seems to always be 0
        # FF 55 11 <adu> <a2> <a3> 00 <a4> <a5> <checksum>
        packet = pack('>BBBBBBBBB', 0xff, 0x55, 0x11, self.ADU, cmd, d[0], d[1], d[2], d[3])
        sum = self.get_crc(packet[2:])
        packet = packet + pack('>B', sum)

        for t in range(0,self.retries):
            sleep(self.retrydelay)
            # self.clearbuf()
            self.con.write(packet)
            # if self.waitreply():
            #     return True
        return False

    # SET --------------------------------------------------------------------------------------------------------------
    def _cmd_set__onoff(self, val) -> bool:
        return self._send_px100__cmd(NameBytes.CMD_SET__ONOFF, val)

    def cmd_set__on(self) -> bool:
        return self._cmd_set__onoff(1)

    def cmd_set__off(self) -> bool:
        return self._cmd_set__onoff(0)

    def cmd_set__current(self, val=0) -> bool:
        return self._send_px100__cmd(NameBytes.CMD_SET__CURRENT, val)

    def cmd_set__cutoff(self, val=0) -> bool:
        return self._send_px100__cmd(NameBytes.CMD_SET__CUTOFF, val)

    def cmd_reset__counters(self) -> bool:
        return self._send_px100__cmd(NameBytes.CMD_RESET__COUNTERS)

    # GET --------------------------------------------------------------------------------------------------------------
    def cmd_get__onoff(self):
        return self._query_px100__value(NameBytes.CMD_GET__ONOFF)

    def cmd_get__preset_current(self):
        return self._query_px100__value(NameBytes.CMD_GET__PRESETCURRENT, div=100)

    def cmd_get__preset_cutoff(self):
        return self._query_px100__value(NameBytes.CMD_GET__PRESETCUTOFF, div=100)

    # GET --------------------------------------------------------------------------------------------------------------
    def cmd_meas__volt(self, div=1000):
        return self._query_px100__value(NameBytes.CMD_GETV, div=div)

    def cmd_meas__amp(self, div=1000):
        return self._query_px100__value(NameBytes.CMD_GETA, div=div)

    def cmd_meas__ah(self, div=1000):
        return self._query_px100__value(NameBytes.CMD_GETMAH, div=div)

    def cmd_meas__wh(self, div=1000):
        return self._query_px100__value(NameBytes.CMD_GETMWH, div=div)

    def cmd_meas__temp(self):
        return self._query_px100__value(NameBytes.CMD_GETTEMP)

    # GET --------------------------------------------------------------------------------------------------------------
    def cmd_readstate(self):
        result={}
        result['time']=datetime.now().isoformat()[:23]
        result['onoff']=self.cmd_get__onoff()
        result['V']=self.cmd_meas__volt()
        result['A']=self.cmd_meas__amp()
        result['Ah']=self.cmd_meas__ah()
        result['Wh']=self.cmd_meas__wh()
        result['C']=self.cmd_meas__temp()
        result['Iset']=self.cmd_get__preset_current()
        result['Vcut']=self.cmd_get__preset_cutoff()
        print(json.dumps(result, indent=2))
        return result

    # SET --------------------------------------------------------------------------------------------------------------
    def cmd_button(self,butt):
        return self._write_atorch(butt)

    def set__preset_current(self, val, rel, verify: bool = True):
        if rel:
            val=val+self.cmd_get__preset_current()
        val=round(val,2)    # for readback
        if val<0:
            val=0
        if val>CURRENT_LIMIT:
            val=CURRENT_LIMIT

        for x in range(0, self.retriescmd_verify):
            self.cmd_set__current(val)
            if not verify:
                return True
            res = self.cmd_get__preset_current()
            if res == val:
                return True
            print(f'ERR: cannot set current, desired={val}, actual={res}')
        print('ERR: current set failed')
        return False

    def set__cutoff(self, val, verify: bool = True):
        val=round(val,2) # for readback
        if val<0:
            val=0
        if val>255.2:
            val=255.2
        for x in range(0, self.retriescmd_verify):
            self.cmd_set__cutoff(val)
            if not verify:
                return True
            res=self.cmd_get__preset_cutoff()
            if res==val:
                return True
            print(f'ERR: cannot set cutoff voltage, desired={val}, actual={res}')
        print('ERR: cutoff voltage set failed')
        return False

    # ------------------------------------------------------------------------------------------------------------------
    def read__periodic_frame(self, count: int = None) -> dict[str, int | float]:
        parse_package = {}
        while count is None or count > 0:
            inwaiting = self.con.in_waiting()
            if inwaiting:
                print()
                print(f"0={inwaiting=}")
                read_byte = self.con.read()
                print(f"1={read_byte=}")

                if read_byte == NameBytes.START_BYTE.to_bytes():
                    if count is not None:
                        count -= 1
                    read_package = self.con.read(35)
                    print(f"[{count+1}]{(NameBytes.START_BYTE.to_bytes() + read_package).hex(':')=}")
                    parse_package = {
                      'type_msg':   int(read_package[2]),     # 0x02: report
                      'type_dev':   int(read_package[3]),
                      'V':          int__from_bytes(read_package, 4, 2) / 10,
                      'A':          int__from_bytes(read_package, 7, 3) / 1000,
                      'Ah':         int__from_bytes(read_package, 10, 2) / 100,
                      'Wh':         int__from_bytes(read_package, 13, 3) / 0.1,
                      'price':      int__from_bytes(read_package, 17, 3) / 100,
                      'C':          int__from_bytes(read_package, 24, 1),

                      'h':          int__from_bytes(read_package, 25, 2),
                      'm':          int__from_bytes(read_package, 27, 1),
                      's':          int(read_package[28]),
                      '29':         int(read_package[29]),
                      'backlight':  int(read_package[30]),
                    }

                    print(json.dumps(parse_package, indent=2))
            else:
                # -----------------------
                time.sleep(0.5)

        return parse_package


# ======================================================================================================================
def test_1__instr():
    device=AtorchDl24()
    device.connect()

    device.cmd_readstate()
    device.read__periodic_frame(1)


# ======================================================================================================================
