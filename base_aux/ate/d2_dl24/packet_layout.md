
https://github.com/CursedHardware/atorch-console/blob/master/docs/protocol-design.md#command

# 0=PACKETS BLOCKS
not for all!!!

Offset	Field	        Block size	Note
00	    Magic Header	2 byte	    FF 55=stable
02	    Message Type	1 byte	    Variants
03	    Payload		    ANY byte    
Last byte	Checksum	1 byte	    Checksum Algorithm


# 1block=2bytes=START BYTES
FF 55

# 2block=1byte=MSG TYPE
Value	Payload size    Note
01	    32 byte	        Report
02	    4 byte	        Reply
11	    6 byte	        Command

# 3block=1byte=Device Type
01		AC Meter Report
02		DC Meter Report
03		USB Meter Report

