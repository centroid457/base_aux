from base_aux.bytes.d2_layout.m2_layout import *

from base_aux.bytes.d2_layout.m1_field import *


# ======================================================================================================================
class Layouts_Dl24Hid:
    request_int8 = BytePkgLayout([
        ByteField("id", 'B', 0),
        ByteField("start", '2s', b'\x55\x05'),
        ByteField("reg", 'B', 1),
        ByteField("cmd", 'B'),
        ByteField("arg", 'B'),
        ByteField("pad", 'B'),
        ByteField("pad2", 'B'),
        ByteField("arg2", 'B'),
        ByteField("stop", '2s', b'\xEE\xFF'),
    ])
    request_float64 = BytePkgLayout([
        ByteField("id", 'B', 0),
        ByteField("start", '2s', b'\x55\x05'),
        ByteField("reg", 'B', 1),
        ByteField("cmd", 'B'),
        ByteField("arg", 'f'),
        ByteField("stop", '2s', b'\xEE\xFF'),
    ])

    # ------------------------------------------------------------------------------------------------------------------
    response__meas = BytePkgLayout([
        ByteFieldLE("start", '2s', b'\xAA\x05'),
        ByteFieldLE("reg", 'B', 1),
        ByteFieldLE("cmd", 'B', 0x05),
        ByteFieldLE("pad0", 'I', 0),      # [0]всегда

        ByteFieldLE("voltage_mV", 'I'),   # o8    ÷1000 -> V  [0...5245...] отображается 5,245V
        ByteFieldLE("current_mA", 'I'),   # o12   ÷1000 -> A  [0...999...] отображается 0,999A
        ByteFieldLE("power_mW", 'I'),     # o16   ÷1000 -> W  [0...5094...] отображается 5,09W
        ByteFieldLE("resistance_mOhm", 'I'),     # o20   [OFF=9999991 отобр 9999.99ohm, ON=5094 отобр 5.09ohm] (просто формула R=V/I)

        ByteFieldLE("energy_mWh", 'I'),        # o24   ÷1000 -> Wh [410399 +отобр ENE 410.399Wh]
        ByteFieldLE("capacity_mmAh", 'I'),     # o28   ÷1000^2 -> mAh  [21423004  +отобр 214230mAh (004 даже не отображается!)]

        ByteFieldLE("temp_cpu_mC", 'I'),    # o32
        ByteFieldLE("temp_ext_mC", 'I'),    # o36   ÷1000 -> °C (внешний щуп)
        ByteFieldLE("temp_mos_mC", 'I'),    # o40   ÷1000 -> °C (MOS)

        ByteFieldLE("fan_mRPM", 'I'),     # o44

        ByteFieldLE("unk48", 'I'),   # o48   [0]всегда
        ByteFieldLE("onoff", 'I'),   # o52   [0=OFF, 1=ON]
        ByteFieldLE("unk56", 'I'),   # o56   [0]всегда

        ByteFieldLE("unk60", 's'),   # o60   [OFF=0x20=0b00100000, ON=0xA0=10100000 /реально!] PROBE_FLAG 0x20=щуп отсутствует/0x00=щуп есть ---> ВРАНЬЕ!!! это не оно!!!
        ByteFieldLE("tail0", 'B', 0),    # o61   [0]всегда
        ByteFieldLE("stop", '2s', b'\xEE\xFF'),
    ])
    response__settings = BytePkgLayout([
        ByteField("start", '2s', b'\xAA\x05'),
        ByteField("reg", 'B', 1),
        ByteField("cmd", 'B', 0x03),

        ByteField("target", 'f'), # o4    BE float, setpoint (UNIT FOLLOWS MODE) +изменяемое значение - зависит от РЕЖИМА!!!

        ByteField("calibrate_temp_ext_C", 'f'), # o8
        ByteField("calibrate_ref_V", 'f'), # o12
        ByteField("calibrate_ref_A", 'f'), # o16

        ByteField("uvp_V", 'f'),  # o20   nameSoft(D_CutOff Volt) [001.0]std  можноМенять D=Discharge?
        ByteField("ovp_V", 'f'),  # o24   nameSoft(C_CutOff Volt) [36.0]std   нельзяМенятьPC!!!
        ByteField("ucp_A", 'f'),  # o28   nameSoft(C_CutOff Amp)  [00.05]std  нельзяМенятьPC!!!
        ByteField("ocp_A", 'f'),  # o32   nameSoft(FULL,I)        [25.0]std   можноМенять
        ByteField("opp_W", 'f'),  # o36   nameSoft(OverPower)     [185.0]std  можноМенять

        ByteField("otp_ext_C", 'f'),  # o40   nameSoft(Over Ext.Temp) [75.0]std   можноМенять
        ByteField("otp_mos_C", 'f'),  # o44   nameSoft(Over TempMOS)  [100.0]std  можноМенять

        ByteField("modeCVRP", 'B'),  # o48   [0=CC,1=CV,2=CR,3=CP]строго
        ByteField("lang", 'B'),         # o49   [1=CN,3=EN]строго

        ByteField("brightness_display", 'B'),  # o50   [1-9]строго
        ByteField("brightness_standby", 'B'),  # o51   [1-9]строго

        ByteField("time_standby_enter", 'B'),   # o52   [10-60]строго
        ByteField("time_discharge_h", 'B'),  # o53   [0-255]строго
        ByteField("time_discharge_m", 'B'),  # o54   [0-255]строго

        ByteField("tail66x7", '7s'),    # o55   [66 66 66 66  66 66 66]строго
        ByteField("stop", '2s'),        # o62   b'\xEE\xFF'
    ])

    # ==================================================================================================================
    # многим значениям ТРЕБУЕТСЯ ВРЕМЯ НА УСТАНОВКУ!!!
    @classmethod
    def getSetts(cls) -> bytes:
        return cls.request_int8.build(cmd=0x03)
    @classmethod
    def getMeas(cls) -> bytes:
        return cls.request_int8.build(cmd=0x05)

    @classmethod
    def setLang(cls, value) -> bytes:
        return cls.request_int8.build(cmd=0x20, arg=value)
    @classmethod
    def setTarget(cls, value) -> bytes:
        return cls.request_float64.build(cmd=0x21, arg=value)
    @classmethod
    def setBrDisplay(cls, value) -> bytes:
        return cls.request_int8.build(cmd=0x22, arg=value)
    @classmethod
    def setBrStadby(cls, value) -> bytes:
        return cls.request_int8.build(cmd=0x23, arg=value)
    @classmethod
    def setTimeStadbyEnter(cls, value) -> bytes:
        return cls.request_int8.build(cmd=0x24, arg=value)
    @classmethod
    def setOnOff(cls, value) -> bytes:
        return cls.request_int8.build(cmd=0x25, arg=value)

    @classmethod
    def setUvp(cls, value) -> bytes:
        return cls.request_float64.build(cmd=0x29, arg=value)
    # @classmethod
    # def setOvp(cls, value) -> bytes:
    #     return cls.request_float64.build(cmd=0x2A, arg=value)# нельзя изменить!!!
    # @classmethod
    # def setUcp(cls, value) -> bytes:
    #     return cls.request_float64.build(cmd=0x2B, arg=value)# нельзя изменить!!!
    @classmethod
    def setOcp(cls, value) -> bytes:
        return cls.request_float64.build(cmd=0x2C, arg=value)
    @classmethod
    def setOpp(cls, value) -> bytes:
        return cls.request_float64.build(cmd=0x2D, arg=value)
    @classmethod
    def setOtpExt(cls, value) -> bytes:
        return cls.request_float64.build(cmd=0x2E, arg=value)
    @classmethod
    def setOtpMos(cls, value) -> bytes:
        return cls.request_float64.build(cmd=0x2F, arg=value)

    @classmethod
    def setTimeDischH(cls, value) -> bytes:
        return cls.request_int8.build(cmd=0x31, arg=value)
    @classmethod
    def setTimeDischM(cls, value) -> bytes:
        return cls.request_int8.build(cmd=0x31, arg2=value) # FIXME: гдето здесь ошибка!!!!

    @classmethod
    def restoreSetts(cls) -> bytes:
        return cls.request_int8.build(cmd=0x33)
    @classmethod
    def clearData(cls) -> bytes:
        return cls.request_int8.build(cmd=0x34)

    @classmethod
    def activateCC(cls) -> bytes:
        return cls.request_int8.build(cmd=0x47)
    @classmethod
    def activateCV(cls) -> bytes:
        return cls.request_int8.build(cmd=0x48)
    @classmethod
    def activateCR(cls) -> bytes:
        return cls.request_int8.build(cmd=0x49)
    @classmethod
    def activateCP(cls) -> bytes:
        return cls.request_int8.build(cmd=0x4A)


# ======================================================================================================================
