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
    START_BYTE: int = 0xFF
    PROTO_SHORTACK: int = 0x6F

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
    address=None
    baudrate=0

    port=None
    timeout=3
    connretries=5
    connected=False

    def __init__(self, address=DEFAULT_ADDRESS, baudrate=DEFAULT_BAUDRATE):
        self.address=address
        self.baudrate=baudrate

    # ------------------------------------------------------------------------------------------------------------------
    def connect(self) -> bool:
        print('SERPORT:connecting to',self.address,'@',self.baudrate)
        for t in range(0,self.connretries):
            try:
                if t>0: print('retrying...',t)
                #self.port=self.serial.Serial(self.address,self.baudrate, timeout=self.timeout)
                self.port=serial.serial_for_url(self.address,self.baudrate, timeout=self.timeout)
                self.connected=True
                break
            except Exception as e:
                print('PORTCONN_ERR:',e)
                sleep(1)

        if not self.connected:
            print('ERRPORTCONN: cannot connect to',self.address,'- too many retries. Aborting.')
            return False

        print('SERPORT:connected')
        return True

    def disconnect(self) -> None:
        if self.port==None:
            print('SERPORT:neverOpened')
            return
        self.port.close()
        print('SERPORT:closed')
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
        self.in_waiting()
        self.port.reset_input_buffer()
        return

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
    dodelay = False

    usesocket=False
    comm=None

    timeout=3
    retries=3 # command send retries, low level
    retriescmd=3 # setting command retries
    #  waitretries=20 # response wait retries
    waitretries=50 # response wait retries
    retrydelay=0.05 # response wait

    expectshort=False   # expect short single-byte reply confirmation
    expectans=False
    longpacketcnt=0
    longpacketcntold=0

    offoff=False        # switch output off at program close
    stopoff=False

    instrtype=None
    ADU=2       # read from instrtype, this is default; possibly specify in config

    # ------------------------------------------------------------------------------------------------------------------
    def __init__(self, address: str = DEFAULT_ADDRESS, baudrate: int = DEFAULT_BAUDRATE):
        self.comm = LowLevelSerial(address, baudrate)

        self.buf=[]
        self.packet=[]
        self.packetlong=[]

    # ------------------------------------------------------------------------------------------------------------------
    def connect(self):
        self.comm.connect()

    def disconnect(self):
        if self.offoff:
            self.cmd_set__off()
        self.comm.disconnect()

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

    # ------------------------------------------------------------------------------------------------------------------
    # Bluetooth initialization:
    # AT+BMDL24_BLE

    # https://github.com/devanlai/webvoltmeter/blob/master/REVERSE.md
    # DL24P protocol, 1-per-second, 36-byte: (pfct=power factor, bk=backlight)
    #                  x4               x8               xc               x10              x14              x18              x1c              x20
    #                  4                8                12               16               20               24               28               32
    # [FF][55][01][02] [00][00][00][00] [00][00][00][00] [12][00][00][00] [00][00][00][00] [00][00][00][00] [00][17][00][00] [0A][33][3c][00] [00][00][00][E1]
    # [FF][55][01][02] [00][00][33][00] [00][00][00][00] [12][00][00][00] [00][00][00][00] [00][00][00][00] [00][17][00][00] [0A][33][3c][00] [00][00][00][9C]
    #              01   -voltage--  -milliamps-  ---power---  ----energy-----  --price?--   -freq-  -pfct-   -temp-                   bk
    #              02   -voltage--  -milliamps-  -amphours--  ----energy-----  --price?--           -pfct-   -temp-  --hhhh---mm--ss  bk
    #              03   -voltage--  -milliamps-  -amphours--  ----energy-----   usbd+   usbd-   -temp-  --hhhh---mm--ss  bk
    #             ADU      0.1v       0.001a       0.01Ah

    # command packet: (unspec=00, except ADU=1..3)
    # FF 55 11 <adu> <a2> <a3> 00 <a4> <a5> <checksum>
    # clr_all         01
    # clr_cap         02
    # clr_time        03
    # set_bklit       21                val
    # set_cost        22 [23:16] 00 [15:8][7:0]
    # butt_set        31
    # butt_ok         32
    # butt_right      33
    # butt_left       34


    # https://github.com/misdoro/Electronic_load_px100/blob/master/protocol_PX-100_2_70.md
    # PX100 command packet:
    #            B1 B2 [cmd] [d1] [d2] B6
    # on/off            01    xx   00       xx=01 for on, 00 for off
    # set current       02    xx   yy       xx=integer, yy=decimal (00..99d)
    # set cutoff v      03    xx   yy       ""
    # set timeout       04    xx   yy       xxyy as unsigned int in seconds
    # reset counters    05    00   00
    #
    # command response: 0x6F = self.PROTO_SHORTACK
    #
    # query response data:
    #               cmd:   CA CB [d1] [d2] [d3] CE CF
    # load enabled   10           00   00   xx          xx=00 or 01
    # measured mV    11           xx   yy   zz          xxyyzz, 24bit int
    # measured mA    12           xx   yy   zz
    # timer value    13           hh   mm   ss
    # cap mAh        14           xx   yy   zz
    # cap mWh        15           xx   yy   zz
    # mosfet 'c      16           xx   yy   zz
    # set current    17           xx   yy   zz          10s mA
    # set cutoff     18           xx   yy   zz          10s mV
    # set timer      19           hh   mm   ss

    def flushbuf(self,discard=False,cmt=''):
        disc=False # was anything discarded?
        if discard:
            disc=True
            print(f'discard: {cmt} {self.buf.pop(0):02x}')
        while len(self.buf)>0:
            if (self.expectshort and self.buf[0]==NameBytes.PROTO_SHORTACK) \
                    or (self.expectans and self.buf[0]==0xCA) \
                    or (self.buf[0]==0xff):
                return True
            if not disc: disc=True;print('discard:')
            print(f' {self.buf.pop(0):02x}')
        return False

    def clearbuf(self):
        self.buf=[]

    def recvpacket(self):
        if not self.flushbuf():
            return False

        if self.buf[0]==NameBytes.PROTO_SHORTACK:
            self.packet=[self.buf.pop(0)]
            self.expectshort=False
            return True

        while len(self.buf)>0:
            if self.buf[0]==0xCA:
                if len(self.buf)<7: return False # too short
                if self.buf[1]!=0xCB or self.buf[5]!=0xCE or self.buf[6]!=0xCF:
                    self.flushbuf(discard=True,cmt='in_shortreply');continue
                self.packet=self.buf[:7].copy()
                self.buf=self.buf[7:]
                return True
            if self.buf[0]==0xFF:
                if len(self.buf)<3: return False
                if self.buf[1]==0x55: #self.flushbuf(discard=True,cmt='2');continue
                    if self.buf[2]==0x01: # FF 55 01 - repeated status message
                        if len(self.buf)<36: return False
                        self.packetlong=self.buf[:36].copy()
                        self.buf=self.buf[36:]
                        if self.check_crc(self.packetlong): return True
                        self.packetlong=[]
                        return False
                    if self.buf[2]==0x02: # FF 55 02 - 8-byte command response
                        if len(self.buf)<8: return False
                        self.packet=self.buf[:8].copy()
                        self.buf=self.buf[8:]
                        if self.packet[3]==1: s='reply'
                        elif self.packet[3]==3: s='reply:UNSUPPORTED'
                        else: s=f'reply:UNKNOWN:{self.packet[3]:02x}'
                        if self.check_crc(self.packet): return True
                        self.packet=[]
                        return False
            self.flushbuf(discard=True,cmt='in_statusmsg')
        return False

    def handlelongpacket(self):
        #                  4                8                12               16               20               24               28               32
        # [FF][55][01][02] [00][00][00][00] [00][00][00][00] [12][00][00][00] [00][00][00][00] [00][00][00][00] [00][17][00][00] [0A][33][3c][00] [00][00][00][E1]
        # [FF][55][01][02] [00][00][33][00] [00][00][00][00] [12][00][00][00] [00][00][00][00] [00][00][00][00] [00][17][00][00] [0A][33][3c][00] [00][00][00][9C]
        #              01   -voltage--  -milliamps-  ---power---  ----energy-----  --price?--   -freq-  -pfct-   -temp-                   bk
        #              02   -voltage--  -milliamps-  -amphours--  ----energy-----  --price?--           -pfct-   -temp-  --hhhh---mm--ss  bk
        #              03   -voltage--  -milliamps-  -amphours--  ----energy-----   usbd+   usbd-   -temp-  --hhhh---mm--ss  bk
        #             ADU      0.1v       0.001a       0.01Ah
        self.longpacketcnt+=1
        a={}
        l=self.packetlong
        self.instrtype=l[3]
        self.ADU=self.instrtype
        # for ADU=2; todo, other decoding
        a['V']=int__from_bytes(l,4, 3)/10
        a['A']=int__from_bytes(l,7, 3)/1000
        a['temp']=int__from_bytes(l,24, 3)
        #a['aH']=getint24(l,10)/100
        #a['energy']=getint24(l,13)
        #a['price']=getint24(l,16)/100
        self.packetlong=[]

    def read_data(self):
        in_waiting=self.comm.in_waiting()
        if in_waiting==0:
            return False
        r=self.comm.read(in_waiting)
        for x in r: self.buf.append(x)
        r=self.recvpacket()
        if r and self.packetlong!=[]:
            self.handlelongpacket()
            r=False
        return r

    def waitreply(self,expectshort=False,retries=0):
        if retries<1:
            retries=self.waitretries
        for t in range(0,retries):
            sleep(self.retrydelay)
            self.packet=[]
            self.read_data()
            if self.packet!=[]:
                if self.packet[0]==NameBytes.PROTO_SHORTACK and not expectshort:
                    continue
                return True
        print('REPLY TIMEOUT')
        return False

    # _WRITE -----------------------------------------------------------------------------------------------------------
    def _send_px100cmd_raw(self, cmd: int, value: float | int = 0) -> bool:
        value_paired = float__split_integer_and_fraction(value)
        print(f"[_send_px100cmd_raw]{cmd.to_bytes()}/{value=}/{value_paired=}")
        packet=pack('>BBBBBB',0xb1,0xb2,cmd,value_paired[0],value_paired[1],0xb6)
        # packet=pack('>BBBBBBBB', 0xFF, 0x55,0xb1,0xb2,cmd,d[0],d[1],0xb6)     # НЕ БУДЕТ ТАК РАБОТАТЬ не ответит устройство
        print(f"[_send_px100cmd_raw]{packet.hex(':')=}")
        for t in range(0,self.retries):
            if cmd<0x10:
                self.expectshort=True
            else:
                self.expectans=True
            self.clearbuf()
            self.comm.write(packet)
            if self.waitreply(expectshort=(cmd<0x10), retries=self.waitretries*(t+1)):
                return True
            sleep(self.retrydelay)

        print('[_send_px100cmd_raw] FAIL')
        return False

    def _send_atorch_raw(self, cmd, d=[0, 0, 0, 0]) -> bool:    # second byte, d[1], seems to always be 0
        # FF 55 11 <adu> <a2> <a3> 00 <a4> <a5> <checksum>
        packet = pack('>BBBBBBBBB', 0xff, 0x55, 0x11, self.ADU, cmd, d[0], d[1], d[2], d[3])
        sum = self.get_crc(packet[2:])
        packet = packet + pack('>B', sum)

        for t in range(0,self.retries):
            sleep(self.retrydelay)
            self.clearbuf()
            self.comm.write(packet)
            if self.waitreply():
                return True
        return False

    def _px100_query(self, cmd, id='', div=1) -> float | int | None:
        if not self._send_px100cmd_raw(cmd):
            return
        if self.packet[:2] != [0xCA, 0xCB] or self.packet[-2:] != [0xCE, 0xCF]:
            self.packet=[]
            return None
        val = int__from_bytes(self.packet,2, 3)
        self.packet=[]
        if div != 1:
            return val/div
        return val

    # SET --------------------------------------------------------------------------------------------------------------
    def _cmd_set__onoff(self, val) -> bool:
        return self._send_px100cmd_raw(NameBytes.CMD_SET__ONOFF, val)

    def cmd_set__on(self) -> bool:
        return self._cmd_set__onoff(1)

    def cmd_set__off(self) -> bool:
        return self._cmd_set__onoff(0)

    def cmd_set__current(self, val=0) -> bool:
        return self._send_px100cmd_raw(NameBytes.CMD_SET__CURRENT, val)

    def cmd_set__cutoff(self, val=0) -> bool:
        return self._send_px100cmd_raw(NameBytes.CMD_SET__CUTOFF, val)

    def cmd_reset__counters(self) -> bool:
        return self._send_px100cmd_raw(NameBytes.CMD_RESET__COUNTERS)

    # GET --------------------------------------------------------------------------------------------------------------
    def cmd_get__onoff(self):
        return self._px100_query(NameBytes.CMD_GET__ONOFF, id='onoff')

    def cmd_get__preset_current(self):
        return self._px100_query(NameBytes.CMD_GET__PRESETCURRENT, id='Iset', div=100)

    def cmd_get__preset_cutoff(self):
        return self._px100_query(NameBytes.CMD_GET__PRESETCUTOFF, id='Ucutoff', div=100)

    # GET --------------------------------------------------------------------------------------------------------------
    def cmd_meas__volt(self, div=1000):
        return self._px100_query(NameBytes.CMD_GETV, id='V', div=div)

    def cmd_meas__amp(self, div=1000):
        return self._px100_query(NameBytes.CMD_GETA, id='A', div=div)

    def cmd_meas__ah(self, div=1000):
        return self._px100_query(NameBytes.CMD_GETMAH, id='Ah', div=div)

    def cmd_meas__wh(self, div=1000):
        return self._px100_query(NameBytes.CMD_GETMWH, id='Wh', div=div)

    def cmd_meas__temp(self):
        return self._px100_query(NameBytes.CMD_GETTEMP, id='C')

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

    # GET --------------------------------------------------------------------------------------------------------------
    def cmd_button(self,butt):
        return self._send_atorch_raw(butt)

    def setamp(self,val,rel,verify=True):
        if rel: val=val+self.cmd_get__preset_current()
        val=round(val,2) # for readback
        if val<0: val=0
        if val>CURRENT_LIMIT: val=CURRENT_LIMIT
        for x in range(0,self.retriescmd):
            self.cmd_set__current(val)
            if not verify: return True
            res=self.cmd_get__preset_current()
            if res==val: return True
            print(f'ERR: cannot set current, desired={val}, actual={res}')
        print('ERR: current set failed')
        return False

    def setcutoff(self,val,verify=True):
        val=round(val,2) # for readback
        if val<0: val=0
        if val>255.2: val=255.2
        for x in range(0,self.retriescmd):
            self.cmd_set__cutoff(val)
            if not verify: return True
            res=self.cmd_get__preset_cutoff()
            if res==val: return True
            print(f'ERR: cannot set cutoff voltage, desired={val}, actual={res}')
        print('ERR: cutoff voltage set failed')
        return False

    # ------------------------------------------------------------------------------------------------------------------
    def read_monitor(self, count: int = None):
        while count is None or count > 0:
            inwaiting = self.comm.in_waiting()
            if inwaiting:
                print()
                print(f"0={inwaiting=}")
                read_byte = self.comm.read()
                print(f"1={read_byte=}")

                if read_byte == NameBytes.START_BYTE.to_bytes():
                    if count is not None:
                        count -= 1
                    read_package = self.comm.read(35)
                    print(f"[{count+1}]{(NameBytes.START_BYTE.to_bytes() + read_package).hex(':')=}")
                    parse_package = {
                      'type_msg':   int(read_package[2]),     # 0x02: report
                      'type_dev':   int(read_package[3]),     # 0x02: report
                      'V':      int__from_bytes(read_package, 4, 2) / 10,
                      'A':      int__from_bytes(read_package, 7, 3) / 1000,
                      'Ah':     int__from_bytes(read_package, 10, 2) / 100,
                      'Wh':     int__from_bytes(read_package, 13, 3) / 0.1,
                      'price':  int__from_bytes(read_package, 17, 3) / 100,
                      'C':      int__from_bytes(read_package, 24, 1),
                      'h':      int__from_bytes(read_package, 25, 2),
                      'm':      int__from_bytes(read_package, 27, 1),

                      's':     int(read_package[28]),
                      '29':     int(read_package[29]),
                      'backlight': int(read_package[30]),
                    }

                    print(json.dumps(parse_package, indent=2))
            else:
                # -----------------------
                time.sleep(0.5)


# ======================================================================================================================
def test_1__instr():
    device=AtorchDl24()
    device.connect()

    device.cmd_readstate()
    device.read_monitor(1)


# ======================================================================================================================
