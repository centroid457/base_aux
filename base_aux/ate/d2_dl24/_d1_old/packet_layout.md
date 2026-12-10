# ТИПЫ ПРОТОКОЛОВ КОММУНИКАЦИИ  
Atorch DL24 существует как минимум два различных формата протоколов
1. древний USB HID (55 05 ... EE FF)
Согласно результатам обратного проектирования, существует аппаратная версия DL24 (с интерфейсом USB HID), 
которая использует совершенно другой протокол кадров (55 05 ... EE FF), несовместимый ни с FF 55, ни с PX100.
2. старый простой PX100 (B1 B2 ... B6)
3. новый "Atorch" (FF 55 ...).





https://github.com/CursedHardware/atorch-console/blob/master/docs/protocol-design.md#command

===================================================
# PROTOCOL-1=PX100

## RESPONSE

1. SHORT OK
0x6F

2. RETURN VALUE 


===================================================
# PROTOCOL-2=ATORCH

## 0=PACKETS BLOCKS
not for all!!!

Offset	Field	        Block size	Note
00	    Magic Header	2 byte	    FF 55=stable
02	    Message Type	1 byte	    Variants
03	    Payload		    ANY byte    
Last byte	Checksum	1 byte	    Checksum Algorithm


## 1block=2bytes=START BYTES
FF 55

## 2block=1byte=MSG TYPE
Value	Payload size    Note
01	    32 byte	        Report periodic
02	    4 byte	        Reply
11	    6 byte	        Command

## 3block=1byte=Device Type
01		AC Meter Report
02		DC Meter Report
03		USB Meter Report



---------------------------------------------------------------------------------------------------------------
Bluetooth initialization:
AT+BMDL24_BLE

https://github.com/devanlai/webvoltmeter/blob/master/REVERSE.md
DL24P protocol, 1-per-second, 36-byte: (pfct=power factor, bk=backlight)
                 x4               x8               xc               x10              x14              x18              x1c              x20
                 4                8                12               16               20               24               28               32
[FF][55][01][02] [00][00][00][00] [00][00][00][00] [12][00][00][00] [00][00][00][00] [00][00][00][00] [00][17][00][00] [0A][33][3c][00] [00][00][00][E1]
[FF][55][01][02] [00][00][33][00] [00][00][00][00] [12][00][00][00] [00][00][00][00] [00][00][00][00] [00][17][00][00] [0A][33][3c][00] [00][00][00][9C]
             01   -voltage--  -milliamps-  ---power---  ----energy-----  --price?--   -freq-  -pfct-   -temp-                   bk
             02   -voltage--  -milliamps-  -amphours--  ----energy-----  --price?--           -pfct-   -temp-  --hhhh---mm--ss  bk
             03   -voltage--  -milliamps-  -amphours--  ----energy-----   usbd+   usbd-   -temp-  --hhhh---mm--ss  bk
            ADU      0.1v       0.001a       0.01Ah

command packet: (unspec=00, except ADU=1..3)
FF 55 11 <adu> <a2> <a3> 00 <a4> <a5> <checksum>
clr_all         01
clr_cap         02
clr_time        03
set_bklit       21                val
set_cost        22 [23:16] 00 [15:8][7:0]
butt_set        31
butt_ok         32
butt_right      33
butt_left       34


https://github.com/misdoro/Electronic_load_px100/blob/master/protocol_PX-100_2_70.md
PX100 command packet:
           B1 B2 [cmd] [d1] [d2] B6
on/off            01    xx   00       xx=01 for on, 00 for off
set current       02    xx   yy       xx=integer, yy=decimal (00..99d)
set cutoff v      03    xx   yy       ""
set timeout       04    xx   yy       xxyy as unsigned int in seconds
reset counters    05    00   00

command response: 0x6F = self.PROTO_SHORTACK

query response data:
              cmd:   CA CB [d1] [d2] [d3] CE CF
load enabled   10           00   00   xx          xx=00 or 01
measured mV    11           xx   yy   zz          xxyyzz, 24bit int
measured mA    12           xx   yy   zz
timer value    13           hh   mm   ss
cap mAh        14           xx   yy   zz
cap mWh        15           xx   yy   zz
mosfet 'c      16           xx   yy   zz
set current    17           xx   yy   zz          10s mA
set cutoff     18           xx   yy   zz          10s mV
set timer      19           hh   mm   ss



---------------------------------------------------------------------------------------------------------------
# CMDS
Electric Reset	FF 55 11 02 01 00 00 00 00 50
Carbon Dioxide Reset	FF 55 11 02 01 00 00 00 00 50
Electric Fees Reset	FF 55 11 02 01 00 00 00 00 50
All Reset	FF 55 11 02 05 00 00 00 00 5C
-	FF 55 11 02 34 00 00 00 00 03
+	FF 55 11 02 33 00 00 00 00 02
Setup	FF 55 11 02 31 00 00 00 00 00
Enter	FF 55 11 02 32 00 00 00 00 01


---------------------------------------------------------------------------------------------------------------
