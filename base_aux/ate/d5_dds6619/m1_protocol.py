from base_aux.bytes.d2_layout.m2_layout import BytePkgLayout
from base_aux.bytes.d2_layout.m1_field import ByteFieldBE, ByteFieldLE
from base_aux.bytes.m2_checksum import crc16__modbus


# ======================================================================================================================
class Layouts_Dds6619:
    """
    DDS6619-039, Modbus-RTU, 9600 8N1, addr=1.

    Подтверждено коробкой + тестами:
      - CRC16-Modbus, LE (младший байт вперёд), по всем байтам ДО CRC
      - данные полей — Big-Endian
      - cmd 0x03 = Holding (настройки: baud/check/id — float BE)
      - cmd 0x04 = Input   (телеметрия: U/I/P/cosφ/freq/energy — Int/Long BE)
      - cmd 0x06 = Write Single Register (стандарт Modbus, на устройстве не проверяли)

    НЕ включено (сеть, на -039 не подтвердилось):
      - 0x0080 voltage, 0x0083 current, 0x0086 power — вернули 0.

    ПОНЯТИЕ РЕГИСТРА
        это не совсем регистр!!! скорее стартовый адрес на регистр!!!
    """

    # ==================================================================================================================
    # ---- чтения регистра — 8 байт ----
    # 01 04 00 00 00 01 31 CA
    request__read = BytePkgLayout([
        ByteFieldBE("addr",  'B', 1),
        ByteFieldBE("cmd",   'B'),   # , 0x04=телеметрия 03=settings
        ByteFieldBE("reg",   'H'),
        ByteFieldBE("count", 'H', 1),
        ByteFieldLE("crc",   'H', cs_func=crc16__modbus),   # LE!
    ])

    # ---- записи регистра (0x06) — 8 байт ----
    request__write = BytePkgLayout([
        ByteFieldBE("addr",  'B', 1),
        ByteFieldBE("cmd",   'B', 0x06),
        ByteFieldBE("reg",   'H'),
        ByteFieldBE("value", 'H'),
        ByteFieldLE("crc",   'H', cs_func=crc16__modbus),
    ])

    # ==================================================================================================================
    # ---- ответ на чтение count=1 (Int, 1 word) — 7 байт ----
    # 01 03 02 46 16 0B EA
    response__read_int = BytePkgLayout([
        ByteFieldBE("addr",  'B', 1),
        ByteFieldBE("cmd",   'B', 0x03),
        ByteFieldBE("count", 'B', 2),
        ByteFieldBE("value", 'H'),
        ByteFieldLE("crc",   'H', cs_func=crc16__modbus),
    ])

    # ---- ответ count=2 как long (0x04: энергия) ----
    response__read_long = BytePkgLayout([
        ByteFieldBE("addr", 'B', 1),
        ByteFieldBE("cmd", 'B', 0x04),
        ByteFieldBE("count", 'B', 4),
        ByteFieldBE("value", 'I'),  # <-- сразу uint32 BE!
        ByteFieldLE("crc", 'H', cs_func=crc16__modbus),
    ])

    # ---- ответ на чтение count=2 (Long/float, 2 words) — 9 байт ----
    # 01 03 04 46 16 00 00 0E BF
    response__read_float = BytePkgLayout([
        ByteFieldBE("addr",  'B', 1),
        ByteFieldBE("cmd",   'B', 0x03),
        ByteFieldBE("count", 'B', 4),
        ByteFieldBE("value", 'f'),
        ByteFieldLE("crc",   'H', cs_func=crc16__modbus),
    ])

    # ==================================================================================================================
    # ---- ответ-исключение (cmd | 0x80) — 5 байт ----
    # 01 83 02 C0 F1
    response__exception = BytePkgLayout([
        ByteFieldBE("addr", 'B', 1),
        ByteFieldBE("cmd",  'B', 0x83),
        ByteFieldBE("code", 'B'),
        ByteFieldLE("crc",  'H', cs_func=crc16__modbus),
    ])


# ======================================================================================================================
class Regs_Dds6619:
    """
    Карта регистров — строго по коробке + подтверждённые тестом адреса.
    (адрес, fmt для struct, scale, unit)
    """
    # --- телеметрия: cmd 0x04, Int/Long BE ---
    VOLTAGE_Ua      = (0x0000, 'H', 0.1,    'V')    # 2205 -> 220.5V  ✅
    CURRENT_Ia      = (0x0003, 'H', 0.01,   'A')    # 0.26A с лампой 60W; масштаб 0.01 (НЕ 0.1 как в коробке!)
    POWER_Pa        = (0x0008, 'H', 1.0,    'W')
    POWER_FACTOR    = (0x0014, 'H', 0.001,  '')     # 1000 -> 1.000 ✅
    FREQUENCY_FR    = (0x001A, 'H', 0.01,   'Hz')   # 5000 -> 50.00Hz ✅

    # «для ENERGY_* поле fmt='I' — условное обозначение 32-бит, реально читается как два H (int, frac)»
    ENERGY_TOTAL    = (0x001D, 'I', 0.01,   'kWh')  # 2w long BE, int@1D frac@1E; 588.5s/шаг при 57.5W ✅
    ENERGY_POS      = (0x0027, 'I', 0.01,   'kWh')  # long 2w, frac=4 ✅

    ENERGY_REV      = (0x0031, 'I', 0.01,   'kWh')      # 0 при активной нагрузке; ненулевое не проверялось
    ENERGY_REACTIVE = (0x003B, 'I', 0.01,   'kVarh')    # 0 при активной нагрузке; ненулевое не проверялось

    # --- настройки: cmd 0x03, float BE ---
    BAUD_RATE       = (0x0000, 'f', 1.0, '')    # 9600.0 ✅
    CHECK_BIT       = (0x0002, 'f', 1.0, '')    # 0=Even, 1=Odd, 2=None ✅ (сейчас 2.0 = None)
    DEV_ADDRESS     = (0x0008, 'f', 1.0, '')    # 1.0 ✅ # Modbus slave ID (коробка: "Mail address")


# ======================================================================================================================
class Cmds_Dds6619:
    getTelemetry = (0x04, Layouts_Dds6619.request__read)
    getSettings  = (0x03, Layouts_Dds6619.request__read)
    writeReg     = (0x06, Layouts_Dds6619.request__write)


# ======================================================================================================================
