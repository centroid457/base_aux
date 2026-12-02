"""
zlib - даёт только 32-битный вариант! нет crc16/8


=================================
ПОЧЕМУ CRC а не простая сумма
---------------------------------
!. sum(payload) может выйти за пределы одного байта
для этого используется 
    sum(payload) & 0xFF

---------------------------------
!!. Простая сумма хуже ловит некоторые типы ошибок
Это главная причина, почему в протоколах используют CRC, а не сумму:

1. Перестановка байтов — sum(b'\x01\x02') == sum(b'\x02\x01') == 3. 
Сумма не заметит, что байты поменялись местами. 
CRC заметит (для большинства перестановок).

2. Парные ошибки — если один байт увеличился на 1, а другой уменьшился на 1, 
сумма не изменится. CRC заметит.

3. Вставка/удаление нулевых байтов — sum(b'\x01\x00') == sum(b'\x01') == 1. 
Сумма не заметит лишний нулевой байт. 
CRC заметит (потому что длина входит в вычисление через сдвиги).

Для обнаружения случайных одиночных ошибок (бит flip) сумма работает нормально. Для обнаружения перестановок и парных ошибок — хуже. Насколько это критично — зависит от того, что ты защищаешь. Для игрушечного устройства на столе — не критично. Для промышленного протокола — критично.

---------------------------------
!!!. XOR с константой 0x44 - не спасают - не улучшает обнаружение ошибок для нестабильного простого XOR!
 XOR с 0x44 — это, скорее всего, «маскировка», чтобы пустой пакет не давал CRC=0 (или чтобы отличать «CRC не посчитан» от «CRC=0»). На детектирующую способность это не влияет: XOR с константой — биекция, она не меняет, какие ошибки обнаруживаются, а какие нет. Так что если ты делаешь своё устройство, ^ 0x44 не нужен, если только у тебя нет конкретной причины (например, «CRC=0 означает "поле не заполнено"»).


=================================
ИТОГИ ПРЕИМУЩЕСТВ CRC
Полиномиальный CRC — это деление полиномов над GF(2), и его детектирующие свойства математически доказаны:

CRC-8 с правильным полиномом гарантированно ловит 
1. все одиночные битовые ошибки, 
2. все двойные битовые ошибки (в пределах длины пакета), 
3. все ошибки нечётной кратности, и 
4. все burst-ошибки длиной ≤ 8 бит.

Сумма байтов таких гарантий не даёт. 
Она ловит одиночные ошибки (если ошибка меняет байт на ненулевое значение по модулю 256),
но не ловит перестановки и парные ошибки.
"""
from typing import *
import pytest


# ======================================================================================================================
# SPECIAL -------------------
def sum8__modulo256(payload: bytes) -> int:
    """
    Простая сумма байтов по модулю 256 - сумма байтов, усечённая до младшего байта (& 0xFF)
    все биты что выше 256 - просто отсекаются/теряются - остаются только младшие биты!
    """
    # NAME - trunc — не про усечение как операция, а про «по модулю 256»
    return sum(payload) & 0xFF


def sum8__endaround(payload: bytes) -> int:
    """
    end-around carry (one's complement sum).
    более совершенный - циклический перенос вместо отброса.

    аналогично делает Internet Checksum (RFC 1071), используемый в IP, TCP, UDP.
    Там 16-битные слова складываются с циклическим переносом:
    если сумма вышла за 16 бит, старшие биты прибавляются к младшим.
    Для 8-битного варианта то же самое: складываем байты, если результат > 255 — прибавляем перенос к младшему байту.
    """
    s = sum(payload)
    while s > 0xFF:
        s = (s & 0xFF) + (s >> 8)
    return s


def sum8__xor44__atorch_dl24(payload: bytes) -> int:
    """
    не относится к семейству полиномиальных CRC — это просто сумма с XOR на константу.

    АЛГОРИТМ
    суммируются все байты полезной нагрузки,
    результат берётся по модулю 256, затем XOR с 0x44.
    """
    return (sum(payload) ^ 0x44) & 0xFF


# ======================================================================================================================
# COMMON -------------------
def crc8__smbus(payload: bytes) -> int:
    """
    SMBus packet (системные шины, батареи ноутбуков).
    Poly=0x07, Init=0x00, RefIn=False, RefOut=False, XorOut=0x00, Check=0xF4
    """
    crc = 0x00
    for byte in payload:
        crc ^= byte
        for _ in range(8):
            if crc & 0x80:
                crc = ((crc << 1) ^ 0x07) & 0xFF
            else:
                crc = (crc << 1) & 0xFF
    return crc


def crc8__autosar(payload: bytes) -> int:
    """
    AUTOSAR E2E protection (profile 1). автомобильная промышленность.
    Poly=0x2F, Init=0xFF, RefIn=False, RefOut=False, XorOut=0xFF, Check=0xDF
    """
    crc = 0xFF
    for byte in payload:
        crc ^= byte
        for _ in range(8):
            if crc & 0x80:
                crc = ((crc << 1) ^ 0x2F) & 0xFF
            else:
                crc = (crc << 1) & 0xFF
    return crc ^ 0xFF


def crc8__maxim_1wire(payload: bytes) -> int:
    """
    Шины 1-Wire (датчики Maxim DS18B20 и т.п.). Это reflected CRC, поэтому логика отличается.
    Poly=0x31 (reflected 0x8C), Init=0x00, RefIn=True, RefOut=True, XorOut=0x00, Check=0xA1
    """
    crc = 0x00
    for byte in payload:
        crc ^= byte
        for _ in range(8):
            if crc & 0x01:
                crc = ((crc >> 1) ^ 0x8C) & 0xFF
            else:
                crc >>= 1
    return crc


def crc8__itu(payload: bytes) -> int:
    """
    Телеком и Bluetooth HCI.
    X.25 HDLC FCS / Bluetooth.
    Poly=0x07, Init=0x00, RefIn=False, RefOut=False, XorOut=0x55, Check=0xA1
    """
    crc = 0x00
    for byte in payload:
        crc ^= byte
        for _ in range(8):
            if crc & 0x80:
                crc = ((crc << 1) ^ 0x07) & 0xFF
            else:
                crc = (crc << 1) & 0xFF
    return crc ^ 0x55


def crc8__rohc(payload: bytes) -> int:
    """
    Robust Header Compression.
    (используется в некоторых беспроводных протоколах). reflected!
    Poly=0x07 (reflected 0xE0), Init=0xFF, RefIn=True, RefOut=True, XorOut=0x00, Check=0xD0
    """
    crc = 0xFF
    for byte in payload:
        crc ^= byte
        for _ in range(8):
            if crc & 0x01:
                crc = ((crc >> 1) ^ 0xE0) & 0xFF
            else:
                crc >>= 1
    return crc


def crc8__sae_j1850(payload: bytes) -> int:
    """
    нет стандартной функции в модулях
    в автомобильных шинах (AUTOSAR),

    Polynomial=0x1D, Init=0xFF, RefIn=False, RefOut=False, XorOut=0xFF
    """
    crc = 0xFF
    for byte in payload:
        crc ^= byte
        for _ in range(8):
            if crc & 0x80:
                crc = ((crc << 1) ^ 0x1D) & 0xFF
            else:
                crc = (crc << 1) & 0xFF
    return crc ^ 0xFF


# ----------------------------------------------------------------------------------------------------------------------
def crc16__modbus(payload: bytes) -> int:
    """
    Modbus использует CRC-16, потому что так решили разработчики Modbus в 1979 году.

    Самый популярный промышленный CRC, встречается в Modbus RTU

    Polynomial=0x8005 (reflected 0xA001), Init=0xFFFF, RefIn=True, RefOut=True, XorOut=0x0000
    """
    crc = 0xFFFF
    for byte in payload:
        crc ^= byte
        for _ in range(8):
            if crc & 0x0001:
                crc = (crc >> 1) ^ 0xA001
            else:
                crc >>= 1
    return crc


def crc16__ccitt(payload: bytes) -> int:
    """
    Телекоммуникационный стандарт, используется в X.25 и HDLC

    Polynomial=0x1021, Init=0xFFFF, RefIn=False, RefOut=False, XorOut=0x0000
    """
    crc = 0xFFFF
    for byte in payload:
        crc ^= byte << 8
        for _ in range(8):
            if crc & 0x8000:
                crc = ((crc << 1) ^ 0x1021) & 0xFFFF
            else:
                crc = (crc << 1) & 0xFFFF
    return crc


# ----------------------------------------------------------------------------------------------------------------------
def crc32__ethernet(payload: bytes) -> int:
    """
    Стандартный CRC-32, используемый в Ethernet, ZIP, PNG, gzip.
    тоесть можно заменить на обычную функцию CRC32!
        zlib.crc32(payload) — возвращает 32-битное беззнаковое целое .
        binascii.crc32(payload) — идентичная реализация (для истории)

    Polynomial=0x04C11DB7 (reflected 0xEDB88320), Init=0xFFFFFFFF, RefIn=True, RefOut=True, XorOut=0xFFFFFFFF
    """
    crc = 0xFFFFFFFF
    for byte in payload:
        crc ^= byte
        for _ in range(8):
            if crc & 0x0001:
                crc = (crc >> 1) ^ 0xEDB88320
            else:
                crc >>= 1
    return crc ^ 0xFFFFFFFF


# ======================================================================================================================
@pytest.mark.parametrize(
    argnames="payload, exp_trunc, exp_ea",
    argvalues=[
        (b'\x00', 0, 0),
        (b'\x00\x00', 0, 0),
        (b'\x00\x00', 0, 0),
        (b'\xFF\x00', 255, 255),
        (b'\x00\xFF', 255, 255),

        (b'\x01', 1, 1),
        (b'\x00\x01', 1, 1),
        (b'\x01\x00', 1, 1),
        (b'\xFF\x01', 0, 1),
        (b'\x01\xFF', 0, 1),

        (b'\xFF', 255, 255),
        (b'\x00\xFF', 255, 255),
        (b'\xFF\x00', 255, 255),
        (b'\xFF\xFF', 254, 255),    # FF+FF->01FE / 01+FE->FF
        (b'\xFF\xFF', 254, 255),

    ],
)
def test_1__checksum(payload, exp_trunc, exp_ea):
    assert sum8__modulo256(payload) == exp_trunc
    assert sum8__endaround(payload) == exp_ea


# ======================================================================================================================
