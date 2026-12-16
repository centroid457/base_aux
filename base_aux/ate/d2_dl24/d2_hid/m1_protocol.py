from base_aux.bytes.d2_layout.m1_layout import *


# ======================================================================================================================
class Layouts_Dl24Hid:
    request_int8 = BytePkgLayoutSimple1(
        dict(
            id='B',
            start='2s',
            reg='B',
            cmd='B',
            arg='B',
            pad='B',
            pad2='B',
            arg2='B',
            stop='2s',
        ), dict(
            id=0,
            start=b'\x55\x05',
            reg=1,
            stop=b'\xEE\xFF',
        ),
        bigendian=True)

    request_float64 = BytePkgLayoutSimple1(
        dict(
            id='B',
            start='2s',
            reg='B',
            cmd='B',
            arg='f',
            stop='2s',
        ), dict(
            id=0,
            start=b'\x55\x05',
            reg=1,
            stop=b'\xEE\xFF',
        ),
        bigendian=True)

    response__meas = BytePkgLayoutSimple1(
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

    response__settings = BytePkgLayoutSimple1(
        dict(
            start='2s',             # o0    b'\xAA\x05'
            reg='B',                # o2    1
            cmd='B',                # o3    0x03

            target='f',             # o4    BE float, setpoint (UNIT FOLLOWS MODE) +изменяемое значение - зависит от РЕЖИМА!!!

            calibrate_temp_ext_C='f',   # o8
            calibrate_ref_V='f',        # o12
            calibrate_ref_A='f',        # o16

            uvp_V='f',              # o20   nameSoft(D_CutOff Volt) [001.0]std  можноМенять D=Discharge?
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
class CmdsSchema_Dl24Hid:
    """
    NOTE
    многим значениям ТРЕБУЕТСЯ ВРЕМЯ НА УСТАНОВКУ!!!
    """
    getSetts =      (0x03, Layouts_Dl24Hid.request_int8)
    getMeas =       (0x05, Layouts_Dl24Hid.request_int8)

    setLang =       (0x20, Layouts_Dl24Hid.request_int8)
    setTarget =     (0x21, Layouts_Dl24Hid.request_float64)
    setBrDisplay =  (0x22, Layouts_Dl24Hid.request_int8)
    setBrStadby =   (0x23, Layouts_Dl24Hid.request_int8)
    setTimeStadbyEnter = (0x24, Layouts_Dl24Hid.request_int8)
    setOnOff =      (0x25, Layouts_Dl24Hid.request_int8)

    setUvp =        (0x29, Layouts_Dl24Hid.request_float64)
    # setOvp =      (0x2A, Layouts_Dl24Hid.request_float64)    # нельзя изменить!!!
    # setUcp =      (0x2B, Layouts_Dl24Hid.request_float64)    # нельзя изменить!!!
    setOcp =        (0x2C, Layouts_Dl24Hid.request_float64)
    setOpp =        (0x2D, Layouts_Dl24Hid.request_float64)
    setOtpExt =     (0x2E, Layouts_Dl24Hid.request_float64)
    setOtpMos =     (0x2F, Layouts_Dl24Hid.request_float64)

    setTimeDischH = (0x31, Layouts_Dl24Hid.request_int8)
    setTimeDischM = (0x31, Layouts_Dl24Hid.request_int8)

    restoreSetts =  (0x33, Layouts_Dl24Hid.request_int8)
    clearData =     (0x34, Layouts_Dl24Hid.request_int8)

    activateCC =    (0x47, Layouts_Dl24Hid.request_int8)
    activateCV =    (0x48, Layouts_Dl24Hid.request_int8)
    activateCR =    (0x49, Layouts_Dl24Hid.request_int8)
    activateCP =    (0x4A, Layouts_Dl24Hid.request_int8)


# ======================================================================================================================
