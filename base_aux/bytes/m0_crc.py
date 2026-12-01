from typing import *


# ======================================================================================================================
# SPECIAL -------------------
def crc8__atorch_dl24(payload: bytes) -> int:
    """
    крайне нетиповой!

    АЛГОРИТМ
    суммируются все байты полезной нагрузки,
    результат берётся по модулю 256, затем XOR с 0x44.
    """
    return (sum(payload) ^ 0x44) & 0xFF


# ======================================================================================================================
# COMMON -------------------
def crc8__sae_j1850(data: bytes) -> int:
    """
    нет стандартной функции в модулях
    в автомобильных шинах (AUTOSAR),

    Polynomial=0x1D, Init=0xFF, RefIn=False, RefOut=False, XorOut=0xFF
    """
    crc = 0xFF
    for byte in data:
        crc ^= byte
        for _ in range(8):
            if crc & 0x80:
                crc = ((crc << 1) ^ 0x1D) & 0xFF
            else:
                crc = (crc << 1) & 0xFF
    return crc ^ 0xFF


# ======================================================================================================================
def crc16__modbus(data: bytes) -> int:
    """
    нет стандартной функции в модулях
    Самый популярный промышленный CRC, встречается в Modbus RTU

    Polynomial=0x8005 (reflected 0xA001), Init=0xFFFF, RefIn=True, RefOut=True, XorOut=0x0000
    """
    crc = 0xFFFF
    for byte in data:
        crc ^= byte
        for _ in range(8):
            if crc & 0x0001:
                crc = (crc >> 1) ^ 0xA001
            else:
                crc >>= 1
    return crc


# ======================================================================================================================
def crc16__ccitt(data: bytes) -> int:
    """
    нет стандартной функции в модулях
    Телекоммуникационный стандарт, используется в X.25 и HDLC

    Polynomial=0x1021, Init=0xFFFF, RefIn=False, RefOut=False, XorOut=0x0000
    """
    crc = 0xFFFF
    for byte in data:
        crc ^= byte << 8
        for _ in range(8):
            if crc & 0x8000:
                crc = ((crc << 1) ^ 0x1021) & 0xFFFF
            else:
                crc = (crc << 1) & 0xFFFF
    return crc


# ======================================================================================================================
def crc32__ethernet(data: bytes) -> int:
    """
    Стандартный CRC-32, используемый в Ethernet, ZIP, PNG, gzip.
    тоесть можно заменить на обычную функцию CRC32!
        zlib.crc32(data) — возвращает 32-битное беззнаковое целое .
        binascii.crc32(data) — идентичная реализация (для истории)


    Polynomial=0x04C11DB7 (reflected 0xEDB88320), Init=0xFFFFFFFF, RefIn=True, RefOut=True, XorOut=0xFFFFFFFF
    """
    crc = 0xFFFFFFFF
    for byte in data:
        crc ^= byte
        for _ in range(8):
            if crc & 0x0001:
                crc = (crc >> 1) ^ 0xEDB88320
            else:
                crc >>= 1
    return crc ^ 0xFFFFFFFF


# ======================================================================================================================
