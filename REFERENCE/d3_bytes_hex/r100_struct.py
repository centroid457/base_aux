import sys
import pytest

import struct
from collections import namedtuple


# ======================================================================================================================
@pytest.mark.parametrize(
    "fmt_char, value, expected_size, expected_bytes_be",
    [
        ("x", None, 1, b"\x00"),  # pad byte, no value
        ("c", b"A", 1, b"A"),
        ("b", -1, 1, b"\xff"),
        ("B", 255, 1, b"\xff"),
        ("?", True, 1, b"\x01"),
        ("h", -2, 2, b"\xff\xfe"),
        ("H", 0x0102, 2, b"\x01\x02"),
        ("i", -3, 4, b"\xff\xff\xff\xfd"),
        ("I", 0x01020304, 4, b"\x01\x02\x03\x04"),
        ("l", -4, 4, b"\xff\xff\xff\xfc"),
        ("L", 0x01020304, 4, b"\x01\x02\x03\x04"),
        ("q", -5, 8, b"\xff\xff\xff\xff\xff\xff\xff\xfb"),
        ("Q", 0x0102030405060708, 8, b"\x01\x02\x03\x04\x05\x06\x07\x08"),
        ("f", 1.5, 4, b"\x3f\xc0\x00\x00"),
        ("d", 1.5, 8, b"\x3f\xf8\x00\x00\x00\x00\x00\x00"),
        ("s", b"abc", 3, b"abc"),  # needs count, handled separately
        ("p", b"abc", 4, b"\x03abc"),  # needs count, handled separately
    ],
)
def test_format_char_table(fmt_char, value, expected_size, expected_bytes_be):
    """
    Справочник по символам формата struct.
    Для каждого символа проверяем:
      1) стандартный размер (в big-endian / standard mode)
      2) упаковку в ожидаемые байты
      3) обратную распаковку
    """
    # 's' и 'p' требуют count, поэтому в таблице указан уже полный fmt
    if fmt_char == "s":
        fmt = ">3s"
    elif fmt_char == "p":
        fmt = ">4p"
    else:
        fmt = ">" + fmt_char

    # 'x' не принимает аргумент
    if fmt_char == "x":
        packed = struct.pack(fmt)
        assert packed == expected_bytes_be
        assert struct.calcsize(fmt) == expected_size
        return

    assert struct.calcsize(fmt) == expected_size
    packed = struct.pack(fmt, value)
    assert packed == expected_bytes_be

    unpacked = struct.unpack(fmt, packed)[0]
    assert unpacked == value


@pytest.mark.parametrize("fmt_char", ["n", "N"])
def test_platform_dependent_size(fmt_char):
    # n / N доступны только в native size (по умолчанию или с '@')
    size = struct.calcsize("@" + fmt_char)
    assert size in (4, 8)  # зависит от платформы (32/64 bit)


def test_P_only_native():
    # 'P' доступен только для native byte order
    size = struct.calcsize("@P")
    assert size in (4, 8)

    with pytest.raises(struct.error):
        struct.calcsize("=P")


# ======================================================================================================================
# 1. БАЗА: pack / unpack / calcsize
# ============================================================

@pytest.mark.parametrize("fmt, values, expected_bytes", [
    # Целое в один байт без знака
    (">B", (255,), b"\xff"),
    # Целое в два байта, big-endian
    (">h", (1023,), b"\x03\xff"),
    # То же значение, little-endian — байты перевёрнуты
    ("<h", (1023,), b"\xff\x03"),
])
def test_endianness_basic(fmt, values, expected_bytes):
    packed = struct.pack(fmt, *values)
    assert packed == expected_bytes
    assert struct.unpack(fmt, packed) == values
    assert struct.calcsize(fmt) == len(packed)


def test__byteorder_mesh():
    # byteorder - нельзя смешивать! это признак плохого дизайна!!!

    # 1=PACK -------------------------
    # b (1 байт) в big-endian, l (4 байта) в little-endian
    part1 = struct.pack('>b', 0x12)        # b'\x12'
    part2 = struct.pack('<l', 0x12345678)  # b'xV4\x12'

    result = part1 + part2
    print(result)  # b'\x12xV4\x12'

    # 2=UNPACK -------------------------
    b_val, = struct.unpack('>b', result[:1])
    l_val, = struct.unpack('<l', result[1:])
    print(hex(b_val), hex(l_val))  # 0x12 0x12345678


def test_unpack_always_returns_tuple_even_one_item():
    result = struct.unpack(">B", b"\xff")
    assert result == (255,)
    assert isinstance(result, tuple)


# ============================================================
# 2. НЕОЧЕВИДНОЕ: 's' — это НЕ повторение, это длина
# ============================================================

@pytest.mark.parametrize("fmt, args, expected", [
    # 3s = одна строка длиной 3 байта
    (">3s", (b"abc",), b"abc"),
    # 3c = три отдельных байта-символа
    (">3c", (b"a", b"b", b"c"), b"abc"),
    # Короткая строка дополняется \x00
    (">5s", (b"ab",), b"ab\x00\x00\x00"),
    # Длинная строка обрезается
    (">3s", (b"abcdef",), b"abc"),
])
def test_s_vs_c(fmt, args, expected):
    packed = struct.pack(fmt, *args)
    assert packed == expected

    if fmt == ">3c":
        assert struct.unpack(fmt, packed) == (b"a", b"b", b"c")
    else:
        assert struct.unpack(fmt, packed) == (expected,)


def test_0s_is_special():
    # 0s — это одна пустая строка, а не "ноль символов"
    assert struct.pack(">0s", b"") == b""
    assert struct.unpack(">0s", b"") == (b"",)


# ============================================================
# 3. НЕОЧЕВИДНОЕ: 'p' — Pascal string, первый байт = длина
# ============================================================

@pytest.mark.parametrize("fmt, value, expected_bytes, expected_unpacked", [
    # Длина 2, затем данные, затем padding
    (">5p", b"hi", b"\x02hi\x00\x00", b"hi"),
    # Слишком длинная строка обрезается до count-1 (макс 255)
    (">5p", b"abcdefgh", b"\x04abcd", b"abcd"),
    # Пустая строка
    (">5p", b"", b"\x00\x00\x00\x00\x00", b""),
])
def test_pascal_string(fmt, value, expected_bytes, expected_unpacked):
    packed = struct.pack(fmt, value)
    assert packed == expected_bytes
    assert struct.unpack(fmt, packed)[0] == expected_unpacked


# ============================================================
# 4. НЕОЧЕВИДНОЕ: выравнивание и padding в native режиме
# ============================================================

@pytest.mark.skipif(sys.byteorder != "little", reason="пример для little-endian")
def test_native_alignment_padding():
    # '@' = native byte order + native size/alignment
    # 'c' (1 байт) + 'i' (4 байта) → между ними 3 байта padding
    packed = struct.pack("@ci", b"#", 0x12131415)
    assert packed == b"#\x00\x00\x00\x15\x14\x13\x12"
    assert len(packed) == 8
    assert struct.calcsize("@ci") == 8


def test_standard_mode_no_padding():
    # '>' = standard size, no alignment
    packed = struct.pack(">ci", b"#", 0x12131415)
    assert packed == b"#\x12\x13\x14\x15"
    assert len(packed) == 5
    assert struct.calcsize(">ci") == 5


# ============================================================
# 5. НЕОЧЕВИДНОЕ: 'x' — явный padding, '0x' — выравнивание в конце
# ============================================================

def test_x_is_pad_byte():
    # 'x' не потребляет аргумент, просто вставляет \x00
    packed = struct.pack(">Bx B", 0xAA, 0xBB)
    assert packed == b"\xaa\x00\xbb"
    assert struct.unpack(">Bx B", packed) == (0xAA, 0xBB)


def test_0x_at_end_for_alignment():
    # В native режиме можно "добить" структуру до нужного выравнивания
    # Пример: 'llh0l' добавляет padding в конце до границы long
    packed = struct.pack("@llh0l", 1, 2, 3)
    assert len(packed) == struct.calcsize("@llh0l")
    # Результат зависит от платформы, но длина должна быть кратна выравниванию


# ============================================================
# 6. НЕОЧЕВИДНОЕ: bool через '?'
# ============================================================

@pytest.mark.parametrize("value, expected_byte", [
    (True, b"\x01"),
    (False, b"\x00"),
    (1, b"\x01"),
    (0, b"\x00"),
    # Любое ненулевое при unpack → True
])
def test_bool_format(value, expected_byte):
    packed = struct.pack(">?", value)
    assert packed == expected_byte


def test_bool_unpack_nonzero_is_true():
    # При распаковке любое ненулевое значение даёт True
    assert struct.unpack(">?", b"\x02") == (True,)
    assert struct.unpack(">?", b"\xff") == (True,)


# ============================================================
# 7. НЕОЧЕВИДНОЕ: переполнение целых — struct.error
# ============================================================

@pytest.mark.parametrize("fmt, value", [
    (">h", 32768),      # больше max signed short
    (">H", 65536),      # больше max unsigned short
    (">b", 128),        # больше max signed char
    (">B", 256),        # больше max unsigned char
])
def test_integer_overflow_raises(fmt, value):
    with pytest.raises(struct.error):
        struct.pack(fmt, value)


# ============================================================
# 8. НЕОЧЕВИДНОЕ: unpack требует точного размера
# ============================================================

def test_unpack_exact_size_required():
    with pytest.raises(struct.error):
        struct.unpack(">i", b"\x01\x02\x03")  # нужно 4 байта, дали 3

    with pytest.raises(struct.error):
        struct.unpack(">i", b"\x01\x02\x03\x04\x05")  # дали 5


# ============================================================
# 9. НЕОЧЕВИДНОЕ: namedtuple + struct — читаемый результат
# ============================================================

def test_namedtuple_for_readable_unpack():
    Student = namedtuple("Student", "name serialnum school gradelevel")
    record = b"raymond   \x32\x12\x08\x01\x08"

    # little-endian: младший байт идёт первым
    # \x32\x12 -> 0x1232
    # \x08\x01 -> 0x0108 = 264  (НЕ 0x0801!)
    result = Student._make(struct.unpack("<10sHHb", record))

    assert result.name == b"raymond   "
    assert result.serialnum == 0x1232
    assert result.school == 0x0108       # 264
    assert result.school == 264
    assert result.gradelevel == 8


def test_namedtuple_big_endian_version():
    Student = namedtuple("Student", "name serialnum school gradelevel")
    # тот же смысл, но big-endian: 0x0801 = 2049
    record = b"raymond   \x12\x32\x08\x01\x08"
    result = Student._make(struct.unpack(">10sHHb", record))

    assert result.serialnum == 0x1232
    assert result.school == 0x0801       # 2049
    assert result.gradelevel == 8

@pytest.mark.parametrize("fmt, expected_school", [
    ("<10sHHb", 0x0108),   # 264
    (">10sHHb", 0x0801),   # 2049
])
def test_same_bytes_different_endianness(fmt, expected_school):
    raw = b"raymond   \x32\x12\x08\x01\x08" if fmt[0] == "<" else \
          b"raymond   \x12\x32\x08\x01\x08"
    _, _, school, _ = struct.unpack(fmt, raw)
    assert school == expected_school


# ============================================================
# 10. СЛОЖНЕЕ: Struct-объект кэширует формат
# ============================================================

def test_struct_object_reuse():
    # Struct компилирует формат один раз — эффективнее при многократном использовании
    s = struct.Struct(">hhl")
    assert s.size == struct.calcsize(">hhl")

    packed = s.pack(1, 2, 3)
    assert s.unpack(packed) == (1, 2, 3)
    assert packed == b"\x00\x01\x00\x02\x00\x00\x00\x03"


# ============================================================
# 11. СЛОЖНЕЕ: pack_into / unpack_from
# ============================================================

def test_pack_into_and_unpack_from():
    buf = bytearray(10)
    struct.pack_into(">h", buf, 2, 1023)
    assert buf == b"\x00\x00\x03\xff\x00\x00\x00\x00\x00\x00"
    assert struct.unpack_from(">h", buf, 2) == (1023,)


# ============================================================
# 12. СЛОЖНЕЕ: float — стандартные размеры
# ============================================================

@pytest.mark.parametrize("fmt, size", [
    (">f", 4),   # float32
    (">d", 8),   # float64
    (">e", 2),   # float16 (half precision)
])
def test_float_sizes(fmt, size):
    assert struct.calcsize(fmt) == size

    packed = struct.pack(fmt, 3.14)
    assert len(packed) == size

    unpacked = struct.unpack(fmt, packed)[0]
    assert isinstance(unpacked, float)
    # float16 теряет точность сильнее
    if fmt == ">e":
        assert unpacked == pytest.approx(3.14, rel=1e-2)
    else:
        assert unpacked == pytest.approx(3.14, rel=1e-6)


# ============================================================
# 13. НЕОЧЕВИДНОЕ: '=' vs '@' — одинаковый byte order, разный размер
# ============================================================

def test_equals_vs_at():
    # '@' = native size/alignment, '=' = standard size, native byte order
    # На 64-bit Linux 'l' в native может быть 8 байт, в standard — 4
    size_at_l = struct.calcsize("@l")
    size_eq_l = struct.calcsize("=l")

    # На большинстве современных платформ @l = 8, =l = 4
    # Но не делаем жёсткого assert на конкретное число,
    # чтобы тест был переносимым — просто показываем разницу
    assert size_at_l >= size_eq_l


# ============================================================
# 14. ПРАКТИКА: разбор простого бинарного заголовка
# ============================================================

def test_parse_binary_header():
    # Представим заголовок: magic (2s), version (B), flags (B), length (I)
    raw = struct.pack(">2sBB I", b"PY", 3, 0b10101010, 1024)

    assert raw == b"PY\x03\xaa\x00\x00\x04\x00"

    magic, version, flags, length = struct.unpack(">2sBB I", raw)
    assert magic == b"PY"
    assert version == 3
    assert flags == 0b10101010
    assert length == 1024