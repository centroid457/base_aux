from base_aux.ate.d2_dl24.d2_hid.m0_byte_layout import *


# ======================================================================================================================
class Layouts_Dl24Hid:
    request = BytePkgLayout(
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

    response__meas = BytePkgLayout(
        dict(
            start='2s',             # o0    [b'\xAA\x05']
            reg='B',                # o2    [1]
            cmd='B',                # o3    [0x05]
            pad0='I',               # o4    [0]всегда

            voltage_mV='I',         # o8    ÷1000 -> V  [0...5245...] отображается 5,245V
            current_mA='I',         # o12   ÷1000 -> A  [0...999...] отображается 0,999A
            power_mW='I',           # o16   ÷1000 -> W  [0...5094...] отображается 5,09W
            resistance_mOhm='I',    # o20   [OFF=9999991 отобр 9999.99ohm, ON=5094 отобр 5.09ohm] (просто формула R=V/I)

            energy_mWh='I',         # o24   ÷1000 -> Wh [410399 +отобр ENE 410.399Wh]
            capacity_mmAh='I',      # o28   ÷1000^2 -> mAh  [21423004  +отобр 214230mAh (004 даже не отображается!)]

            temp_cpu_mC='I',        # o32
            temp_ext_mC='I',        # o36   ÷1000 -> °C (внешний щуп)
            temp_mos_mC='I',        # o40   ÷1000 -> °C (MOS)

            fan_mRPM='I',           # o44

            unk48='I',              # o48   [0]всегда
            onoff='I',              # o52   [0=OFF, 1=ON]
            unk56='I',              # o56   [0]всегда

            unk60='s',              # o60   [OFF=0x20=0b00100000, ON=0xA0=10100000 /реально!] PROBE_FLAG 0x20=щуп отсутствует/0x00=щуп есть ---> ВРАНЬЕ!!! это не оно!!!
            tail0='B',              # o61   [0]всегда
            stop='2s',              # o62   b'\xEE\xFF'
        ), dict(
            start=b'\xAA\x05',
            reg=1,
            cmd=0x05,
            pad0=0,
            # ...
            tail0=0,
            stop=b'\xEE\xFF',
        ),
        bigendian=False)   # measurements — little-endian!

    response__settings = BytePkgLayout(
        dict(
            start='2s',             # o0    b'\xAA\x05'
            reg='B',                # o2    1
            cmd='B',                # o3    0x03

            target='f',             # o4    BE float, setpoint (UNIT FOLLOWS MODE) +изменяемое значение - зависит от РЕЖИМА!!!

            calibrate_temp_ext_C='f',   # o8
            calibrate_ref_V='f',        # o12
            calibrate_ref_A='f',        # o16

            uvp_V='f',              # o20   nameSoft(D_CutOff Volt) [001.0]std  можноМенять
            ovp_V='f',              # o24   nameSoft(C_CutOff Volt) [36.0]std   нельзяМенятьPC!!!
            ucp_A='f',              # o28   nameSoft(C_CutOff Amp)  [00.05]std  нельзяМенятьPC!!!
            ocp_A='f',              # o32   nameSoft(FULL,I)        [25.0]std   можноМенять
            opp_W='f',              # o36   nameSoft(OverPower)     [185.0]std  можноМенять
            otp_ext_C='f',          # o40   nameSoft(Over Ext.Temp) [75.0]std   можноМенять
            otp_mos_C='f',          # o44   nameSoft(Over TempMOS)  [100.0]std  можноМенять

            modeCVRP='B',           # o48   [0=CC,1=CV,2=CR,3=CP]строго
            lang='B',               # o49   [1=CN,3=EN]строго

            brightness_display='B', # o50   [1-9]строго
            brightness_standby='B', # o51   [1-9]строго

            time_standby_enter='B', # o52   [10-60]строго
            time_discharge_h='B',   # o53   [0-255]строго
            time_discharge_m='B',   # o54   [0-255]строго

            tail66x7='7s',          # o55   [66 66 66 66  66 66 66]строго
            stop='2s',              # o62   b'\xEE\xFF'
        ), dict(
            start=b'\xAA\x05',
            reg=1,
            cmd=0x03,
            # ...
            stop=b'\xEE\xFF',
        ),
        bigendian=True)


# ======================================================================================================================
class Cmds_Dl24Hid:
    # CONTROLS ---------------------------------------------------------------------------
    # отправка - beep и отработка и вклчюение вентилятора
    # повторная отправка - только beep!
    turnOFF = Layouts_Dl24Hid.request.build(cmd=0x25, arg=0)   # bytearray([0x00, 0x55, 0x05, 0x01,  0x25, 0x00,   0xEE, 0xFF])
    turnON  = Layouts_Dl24Hid.request.build(cmd=0x25, arg=1)    # bytearray([0x00, 0x55, 0x05, 0x01,  0x25, 0x01,   0xEE, 0xFF])

    # после каждой смены режима - устройство ухожит в OFF! +требуется включать заново turnON!!!
    # но если повторить смену - сброса не будет!!!
    modeCC = Layouts_Dl24Hid.request.build(cmd=0x47)   # bytearray([0x00, 0x55, 0x05, 0x01,  0x47,    0xEE, 0xFF])
    modeCV = Layouts_Dl24Hid.request.build(cmd=0x48)   # bytearray([0x00, 0x55, 0x05, 0x01,  0x48,    0xEE, 0xFF])     # OK но появляется какоето предупреждение на экране!!! которое программно не убрать! только кнопкой!
    modeCR = Layouts_Dl24Hid.request.build(cmd=0x49)   # bytearray([0x00, 0x55, 0x05, 0x01,  0x49,    0xEE, 0xFF])
    modeCP = Layouts_Dl24Hid.request.build(cmd=0x4A)   # bytearray([0x00, 0x55, 0x05, 0x01,  0x4A,    0xEE, 0xFF])

    # REAUESTS ---------------------------------------------------------------------------
    request_meas = Layouts_Dl24Hid.request.build(cmd=0x05)   # bytearray([0x00, 0x55, 0x05, 0x01,  0x05,    0xEE, 0xFF])     # запрос измерений
    """
    _write TRY [00:55:05:01:05:EE:FF]
    _write OK result=65
    _read TRY length=64/timeout=2000
    _read [AA:05:01:05:00:00:00:00:6C:14:00:00:00:00:00:00:00:00:00:00:77:96:98:00:07:43:06:00:8C:D1:46:01:60:6D:00:00:AD:C0:00:00:C7:70:00:00:00:00:00:00:00:00:00:00:00:00:00:00:00:00:00:00:20:00:EE:FF]
    """

    request_setts = Layouts_Dl24Hid.request.build(cmd=0x03)   # bbytearray([0x00, 0x55, 0x05, 0x01,  0x03,    0xEE, 0xFF])     # запрос настроек
    """
    _write TRY [00:55:05:01:03:EE:FF]
    _write OK result=65
    _read TRY length=64/timeout=2000
    _read [AA:05:01:03:3F:80:00:00:3F:80:00:00:3F:7E:7B:28:3F:79:D2:6D:40:40:00:00:42:10:00:00:3D:4C:CC:CD:41:C8:00:00:43:39:00:00:42:96:00:00:42:C8:00:00:00:03:09:03:3C:00:02:66:66:66:66:66:66:66:EE:FF]
    """


# ======================================================================================================================
