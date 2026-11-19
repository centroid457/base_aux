# ======================================================================================================================
# БЛОК 12: СТРУКТУРЫ ДАННЫХ (struct)
# ============================================================================
# ПРИНЦИП: Описание формата пакета одной строкой
def test_109():
    import struct

    # 12.1 Упаковка данных для отправки (формат: <little-endian, B-байт, H-2байта)
    # Отправляем команду: [TYPE=0x01][VALUE=1000][CRC_PLACEHOLDER]
    packet_without_crc = struct.pack('<BH', 0x01, 1000)
    crc = sum(packet_without_crc) & 0xFF
    packet = packet_without_crc + bytes([crc])
    print(packet.hex(':'))  # 01:e8:03:e9

    # 12.2 Распаковка принятого пакета
    # Принимаем: [STATUS(B)][DISTANCE_MM(H)][TEMPERATURE(f)]
    received = bytes([0x00, 0x42, 0x0F, 0x00, 0x00, 0xDC, 0x41])
    status, distance_mm, temperature = struct.unpack('<BHf', received[:7])
    print(f"Статус: {status}, Дистанция: {distance_mm} мм, Темп: {temperature:.1f}°C")

    # 12.3 Форматы struct (памятка)
    # B - unsigned char (1 байт)
    # H - unsigned short (2 байта)
    # I - unsigned int (4 байта)
    # f - float (4 байта)
    # > - big-endian (сетевой порядок)
    # < - little-endian (x86)

    """
    https://docs.python.org/3/library/struct.html
    """
