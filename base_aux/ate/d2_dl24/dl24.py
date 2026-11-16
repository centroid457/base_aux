import time
from datetime import datetime
import json
from struct import pack
from time import sleep
from sys import argv,exit,stdin,stderr
from select import select

import serial


# ======================================================================================================================
DEFAULT_ADDRESS = 'COM5'
DEFAULT_BAUDRATE = 9600
CURRENT_LIMIT = 24.1


# ======================================================================================================================
class NameBytes:
    START_BYTE: int = 0xFF
    PROTO_SHORTACK: int = 0x6F

    # CMDS -------------
    CMD_A_CLRALL = 0x01
    CMD_A_CLRCAP=0x02
    CMD_A_CLRTIME=0x03
    CMD_A_SETBACKLIGHT=0x21
    CMD_A_SETCOST=0x22
    CMD_A_BUTTON_SET=0x31
    CMD_A_BUTTON_OK=0x32
    CMD_A_BUTTON_RIGHT=0x33
    CMD_A_BUTTON_LEFT=0x34

    BUTTON_SETUP=CMD_A_BUTTON_SET
    BUTTON_ONOFF=CMD_A_BUTTON_OK
    BUTTON_PLUS=CMD_A_BUTTON_RIGHT
    BUTTON_MINUS=CMD_A_BUTTON_LEFT

    CMD_ONOFF=0x01
    CMD_SETCURRENT=0x02
    CMD_SETCUTOFF=0x03
    CMD_SETTIMEOUT=0x04
    CMD_RESET=0x05

    CMD_GETONOFF=0x10
    CMD_GETV=0x11
    CMD_GETA=0x12
    CMD_GETTIMER=0x13
    CMD_GETMAH=0x14
    CMD_GETMWH=0x15
    CMD_GETTEMP=0x16
    CMD_GETSETCUTOFF=0x18
    CMD_GETSETCURRENT=0x17
    CMD_GETSETTIMER=0x19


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
        print(f"[{self.address}.read()]{data.hex(':')}")
        return data

    # ------------------------------------------------------------------------------------------------------------------
    def rbuf_flush(self) -> None:
        self.in_waiting()
        self.port.reset_input_buffer()
        return

    def in_waiting(self) -> int:
        in_waiting = self.port.in_waiting
        print(f"[{self.address}.in_waiting()]{in_waiting}")
        return in_waiting


# ======================================================================================================================
def getint24(l,n):
    return (l[n]<<16) + (l[n+1]<<8) + l[n+2]


def getint16(l,n):
    return (l[n]<<8) + l[n+1]


# ======================================================================================================================
class AtorchDl24:
    dodelay=False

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

    out=None
    stopoff=False

    instrtype=None
    ADU=2       # read from instrtype, this is default; possibly specify in config

    # ------------------------------------------------------------------------------------------------------------------
    def __init__(self, address: str = DEFAULT_ADDRESS, baudrate: int = DEFAULT_BAUDRATE):
        self.comm = LowLevelSerial(address, baudrate)

        self.buf=[]
        self.packet=[]
        self.packetlong=[]
        self.state={}

    # ------------------------------------------------------------------------------------------------------------------
    def connect(self):
        self.comm.connect()

    def disconnect(self):
        if self.offoff:
            self.setOFF()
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

    #  buf=bytearray()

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
        a=self.state
        l=self.packetlong
        self.instrtype=l[3]
        self.ADU=self.instrtype
        # for ADU=2; todo, other decoding
        a['V']=getint24(l,4)/10
        a['A']=getint24(l,7)/1000
        a['temp']=getint16(l,24)
        #a['aH']=getint24(l,10)/100
        #a['energy']=getint24(l,13)
        #a['price']=getint24(l,16)/100
        #print('state',a)
        self.packetlong=[]

    def recvdata(self):
        in_waiting=self.comm.in_waiting()
        if in_waiting==0: return False
        r=self.comm.read(in_waiting)
        for x in r: self.buf.append(x)
        r=self.recvpacket()
        if r and self.packetlong!=[]:
            self.handlelongpacket()
            r=False
        print('receivedAns:',r)
        return r

    def waitreply(self,expectshort=False,retries=0):
        #if retries<1: retries=self.waitretries
        if retries<1:
            retries=self.waitretries
        for t in range(0,retries):
            sleep(self.retrydelay)
            self.packet=[]
            self.recvdata()
            if self.packet!=[]:
                if self.packet[0]==NameBytes.PROTO_SHORTACK and not expectshort: continue
                return True
        print('REPLY TIMEOUT')
        return False

    # _WRITE -----------------------------------------------------------------------------------------------------------
    def _send_px100cmd_raw(self, cmd: int, d=[0, 0]):
        print(f"[_send_px100cmd_raw]{cmd.to_bytes()}/{d}")
        packet=pack('>BBBBBB',0xb1,0xb2,cmd,d[0],d[1],0xb6)
        print(f"[_send_px100cmd_raw]{packet.hex(':')=}")
        for t in range(0,self.retries):
            if cmd<0x10:
                self.expectshort=True
            else:
                self.expectans=True
            sleep(self.retrydelay)
            self.clearbuf()
            self.comm.write(packet)
            if self.waitreply(expectshort=(cmd<0x10), retries=self.waitretries*(t+1)):
                return True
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

    def _px100_query(self, cmd, id='', div=1):
        r=self._send_px100cmd_raw(cmd)
        if not r:
            print(f'ERR: no PX100 response ({id})')
            return None
        if self.packet[0] != 0xCA or self.packet[1] != 0xCB or self.packet[5] != 0xCE or self.packet[6] != 0xCF:
            self.packet=[]
            return None
        val=getint24(self.packet,2)
        self.packet=[]
        if div != 1:
            return val/div
        return val

    def _float2pair(self, f):
        int1=int(f)
        int2=int((f-int1)*100)
        return [int1,int2]

    # SET --------------------------------------------------------------------------------------------------------------
    def cmd_setcurrent(self,val=0):
        r=self._send_px100cmd_raw(NameBytes.CMD_SETCURRENT, self._float2pair(val))
        if not r: print('ERR: cannot write command!')

    def cmd_setcutoff(self,val=0):
        r=self._send_px100cmd_raw(NameBytes.CMD_SETCUTOFF, self._float2pair(val))
        if not r: print('ERR: cannot write command!')

    def cmd_setonoff(self,val=0):
        r=self._send_px100cmd_raw(NameBytes.CMD_ONOFF, [val, 0])
        if not r: print('ERR: cannot write command!')

    def setOnOff(self,val,verify=True):
        if val!=0 and val!=1: val=0 # todo, error
        for x in range(0,self.retriescmd):
            self.cmd_setonoff(val)
            if not verify: return True
            res=self.cmd_getonoff()
            if res==val: return True
            print(f'ERR: cannot set output, desired={val}, actual={res}')
        print('ERR: output set failed')
        return False

    def setON(self):
        self.setOnOff(1)

    def setOFF(self):
        self.setOnOff(0)

    def cmd_resetcounters(self):
        r=self._send_px100cmd_raw(NameBytes.CMD_RESET)
        if not r: print('ERR: cannot write command!')

    # GET --------------------------------------------------------------------------------------------------------------
    def cmd_getonoff(self):
        res=self._px100_query(NameBytes.CMD_GETONOFF, id='onoff')
        self.out=res
        return res

    def cmd_getvolt(self,div=1000):
        return self._px100_query(NameBytes.CMD_GETV, id='getvolt', div=div)

    def cmd_getamp(self,div=1000):
        return self._px100_query(NameBytes.CMD_GETA, id='getcurrent', div=div)

    def cmd_getsetcurrent(self):
        return self._px100_query(NameBytes.CMD_GETSETCURRENT, id='setcurrent', div=100)

    def cmd_getsetcutoff(self):
        return self._px100_query(NameBytes.CMD_GETSETCUTOFF, id='setcutoff', div=100)

    def cmd_getah(self,div=1000):
        return self._px100_query(NameBytes.CMD_GETMAH, id='Ah', div=div)

    def cmd_getwh(self,div=1000):
        return self._px100_query(NameBytes.CMD_GETMWH, id='Wh', div=div)

    def cmd_gettemp(self):
        return self._px100_query(NameBytes.CMD_GETTEMP, id='temp')

    def cmd_readstate(self,energy=True,limits=True,temp=True,timestr=None,short=True,listenonly=False):
        #return self.state
        a={}

        if timestr!=None: a['time']=timestr
        if not listenonly:
            a['out']=self.cmd_getonoff()
            self.out=a['out']

        a.update(self.state)
        if listenonly: return a

        a['V']=self.cmd_getvolt()
        if short: return a

        a['A']=self.cmd_getamp()
        if energy:
            a['Ah']=self.cmd_getah()
            a['Wh']=self.cmd_getwh()
        if limits:
            a['Iset']=self.cmd_getsetcurrent()
            a['Vcut']=self.cmd_getsetcutoff()
        if temp:
            a['temp']=self.cmd_gettemp()
        return a

    # GET --------------------------------------------------------------------------------------------------------------
    def cmd_button(self,butt):
        return self._send_atorch_raw(butt, d=[0, 0, 0, 0])

    def setamp(self,val,rel,verify=True):
        if rel: val=val+self.cmd_getsetcurrent()
        val=round(val,2) # for readback
        if val<0: val=0
        if val>CURRENT_LIMIT: val=CURRENT_LIMIT
        for x in range(0,self.retriescmd):
            self.cmd_setcurrent(val)
            if not verify: return True
            res=self.cmd_getsetcurrent()
            if res==val: return True
            print(f'ERR: cannot set current, desired={val}, actual={res}')
        print('ERR: current set failed')
        return False

    def setcutoff(self,val,verify=True):
        val=round(val,2) # for readback
        if val<0: val=0
        if val>255.2: val=255.2
        for x in range(0,self.retriescmd):
            self.cmd_setcutoff(val)
            if not verify: return True
            res=self.cmd_getsetcutoff()
            if res==val: return True
            print(f'ERR: cannot set cutoff voltage, desired={val}, actual={res}')
        print('ERR: cutoff voltage set failed')
        return False

    # ------------------------------------------------------------------------------------------------------------------
    def printtype(self):
        typeid={1:'AC sensor',2:'DC sensor',3:'DC/USB sensor'}
        while self.instrtype==None:
            self.recvdata()
        print(f'TYPE: {self.instrtype},',typeid[self.instrtype] if self.instrtype in typeid else 'unknown')

    def printstate(self,opts=''):
        # print('          opts:  J=JSON, S=short (V/A only), T=show time, U=show UTC time, A=show all, B=force battery, M=minimize queries, L=listen-only')
        opts=opts.upper()
        energy=True
        limits=True
        temp=True
        showtime=False
        showtimeutc=False
        listenonly=False
        minimize=True
        if 'S' in opts: energy=False;limits=False;temp=False;minimize=False
        if 'A' in opts: energy=True;limits=True;temp=True;minimize=False
        if 'B' in opts: energy=True
        if 'T' in opts: showtime=True
        if 'U' in opts: showtimeutc=True;showtime=True
        if 'L' in opts: listenonly=True
        if 'M' in opts: minimize=True
        timestr=None
        if showtime:
            if showtimeutc:
                timestr=datetime.utcnow().isoformat()[:23]
            else: timestr=datetime.now().isoformat()[:23]
        a=self.cmd_readstate(energy=energy,limits=limits,temp=temp,timestr=timestr,short=minimize,listenonly=listenonly)
        print(json.dumps(a))

    def show_long(self):
        count = 0
        while True:
            inwaiting = self.comm.in_waiting()
            print(f"0={inwaiting=}")
            if inwaiting > 0:
                print()
                read_byte = self.comm.read()
                print(f"1={read_byte=}")

                if read_byte == NameBytes.START_BYTE.to_bytes():
                    count += 1
                    read_package = self.comm.read(35)
                    print(f"[{count}]{read_package.hex(':')=}")
                    parse_package = {
                      'type':  int(read_package[3]),     # 0x02: report
                      'vlt':   int.from_bytes(read_package[4:7],  byteorder='big') / 10,
                      'cur':   int.from_bytes(read_package[7:10], byteorder='big') / 1000,
                      'watt':  int.from_bytes(read_package[10:13], byteorder='big') / 10,
                      'wh':    int.from_bytes(read_package[13:17], byteorder='big') / 100,
                      'price': int.from_bytes(read_package[17:20], byteorder='big') / 100,
                      'temp':  int.from_bytes(read_package[24:26], byteorder='big'),
                      'h':     int.from_bytes(read_package[26:28], byteorder='big'),
                      'm':     int(read_package[28]),
                      's':     int(read_package[29]),
                      'backlight': int(read_package[30]),
                    }

                    print(f"{parse_package=}")
            else:
                # -----------------------
                time.sleep(0.5)


# ======================================================================================================================
# class StringCmds:
#     """
#     ЭТО ПРЕОБРАЗОВАТЕЛЬ UPPER LEVEL!!! когда стирочные команды выполняются в консоли терминала ко скрипту! - TODO: DEPRECATE DELETE
#     """
#     def __init__(self, address: str = DEFAULT_ADDRESS, baudrate: int = DEFAULT_BAUDRATE):
#         self.address = address
#         self.baudrate = baudrate
#         self.instr=AtorchDl24(self.address, self.baudrate)
#
#     # console input with timeout, returns '' when timeout, False when stdin closed
#     def timeout_stdin(self,timeout=0.1):
#         inputs, outputs, errors = select([stdin], [], [], timeout)
#         if not inputs: return ''
#         s=stdin.readline()
#         if len(s)==0: return False # stdin closed
#         return s.strip()
#
#     # return float and if it is absolute or relative
#     def floatrel(self,val):
#         rel=False
#         if val[0]=='+' or val[0]=='-':
#             rel=True
#         f=float(val)
#         return f,rel
#
#     def handlecommand(self, cmdorig, singlelisten=False):
#         help = False
#         print(f'{cmdorig=}')
#         cmdarr=(cmdorig+':::').upper().split(':')   # enforce minimal length of parameters array
#         cmd=cmdarr[0]
#         if cmd=='':
#             return True
#
#         # single-word queries
#         elif cmd=='QV':
#             print(self.instr.cmd_getvolt())
#         elif cmd=='QA' or cmd=='QI':
#             print(self.instr.cmd_getamp())
#         #    elif cmd=='QBV' or cmd=='QVB':
#         #      if help: print('  QBV            query battery voltage');return False
#         #      self.instr.sync();print(self.instr.getreg('V_BAT')/self.instr.vmult)
#         elif cmd=='QMV':
#             if help: print('  QMV            query actual voltage, integer millivolts');return False
#             print(self.instr.cmd_getvolt(div=1))
#         elif cmd=='QMA':
#             if help: print('  QMA            query actual current, integer milliamps');return False
#             print(self.instr.cmd_getamp(div=1))
#         elif cmd=='QVCUT':
#             if help: print('  QVCUT          query cutoff voltage');return False
#             print(self.instr.cmd_getsetcutoff())
#         elif cmd=='QOUT':
#             if help: print('  QOUT           query output state');return False
#             print(self.instr.cmd_getonoff())
#         #    elif cmd=='QTE':
#         #      if help: print('  QTE            query external temperature');return False
#         #      self.instr.sync();print(self.instr.getreg('EXT_C'))
#         elif cmd=='QTI':
#             if help: print('  QTI            query internal temperature');return False
#             print(self.instr.cmd_gettemp())
#
#         # energy counters
#         elif cmd=='RESET':
#             if help: print('  RESET          reset energy counters');return False
#             self.instr.cmd_resetcounters()
#         elif cmd=='QAH':
#             if help: print('  QAH            query amp-hour counter');return False
#             print(self.instr.cmd_getah(div=1000))
#         elif cmd=='QMAH':
#             if help: print('  QMAH           query amp-hour counter in integer mAh');return False
#             print(self.instr.cmd_getah(div=1))
#         elif cmd=='QWH':
#             if help: print('  QWH            query watt-hour counter');return False
#             print(self.instr.cmd_getwh(div=1000))
#         elif cmd=='QMWH':   # query watt-hour counter in integer mWh
#             print(self.instr.cmd_getwh(div=1))
#
#         # output switch control
#         elif cmd=='ON':
#             if help: print('  ON             enable output');return False
#             self.instr.setON()
#         elif cmd=='OFF':
#             if help: print('  OFF            disable output');return False
#             self.instr.setOFF()
#         elif cmd=='TOGGLE':
#             if help: print('  TOGGLE         toggle output');return False
#             self.instr.setTOGGLE()
#
#         # volt/amp settings
#         elif cmd[-4:]=='VCUT':
#             if help: print('  nn.nnVCUT      set cutoff voltage');return False
#             try: val,rel=self.floatrel(cmd[:-4])
#             except: print('[Unknown voltage to set:',cmd,']',file=stderr);return False
#             if rel: print('[No relative value for voltage cutoff!]');return False
#             self.instr.setcutoff(val)
#         elif cmd[-2:]=='MA':
#             if help: print('  nn.nnMA        set output current');return False
#             try: val,rel=self.floatrel(cmd[:-2])
#             except: print('[Unknown current to set:',cmd,']',file=stderr);return False
#             self.instr.setamp(val/1000,rel=rel)
#         elif cmd[-1:]=='A':
#             if help: print('  nn.nnA         set output current');return False
#             try: val,rel=self.floatrel(cmd[:-1])
#             except: print('[Unknown current to set:',cmd,']',file=stderr);return False
#             self.instr.setamp(val,rel=rel)
#
#         # take commands from stdin, help-only here
#         elif cmd in ['STDIN']:
#             if help: print('  STDIN          read commands from stdin');return False
#             #self.instr.bat=True
#
#         elif cmd=='LISTEN':
#             if help: print('  LISTEN[:opts[:count]]  listen to status reports, query data, handle stdin')
#             if help: print('  LISTEN[:opts[:off]]    listen, until off')
#             if help: self.instr.printstate();return False
#             stopoff=False;cnt=-1
#             if cmdarr[2]=='': pass
#             elif cmdarr[2].upper()=='OFF': stopoff=True
#             else:
#                 try: cnt=int(cmdarr[2])
#                 except: print('[Unknown count:',cmdorig,']');return False
#                 if cmdarr[2].upper()=='OFF': stopoff=True
#
#             while True:
#                 if not singlelisten:
#                     s=self.timeout_stdin()
#                     if s:
#                         #print('STDIN:',s)
#                         if s.upper()[:6]=='LISTEN': print('ERR: cannot recurse LISTEN',file=stderr);continue
#                         if self.handlecommand(s,True): self.handlecommand(s,False) # check validity, execute if good
#                 self.instr.recvdata()
#                 if self.instr.gotupdate():
#                     #print(self.instr.state,self.instr.cmd_readstate())
#                     #d=self.instr.state.copy()
#                     #d.update(self.instr.cmd_readstate())
#                     #print(d)
#                     self.instr.printstate(opts=cmdarr[1])
#                     if singlelisten: break
#                     cnt-=1
#                     if cnt==0: break
#                     if (stopoff or self.instr.stopoff) and self.instr.out==0: break
#
#         # output formatting
#         elif cmd in ['LINE','ONELINE']:
#             pass
#
#         elif cmd in ['WAIT']:
#             if help: print('  WAIT           wait for communication from device');return False
#
#         elif cmd in ['ROBUST']:
#             if help: print('  ROBUST         increase timeouts and retries');return False
#             self.instr.robust=True
#
#         elif cmd in ['OFFOFF']:
#             if help: print('  OFFOFF         switch output off on program exit');return False
#             self.instr.offoff=True
#
#         elif cmd in ['STOPOFF']:
#             if help: print('  STOPOFF        stop loop on output off');return False
#             self.instr.stopoff=True
#
#         # verbosity
#         elif cmd in ['VERB']:
#             if help:
#                 print('  VERB[:opts]    list operations')
#                 return False
#
#         # force delay in processing
#         elif cmd[:5]=='SLEEP':
#             if help: print('  SLEEPxx        sleep for xx seconds');return False
#             s=cmd[5:]+cmdarr[1]
#             if s!='':
#                 try: secs=float(s)
#                 except: print('['+cmd+': Unknown delay to set:',s,']');return False
#             else: secs=1
#
#             for x in range(0,int(secs/0.1)):
#                 sleep(0.1)
#                 self.instr.recvdata()
#
#         # perform loop, help and validation only here
#         elif cmd=='LOOP':
#             if help: print('  LOOP:[xx]      loop for xx time or endless if not specified');return False
#             no=cmdarr[1]
#             if no!='':
#                 try: int(no)
#                 except: print('[Unknown loops count:',cmd,' seen as "'+no+'" ]');return False
#
#         # show device type
#         elif cmd=='TYPE':
#             if help: print('  TYPE           print detected device type');return False
#             self.instr.printtype()
#
#         # show device type
#         elif cmd=='BUTTON':
#             if help: print('  BUTTON:[+-SO]  press button (Plus, Minus, Setup, OnOff)');return False
#             butt=cmdarr[1][:1].upper()
#             if   butt=='+': b=self.instr.BUTTON_PLUS
#             elif butt=='-': b=self.instr.BUTTON_MINUS
#             elif butt=='S': b=self.instr.BUTTON_SETUP
#             elif butt=='O': b=self.instr.BUTTON_ONOFF
#             else: print('[Unknown button code:'+cmdorig+' ]');return False
#             self.instr.cmd_button(b)
#
#         elif cmd=='RAWPROTO':
#             if help: print('  RAWPROTO:xx[:xx:xx:xx:xx]   raw Atorch protocol send, cmd + 4 payloads');return False
#             try: barr=bytearray.fromhex((cmdorig[9:]+' 00 00 00 00 00').replace(':',' '))[:5]
#             except: print('[cannot interpret hex string: "'+cmdorig+'" ]');return False
#             self.instr.send_atorch_raw(barr[0],d=barr[1:])
#
#         elif cmd=='RAWPX100':
#             if help: print('  RAWPX100:xx[:xx:xx]         raw PX100 protocol send, cmd + 2 payloads');return False
#             try: barr=bytearray.fromhex((cmdorig[9:]+' 00 00 00').replace(':',' '))[:3]
#             except: print('[cannot interpret hex string: "'+cmdorig+'" ]');return False
#             self.instr.send_px100cmd_raw(barr[0],d=barr[1:])
#
#         elif cmd=='RAWSEND':
#             if help: print('  RAWSEND:xx[:xx:xx:...]      raw serial protocol data send');return False
#             try: barr=bytearray.fromhex(cmdorig[8:].replace(':',' '))
#             except: print('[cannot interpret hex string: "'+cmdorig+'" ]');return False
#             self.instr.comm.send(barr)
#             sleep(0.1)
#             self.instr.waitreply(retries=30)
#
#         elif cmd=='NORETRY':
#             if help: print('  NORETRY                     do not retry timeouted commands');return False
#             self.instr.retriescmd=1
#             self.instr.retries=1
#
#         elif cmd in ['STATE','STAT','STATUS']:
#             if help: print('  STATE[:opts]   print setting state in JSON format')
#             self.instr.printstate(opts=cmdarr[1])
#
#         elif cmd in ['JSTATE','JSTAT','JSTATUS','STATEJ','STATJ','STATUSJ']:
#             if help: print('  STATEJ[:opts]  print setting state in JSON format, like opts=J')
#             self.instr.printstate(opts='J'+cmdarr[1])
#             #if self.instr.stopoff and self.instr.out==0:
#
#         else: print('[Unknown command:',cmdorig,']',file=stderr);return False
#
#         return True
#
#     def handlecommands(self,cmds):
#         print("COMMANDS:",cmds)
#         for x in cmds:
#             self.handlecommand(x,False)

pass


# ======================================================================================================================
def test_0__simple():
    with serial.Serial(DEFAULT_ADDRESS, 9600) as ser:
        count = 0
        while True:
            inwaiting = ser.inWaiting()
            print(f"0={inwaiting=}")
            if inwaiting > 0:
                print()
                read_byte = ser.read()
                print(f"1={read_byte=}")

                if read_byte == NameBytes.START_BYTE.to_bytes():
                    count += 1
                    read_package = ser.read(35)
                    print(f"[{count}]{read_package.hex(':')=}")
                    parse_package = {
                      'type':  int(read_package[3]),     # 0x02: report
                      'vlt':   int.from_bytes(read_package[4:7],  byteorder='big') / 10,
                      'cur':   int.from_bytes(read_package[7:10], byteorder='big') / 1000,
                      'watt':  int.from_bytes(read_package[10:13], byteorder='big') / 10,
                      'wh':    int.from_bytes(read_package[13:17], byteorder='big') / 100,
                      'price': int.from_bytes(read_package[17:20], byteorder='big') / 100,
                      'temp':  int.from_bytes(read_package[24:26], byteorder='big'),
                      'h':     int.from_bytes(read_package[26:28], byteorder='big'),
                      'm':     int(read_package[28]),
                      's':     int(read_package[29]),
                      'backlight': int(read_package[30]),
                    }

                    print(f"{parse_package=}")
            else:
                # -----------------------
                time.sleep(0.5)


# ======================================================================================================================
def test_1__instr():
    device=AtorchDl24()
    device.connect()

    device.printstate()
    device.show_long()


# ======================================================================================================================
def test_2__stringCmds():
    pass
    # cmds=['STATE', ]
    #
    # device=StringCmds()
    # device.instr.connect()
    #
    # try:
    #     device.handlecommands(cmds)
    # except KeyboardInterrupt:
    #     pass
    # finally:
    #     device.instr.close()


# ======================================================================================================================
