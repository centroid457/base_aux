"""
Для кого: Инженеры, работающие с RFID, ультразвуком, Bluetooth, UART в Linux
"""
import pytest


# ======================================================================================================================
def test_0__understanding_1__raws_hex():
    data_bytes: bytes = b'\x00EXT CORE 3.01 (107900)'
    print(f"{data_bytes=}")     # data_bytes= b'\x00EXT CORE 3.01 (107900)'

    data_hex_from_raw: str = data_bytes.hex().upper()
    print(f"{data_hex_from_raw=}")    # data_hex_from_raw= 0045585420434f524520332e3031202831303739303029

    data_raw_from_hex: bytes = bytes.fromhex(data_hex_from_raw)
    print(f"{data_raw_from_hex=}")  # data_raw_from_hex= b'\x00EXT CORE 3.01 (107900)'

    # 2=если мы в начале имеем байтстроку самого hex --------------------
    output_hex_bytes = b'312c3331302c32342c30372c37392c3039362c2c30382c31352c3039392c32342a37380d0a2447504753562c342c322c31332c30392c34342c3132372c32342c31312c30332c3234392c2c31342c31332c3139302c2c31362c31332c3033372c2a37340d0a2447504753562c342c332c31332c31382c30352c3335382c2c32302c30392c3239362c32322c32312c35302c3236382c32312c32372c31382c3036342c2a37460d0a2447504753562c342c342c31332c33302c35352c3234322c2a34430d0a24474c4753562c312c312c30302a36350d0a24474e474c4c2c2c2c2c2c3135323833332e30302c562c4e2a35410d0ab5620a04fa0045585420434f52'
    print(output_hex_bytes)
    # b'312c3331302c32342c30372c37392c3039362c2c30382c31352c3039392c32342a37380d0a2447504753562c342c322c31332c30392c34342c3132372c32342c31312c30332c3234392c2c31342c31332c3139302c2c31362c31332c3033372c2a37340d0a2447504753562c342c332c31332c31382c30352c3335382c2c32302c30392c3239362c32322c32312c35302c3236382c32312c32372c31382c3036342c2a37460d0a2447504753562c342c342c31332c33302c35352c3234322c2a34430d0a24474c4753562c312c312c30302a36350d0a24474e474c4c2c2c2c2c2c3135323833332e30302c562c4e2a35410d0ab5620a04fa0045585420434f52'

    # КОРРЕКТНАЯ СТРОКА
    # output_hex_str = str(output_hex_bytes)[1:]    # НЕКОРРЕКТНО! кавычки остаются!
    output_hex_str = output_hex_bytes.decode('ascii')  # получаем чистую HEX-строку
    print(output_hex_str)
    # 312c3331302c32342c30372c37392c3039362c2c30382c31352c3039392c32342a37380d0a2447504753562c342c322c31332c30392c34342c3132372c32342c31312c30332c3234392c2c31342c31332c3139302c2c31362c31332c3033372c2a37340d0a2447504753562c342c332c31332c31382c30352c3335382c2c32302c30392c3239362c32322c32312c35302c3236382c32312c32372c31382c3036342c2a37460d0a2447504753562c342c342c31332c33302c35352c3234322c2a34430d0a24474c4753562c312c312c30302a36350d0a24474e474c4c2c2c2c2c2c3135323833332e30302c562c4e2a35410d0ab5620a04fa0045585420434f52

    output_raw = bytes.fromhex(output_hex_str)  # преобразуем в бинарные данные
    print(output_raw)
    # b'1,310,24,07,79,096,,08,15,099,24*78\r\n$GPGSV,4,2,13,09,44,127,24,11,03,249,,14,13,190,,16,13,037,*74\r\n$GPGSV,4,3,13,18,05,358,,20,09,296,22,21,50,268,21,27,18,064,*7F\r\n$GPGSV,4,4,13,30,55,242,*4C\r\n$GLGSV,1,1,00*65\r\n$GNGLL,,,,,152833.00,V,N*5A\r\n\xb5b\n\x04\xfa\x00EXT COR'


def test_0__understanding_2__byte_is_int():
    # демонстрация (не равенство, а свойства):
    s = b'abcxyz'
    assert len(s) == 6
    assert s[0] == 0x61 == 97 == 0o141 == 0b01100001
    assert s[-1] == 0x7a
    assert s[0:3] == b'abc'
    assert list(s) == [97, 98, 99, 120, 121, 122]


# ======================================================================================================================
# ФОРМЫ ЗАПИСИ / ДИАПАЗОНЫ / ЗНАЧЕНИЯ
@pytest.mark.parametrize(
    argnames="eq_group",
    argvalues=[
        # строго 2 символа!!! ==========================================================================================
        # b'\x1122'  НЕ равно  b'\x11\x22'. Показываем, что реально получается:
        [b'\x1122', b'\x11' + b'22', b'\x11' + b'2' + b'2'],  # все равны: 0x11, '2', '2'
        # а вот это — уже другой набор (равен между собой, но не предыдущему):
        [b'\x11\x22', b'\x11' + b'\x22'],

        # ФОРМЫ ЗАПИСИ =================================================================================================
        # 1=NON ASCII -> UTF8 ---------
        # Не-ASCII в литерале —> SyntaxError
        # нельзя: b'я'
        #   with pytest.raises(SyntaxError):
        #       compile("b'я'", "<s>", "eval")
        # только через \x или encode:
        ['я'.encode('utf-8'), bytes([0xd1, 0x8f])],  # оба b'\xd1\x8f'

        # 2=ASCII ---------------------
        [
            # ASCII ---------
            b'abcxyz',                          # прямые ASCII-символы
            bytes(range(ord('a'), ord('c') + 1)) + bytes(range(ord('x'), ord('z') + 1)),

            # x16 ----------
            bytes([0x61, 0x62, 0x63, 0x78, 0x79, 0x7a]),
            b'\x61\x62\x63\x78\x79\x7a',        # чистый hex (\xNN — ровно 2 hex-цифры)
            b'\x61\x62\x63xyz',                 # смешанный: начало hex, хвост ASCII

            # x10 ----------
            bytes([97, 98, 99, 120, 121, 122]),
            bytes(range(97, 100)) + bytes(range(120, 123)),

            # x8 ----------
            bytes([0o141, 0o142, 0o143, 0o170, 0o171, 0o172]),
            b'\141\142\143\170\171\172',        # чистая восьмеричная (\NNN — 1..3 цифры)
            b'\141\142\143xyz',                 # смешанный: восьмеричная + ASCII

            # x2 ----------
            bytes([0b01100001, 0b01100010, 0b01100011, 0b01111000, 0b01111001, 0b01111010]),
            # b'\b01100001' — это не байт 0x61: \b = backspace (0x08), - чистой записи с экранированием НЕ СУЩЕСТВУЕТ!!!

            # hex ---------
            bytes.fromhex('61626378797a'),      # чистый hex
            bytes.fromhex(r'61626378797a'),

            bytes.fromhex('61 62 63 78 79 7a'),     # допустимы только пробелы (любые пробельные символы)!!!
            bytes.fromhex('  61 62 63 78 79 7a  '),
            bytes.fromhex('616263 78   797a      '),
            bytes.fromhex('616263 78\t\n\r797a      '),

            # bytes.fromhex('61:62:63:78:79:7a'),   # НЕЛЬЯЗ ТАК!!!   ValueError: non-hexadecimal number found in fromhex() arg at position 2
            # bytes.fromhex('\x61\x62\x63\x78\x79\x7a'),   # НЕЛЬЗЯ ТАК - ValueError: non-hexadecimal number found in fromhex() arg at position 3
            # bytes.fromhex(r'\x61\x62\x63\x78\x79\x7a'),   # НЕЛЬЗЯ ТАК - ValueError: non-hexadecimal number found in fromhex() arg at position 0

            # other methods -------
            b'abcxyz'.decode().encode(),  # bytes->str->bytes (round-trip)

            b'abc' b'xyz',  # неявная конкатенация литералов
            b'abc' + b'xyz',  # явная конкатенация
            b'\x61\x62\x63\x78\x79\x7a'[0:6],  # срез — всё ещё равно
            bytes(bytearray(b'abcxyz')),  # через bytearray
            bytes(range(0x61, 0x64)) + bytes(range(0x78, 0x7b)),  # из диапазонов
        ],

        # НАБОРЫ СИМВОЛОВ ==============================================================================================
        # числа --------------------------------------------------------------
        [
            b'0123456789',
            b'\x30\x31\x32\x33\x34\x35\x36\x37\x38\x39',
            b'\060\061\062\063\064\065\066\067\070\071',  # восьмеричная запись
        ],

        # алфавитные ---------------------------------------------------------
        [
            b'abcxyz',
            b'\x61\x62\x63\x78\x79\x7a',
            b'\x61\x62\x63xyz',           # a,b,c через hex, x,y,z как ASCII
        ],
        [
            b'ABCXYZ',
            b'\x41\x42\x43\x58\x59\x5a',
            b'\x41\x42\x43XYZ',
        ],

        # препинания ---------------------------------------------------------
        [
            b'!"#$%&\'()*+,-./',
            b'\x21\x22\x23\x24\x25\x26\x27\x28\x29\x2a\x2b\x2c\x2d\x2e\x2f',
        ],
        [
            b':;<=>?@',
            b'\x3a\x3b\x3c\x3d\x3e\x3f\x40',
        ],
        [
            b'[\\]^_`',
            b'\x5b\x5c\x5d\x5e\x5f\x60',
        ],
        [
            b'{|}~',
            b'\x7b\x7c\x7d\x7e',
        ],

        # кавычки
        [b"'", b'\'', b'\x27', b'\47', bytes([0x27])],
        [b'"', b'\"', b'\x22', b'\42', bytes([0x22])],
        [b'\\', b'\x5c', b'\134', bytes([0x5c])],
        [b'abcxyz', b'''abcxyz''', b"""abcxyz"""],    # тройные кавычки

        # ESCAPE =======================================================================================================
        # ESCAPE=ЭКРАНИРОВАННЫЕ ИМЕНОВАННЫЕ=Спецсимволы с собственным escape-написанием ---------------------------------------
        # \a, \b, \f, \v, \n, \r, \t, \0, \\, \', \" — это единственные «именованные» escape в bytes.

        # ------------------------------------------------------------------------
        # \e (ESC) не существует — b'\e' даст 2 байта \ + e. ESC = b'\x1b'.

        # Это нельзя положить в список равенств — компилятор не примет.
        # Демонстрация в отдельном тесте:
        #   with pytest.raises(SyntaxError):
        #       eval(r"b'\x0'")
        #   with pytest.raises(ValueError):
        #       compile(r"b'\x0'", "<s>", "eval")

        # ------------------------------------------------------------------------
        # Префикс rb'' / br'' - обратный слэш не интерпретируется: rb'\x41' — это 4 байта \, x, 4, 1, а не A. Полезно при описании путей в Windows или регулярных выражений.
        # все равны b'\\x41'  (4 байта: \, x, 4, 1)
        [
            rb'\x41',
            br'\x41',
            b'\\x41',
            b'\\' + b'x41',
            bytes([0x5c, 0x78, 0x34, 0x31]),
        ],
        # контраст: обычный литерал
        [b'\x41', b'A', bytes([0x41])],  # это b'A'

        # все равны b'\\u0041' (6 байт), а не b'A' ----------------------------------
        [b'\u0041', b'\\u0041', b'\\' + b'u0041', bytes([0x5c,0x75,0x30,0x30,0x34,0x31])],
        # контраст со str 0 тоесть работает только в STR!
        ['\u0041', 'A'],    # TODO: add to bytes!!! and copy to
        # [bytes('\u0041'), 'A'],    # TODO: add to bytes!!! and copy to

        # Неизвестный escape (\z) сохраняется как \\ + z (2 байта)
        [b'\z', b'\\' + b'z'],
        [b'\z', b'\\z', b'\\' + b'z', bytes([0x5c, 0x7a])],
        [b'\q', b'\\q'],
        [b'\e', b'\\e'],          # \e НЕ ESC — это 2 байта
        # ESC — только так:
        [b'\x1b', b'\33', bytes([27])],

        [
            b'\n',
            b'\x0a',
            b'\12',
            b'''
''',
        ],
        [b'\0', b'\x00', b'\000'],     # (NUL)
        [b'\a', b'\x07', b'\7'],       # (BEL, bell)
        [b'\b', b'\x08', b'\10'],      # (backspace)
        [b'\t', b'\x09', b'\11'],
        [b'\v', b'\x0b', b'\13'],      # (vertical tab)
        [b'\f', b'\x0c', b'\14'],      # (form feed)
        [b'\r', b'\x0d', b'\15'],
        [b'\\', b'\x5c', b'\134'],     # (сам обратный слэш)
        [b'\'', b'\x27', b"'", b'\47'],   # (одинарная кавычка, полезна внутри b'...')
        [b'\"', b'\x22', b'"', b'\42'],

        # УПРАВЛЯЮЩИЕ СИМВОЛЫ!
        [b'\x1b', b'\33'],    # ESC
        [b'\x01', b'\1'],     # SOH
        [b'\x7f', b'\177'],   # DEL
        [b'\x80', b'\200'],   # (не ASCII, начало «расширенного» диапазона)
        [b'\xff', b'\377', int.to_bytes(255)],   # (просто максимум)

        # CC ===========================================================================================================
        # x8 -------------------------------------------------
        [b'\0', b'\00', b'\000', b'\x00', bytes([0])],      # NUL
        [b'\7', b'\07', b'\007', b'\x07', bytes([7])],      # BEL
        [b'\12', b'\012', b'\x0a', b'\n', bytes([10])],     # LF

        # ловушка для x8: \1a — это \1 + 'a', а не \1a-как-два-байта-восьмерично
        # жаден только до первого восьмеричного значения
        [b'\1a', b'\x01' + b'a', b'\x01a'],
        [b'\11a', b'\11' + b'a', b'\x09a'],
        [b'\111a', b'\111' + b'a', b'\x49a'],
        [b'\1111a', b'\111' + b'1a', b'\x491a'],

        # ГРАНИЦЫ ДИАПАЗОНА ============================================================================================
        [b'\x00', b'\0', bytes([0])],          # минимум
        [b'\xff', b'\377', bytes([255])],      # максимум
        # [ b'\xZZ', ],      # SyntaxError: (value error) invalid \x escape at position 0
        # \x100 — ловушка: это \x10 + '0', не 256
        [b'\x100', b'\x10' + b'0'],            # 0x10, '0'


    ],
)
def test_0__equel_groups(eq_group):
    print()
    print(f"{eq_group!r}")

    value0 = eq_group[0]
    for index, value in enumerate(eq_group[1:]):
        print(f"{index}/{value0!r} ?= {value!r}")
        assert value0 == value


# ======================================================================================================================
# БЛОК 1: БАЗОВЫЕ ТИПЫ И ИХ СОЗДАНИЕ
# ============================================================================
# ПРИНЦИП: bytes vs bytearray - неизменяемые vs изменяемые байтовые строки

# 1.1 Создание bytes (неизменяемый)
@pytest.mark.parametrize(
    argnames="source",
    argvalues=[
        # 1=ASCII ----------------------------------------
        b'012ABCXYZ',   # ascii - direct ascii
        b'\x30\x31\x32\x41\x42\x43\x58\x59\x5A',   # ascii - force Bytes = hex-escape
        b'\x30\x31\x32ABCXYZ',   # ascii - direct ascii+force Bytes
        b'\x10\n',  # two bytes
        # b'\x0',    # нельзя сокращать!!! сокращения существуют только в восьмеричной системе: \0 эквивалентно \x00, \12 эквивалентно \x0a. Но запись \x0 не сокращается.
        # b'\x0000',    # -> b'\x00' + b'00'-> b'\x00'+b'\x31'+b'\x31' ---- нельзя расширять!

        b'\x00\x11\xaa\xbb\xcc\xdd\xff',    # none Ascii - only bytes

        # 2=INT DIRECT 0-255 -----------------------------
        bytes(3),    # НЕВЕРНО!!! str(source)="b'\\x00\\x00\\x00'"
        bytes(0x03),    # НЕВЕРНО!!! str(source)="b'\\x00\\x00\\x00'"
        (3).to_bytes(),    # str(source)="b'\\x03'"
        0x03.to_bytes(),    # str(source)="b'\\x03'"

        # 2=INT SEQ 0-255 --------------------------------
        bytes([0x48, 0x65, 0x6C]),
        bytes([1, 10, 99, 100, 255]),

        # нечитаемые - отображаются c \x, ascii - напрямую!!!
        bytes([0x00, 0x11, 0xAA, 0xBB, 0xCC, 0xDD, 0xFF]),      # нечитаемые=b'\x00\x11\xaa\xbb\xcc\xdd\xff'
        bytes([0x30, 0x31, 0x32, 0x41, 0x42, 0x43, 0x58, 0x59, 0x5A,]),      # читаемые=b'012ABCXYZ'
        bytes([0x00, 0x11, 0x22, 0x58, 0x59, 0x5A, 0xCC, 0xDD, 0xFF]),    # СМЕШАННЫЕ=b'\x00\x11"XYZ\xcc\xdd\xff'

        # 3=HEX-строки[0-9a-fA-F] --------------------------
        bytes.fromhex('48656C'),
        # bytes.fromhex('48:65:6C'),  # ValueError: non-hexadecimal number found in fromhex() arg at position 2
        bytes.fromhex('123456'),
        # bytes.fromhex('zz'),    # ValueError: non-hexadecimal number found in fromhex() arg at position 0
        bytes.fromhex(      # МНОЖЕСТВЕННЫЕ СТРОКИ РАЗБИТЫЕ УДОБНО
            "A0290181000120"
            "3000E2806894000050035FD77070"  # ← EPC (первое чтение)
            "430A430A"                       # ← extra
            "3000E2806894000050035FD77070"  # ← EPC (второе чтение, дубликат)
            "100401F7"                       # ← extra + хвост
        )
    ],
)
def test_1__create_1__bytes(source):
    print(f"{source}--->{str(source)=}")
    print(f"{source}--->{repr(source)=}")
    """
    0 b'Hello'
    1 b'Hel'
    2 b'\x01\ncd\xff'
    3 b'\x00\xaa\xbb\xcc\xdd\xff'   
    4 b'Hel'
    5 b'\x124V'
    """


# ----------------------------------------------------------------------------------------------------------------------
def test_1__create_2__bytearray():
    #  Создание bytearray (изменяемый, как list но для байтов)
    print(bytearray(10))    # Буфер из 10 нулевых байтов
    print(bytearray(b'Hello'))  # Из bytes
    print(bytearray([0x01, 0x02]))  # Из списка


# ======================================================================================================================
@pytest.mark.parametrize(
    argnames="source, result",
    argvalues=[
        (b'ABC',
            '''
            b'ABC'
            b'ABC'
            <class 'bytes'>
            3
            65
            b'A'
            '''
        ),
        (bytearray(b'ABC'),
         '''
            bytearray(b'ABC')
            bytearray(b'ABC')
            <class 'bytearray'>
            3
            65
            bytearray(b'A')
            '''
         ),
    ],
)
def test_2__properties(source, result):
    print(f"{str(source)=}")
    print(f"{repr(source)=}")
    print(f"{type(source)=}")
    print(f"{len(source)=}")
    print(f"{list(source)=}")   # list ints
    print(f"{source[0]=}")  # возвращает int, не bytes!
    print(f"{source[0:1]=}")  # срез - исходный тип!!! bytes или bytearray


# ======================================================================================================================
# БЛОК 2: ПРЕДСТАВЛЕНИЕ БАЙТОВ - HEX/DEC/BIN
# ============================================================================
# ПРИНЦИП: bytes - это просто числа 0-255, важно как их показывать
@pytest.mark.parametrize(
    argnames="source, result",
    argvalues=[
        (b'HELLO\n',
            '''
BYTES_direct:[b'HELLO\n']
BYTES_hexEscape1:[\x48\x45\x4c\x4c\x4f\x0a]
DEC:[72,69,76,76,79,10]
HEXx:[0x48,0x45,0x4C,0x4C,0x4F,0x0A]
HEX_:[48:45:4C:4C:4F:0A]
HEX_hex()1:[48454c4c4f0a]
HEX_hex()2:[48454C4C4F0A]
HEX_hex()3:[48:45:4C:4C:4F:0A]
BINb:[0b01001000:0b01000101:0b01001100:0b01001100:0b01001111:0b00001010]
BIN_:[01001000:01000101:01001100:01001100:01001111:00001010]
CHR:[H,E,L,L,O,?]
CHR_:[HELLO?]
('ascii', 'replace')--->[HELLO
]
('utf8', 'replace')--->[HELLO
]
('ascii', 'strict')--->[HELLO
]
('utf8', 'strict')--->[HELLO
]
            '''
         ),
        (b'\x00012ABCXYZ\n',
            '''
BYTES_direct:[b'\x00012ABCXYZ\n']
BYTES_hexEscape1:[\x00\x30\x31\x32\x41\x42\x43\x58\x59\x5a\x0a]
DEC:[0,48,49,50,65,66,67,88,89,90,10]
HEXx:[0x00,0x30,0x31,0x32,0x41,0x42,0x43,0x58,0x59,0x5A,0x0A]
HEX_:[00:30:31:32:41:42:43:58:59:5A:0A]
HEX_hex()1:[0030313241424358595a0a]
HEX_hex()2:[0030313241424358595A0A]
HEX_hex()3:[00:30:31:32:41:42:43:58:59:5A:0A]
BINb:[0b00000000:0b00110000:0b00110001:0b00110010:0b01000001:0b01000010:0b01000011:0b01011000:0b01011001:0b01011010:0b00001010]
BIN_:[00000000:00110000:00110001:00110010:01000001:01000010:01000011:01011000:01011001:01011010:00001010]
CHR:[?,0,1,2,A,B,C,X,Y,Z,?]
CHR_:[?012ABCXYZ?]
('ascii', 'replace')--->[ 012ABCXYZ
]
('utf8', 'replace')--->[ 012ABCXYZ
]
('ascii', 'strict')--->[ 012ABCXYZ
]
('utf8', 'strict')--->[ 012ABCXYZ
]
            '''
         ),


        # ASCII-1=correct
        (b'\x00\x01\x10\x20ABC',
            '''
BYTES_direct:[b'\x00\x01\x10 ABC']
BYTES_hexEscape1:[\x00\x01\x10\x20\x41\x42\x43]
DEC:[0,1,16,32,65,66,67]
HEXx:[0x00,0x01,0x10,0x20,0x41,0x42,0x43]
HEX_:[00:01:10:20:41:42:43]
HEX_hex()1:[00011020414243]
HEX_hex()2:[00011020414243]
HEX_hex()3:[00:01:10:20:41:42:43]
BINb:[0b00000000:0b00000001:0b00010000:0b00100000:0b01000001:0b01000010:0b01000011]
BIN_:[00000000:00000001:00010000:00100000:01000001:01000010:01000011]
CHR:[?,?,?, ,A,B,C]
CHR_:[??? ABC]
('ascii', 'replace')--->[  ABC]
('utf8', 'replace')--->[  ABC]
('ascii', 'strict')--->[  ABC]
('utf8', 'strict')--->[  ABC]
            '''
         ),

        # ASCII-2=INcorrect
        (b'\x00\xFF',
            '''
BYTES_direct:[b'\x00\xff']
BYTES_hexEscape1:[\x00\xff]
DEC:[0,255]
HEXx:[0x00,0xFF]
HEX_:[00:FF]
HEX_hex()1:[00ff]
HEX_hex()2:[00FF]
HEX_hex()3:[00:FF]
BINb:[0b00000000:0b11111111]
BIN_:[00000000:11111111]
CHR:[?,?]
CHR_:[??]
('ascii', 'replace')--->[ �]
('utf8', 'replace')--->[ �]
('ascii', 'strict')--->[(b'\x00\xff', UnicodeDecodeError('ascii', b'\x00\xff', 1, 2, 'ordinal not in range(128)'))]
('utf8', 'strict')--->[(b'\x00\xff', UnicodeDecodeError('utf-8', b'\x00\xff', 1, 2, 'invalid start byte'))]
            '''
         ),
    ],
)
def test_3__representations(source, result):
    print(f"BYTES_direct:[{source}]")
    print(f"BYTES_hexEscape1:[{''.join(f'\\x{b:02x}' for b in source)}]")
    # print(f"BYTES_hexEscape2:[{''.join(f'\\x{bytes(b).hex()}' for b in source)}]")    # НЕВЕРНО!!!
    # print(f"BYTES_hexEscape3:[\\x{source.hex('\\x')}]")     # ValueError: sep must be length 1.

    # print(f"DEC:[{','.join([b for b in source])}]")   # TypeError: sequence item 0: expected str instance, int found
    # print(f"DEC:[{','.join(source)}]")  # TypeError: sequence item 0: expected str instance, int found
    print(f"INTS:[{','.join([str(b) for b in source])}]")
    print(f"*INTS=list():[{list(source)}]")

    print(f"HEXx:[", ",".join([f"0x{b:02X}" for b in source]), "]", sep="")
    print(f"HEX_:[", ":".join([f"{b:02X}" for b in source]), "]", sep="")
    print(f"HEX_hex()1:[{source.hex()}]")
    print(f"HEX_hex()2:[{source.hex().upper()}]")
    print(f"HEX_hex()3:[{source.hex(':').upper()}]")

    print(f"BINb:[", ":".join([f"0b{b:08b}" for b in source]), "]", sep="")
    print(f"BIN_:[", ":".join([f"{b:08b}" for b in source]), "]", sep="")

    print(f"CHR:[", ",".join([f"{chr(b) if 32 <= b < 127 else '?'}" for b in source]), "]", sep="")
    print(f"CHR_:[", "".join([f"{chr(b) if 32 <= b < 127 else '?'}" for b in source]), "]", sep="")

    for encoding, errors in [
        ('ascii', 'replace'),
        ('utf8', 'replace'),

        ('ascii', 'strict'),
        ('utf8', 'strict'),
    ]:
        try:
            print(f"{encoding, errors}--->[{source.decode(encoding, errors)}]")
        except Exception as exc:
            print(f"{encoding, errors}--->[{source, exc!r}]")


@pytest.mark.parametrize(
    argnames="source, result",
    argvalues=[
        (b"\x01",
            '''
b'\x01'/1/big--->b'\x00\x01'
b'\x01'/1/big--->b'\x00\x00\x01'
b'\x01'/1/big--->b'\x00\x00\x00\x01'
b'\x01'/1/little--->b'\x01\x00'
b'\x01'/1/little--->b'\x01\x00\x00'
b'\x01'/1/little--->b'\x01\x00\x00\x00'
            '''
        ),
        (b"\x01\x02",
         '''
b'\x01\x02'/258/big--->b'\x01\x02'
b'\x01\x02'/258/big--->b'\x00\x01\x02'
b'\x01\x02'/258/big--->b'\x00\x00\x01\x02'
b'\x01\x02'/258/little--->b'\x02\x01'
b'\x01\x02'/258/little--->b'\x02\x01\x00'
b'\x01\x02'/258/little--->b'\x02\x01\x00\x00'
            '''
         ),
    ],
)
def test_4__byteorder(source, result):
    victim: int = int.from_bytes(source)
    for byteorder in ['big', 'little']:
        # print(f"{source}/{byteorder}--->{victim.to_bytes(1, byteorder)}")   # OverflowError: int too big to convert
        print(f"{source}/{victim}/{byteorder}--->{victim.to_bytes(2, byteorder)}")
        print(f"{source}/{victim}/{byteorder}--->{victim.to_bytes(3, byteorder)}")
        print(f"{source}/{victim}/{byteorder}--->{victim.to_bytes(4, byteorder)}")









# ======================================================================================================================
# БЛОК 3: HEX-СТРОКИ - ВЗАИМНЫЕ ПРЕОБРАЗОВАНИЯ
# ============================================================================
# ПРИНЦИП: hex строка нужна для логов/отладки/конфигов

def test_100():
    # 3.1 bytes -> hex string (для отображения)
    packet = bytes([0xAA, 0xBB, 0xCC, 0xDD])
    hex_str = packet.hex().upper()  # 'aabbccdd'
    print(hex_str)
    hex_str = packet.hex(':')  # 'aa:bb:cc:dd'
    print(hex_str)
    hex_str = packet.hex(' ', 1)  # 'aabb ccdd' (группы по 1 байту)
    print(hex_str)

    # 3.2 hex string -> bytes (парсинг данных)
    data = bytes.fromhex('AABBCCDD')  #b'\xaa\xbb\xcc\xdd'
    print(data)
    data = bytes.fromhex('AA BB CC DD')  #b'\xaa\xbb\xcc\xdd'
    print(data)
    # data = bytes.fromhex('AA:BB:CC:DD')  # ValueError: non-hexadecimal number found in fromhex() arg at position 2
    # data = bytes.fromhex('0xAA 0xBB')   # ValueError: non-hexadecimal number found in fromhex() arg at position 1

    # 3.3 Форматирование байта для вывода
    byte_val = 0x0A
    print(f"0x{byte_val:02X}")  # 0x0A (всегда 2 цифры)
    print(f"{byte_val:#04X}")  # 0X0A (альтернативный способ)
    print()


# ======================================================================================================================
# БЛОК 4: РАБОТА С UART ПАКЕТАМИ - ПАРСИНГ
# ============================================================================
# ПРИНЦИП: Пакет имеет структуру [START][LEN][DATA][CRC][END]
# Парсим байт за байтом как конечный автомат

def test_101():
    class UARTParser:
        """Пример парсера пакетов с датчика"""

        START_BYTE = 0xAA
        END_BYTE = 0x55

        def parse_rfid_packet(self, raw: bytes) -> dict:
            """
            Структура: [AA][LEN][TYPE][ID(4)][RSSI][CRC][55]
            AA - стартовый байт
            LEN - длина данных
            TYPE - тип метки (01=EM4100, 02=Mifare)
            ID(4) - идентификатор (4 байта, big-endian)
            RSSI - уровень сигнала
            CRC - контрольная сумма
            55 - стоп-байт
            """
            if len(raw) < 10:
                raise ValueError(f"Пакет слишком короткий: {len(raw)} байт")

            # Проверяем границы пакета
            if raw[0] != self.START_BYTE:
                raise ValueError(f"Нет стартового байта: 0x{raw[0]:02X}")
            if raw[-1] != self.END_BYTE:
                raise ValueError(f"Нет стоп-байта: 0x{raw[-1]:02X}")

            # Извлекаем данные
            data_len = raw[1]
            tag_type = raw[2]
            tag_id_bytes = raw[3:7]
            rssi = raw[7]
            crc_received = raw[8]

            # Преобразуем ID в число
            tag_id = int.from_bytes(tag_id_bytes, byteorder='big')

            # Проверяем CRC (простая сумма всех байтов данных)
            data_for_crc = raw[1:8]  # LEN + TYPE + ID + RSSI
            crc_calculated = sum(data_for_crc) & 0xFF

            return {
                'tag_id': tag_id,
                'tag_id_hex': tag_id_bytes.hex(':'),
                'tag_type': 'EM4100' if tag_type == 0x01 else 'Mifare',
                'rssi_dbm': -rssi,  # Обычно RSSI отрицательный
                'crc_valid': crc_received == crc_calculated,
                'raw': raw
            }


    # Пример использования
    packet = bytes([
        0xAA,  # START
        0x07,  # LEN
        0x01,  # TYPE (EM4100)
        0x12, 0x34, 0x56, 0x78,  # ID
        0x3C,  # RSSI (60 = -60 dBm)
        0xA2,  # CRC (сумма 07+01+12+34+56+78+3C = A2)
        0x55  # END
    ])

    parser = UARTParser()
    result = parser.parse_rfid_packet(packet)
    print(result['tag_id_hex'])  # 12:34:56:78
    print(result['crc_valid'])  # True


# ======================================================================================================================
# БЛОК 5: ЧТЕНИЕ ИЗ UART В LINUX
# ============================================================================
# ПРИНЦИП: /dev/ttyUSB0 выдаёт bytes, читаем в буфер, ищем пакеты
def test_102():
    import serial  # pip install pyserial

    def read_uart_stream(port='/dev/ttyUSB0', baudrate=115200):
        """
        Чтение потока байтов из UART с поиском пакетов
        Возвращает полные пакеты между START и END байтами
        """
        ser = serial.Serial(port, baudrate, timeout=1)
        buffer = bytearray()
        START = 0xAA
        END = 0x55
        MAX_PACKET = 64  # Максимальный размер пакета

        try:
            while True:
                if ser.in_waiting:
                    # Читаем все доступные байты
                    chunk = ser.read(ser.in_waiting)
                    buffer.extend(chunk)

                    # Ищем полные пакеты в буфере
                    while True:
                        # Ищем START байт
                        if START not in buffer:
                            buffer.clear()
                            break

                        start_pos = buffer.index(START)
                        # Удаляем мусор до START
                        if start_pos > 0:
                            del buffer[:start_pos]

                        # Ищем END байт
                        if END not in buffer[1:]:
                            break  # Ждём ещё данных

                        end_pos = buffer.index(END, 1)

                        # Проверяем размер
                        if end_pos >= MAX_PACKET:
                            # Слишком длинный, удаляем START и ищем дальше
                            del buffer[0]
                            continue

                        # Извлекаем полный пакет
                        packet = bytes(buffer[:end_pos + 1])
                        del buffer[:end_pos + 1]

                        yield packet  # Отдаём пакет
        finally:
            ser.close()


# ======================================================================================================================
# БЛОК 6: ПРЕОБРАЗОВАНИЕ ЧИСЕЛ В БАЙТЫ И ОБРАТНО
# ============================================================================
# ПРИНЦИП: Все данные датчиков - это числа, упакованные в байты
def test_103():
    # 6.1 Целые числа -> байты (для отправки команд)
    value = 12345
    # Big-endian (старший байт вперёд, как в сети)
    as_bytes_be = value.to_bytes(2, byteorder='big')  # b'\x30\x39'
    # Little-endian (младший байт вперёд, как в x86)
    as_bytes_le = value.to_bytes(2, byteorder='little')  # b'\x39\x30'

    # 6.2 Байты -> целое число (чтение показаний датчика)
    data = b'\x12\x34'  # Пришло от ультразвукового датчика
    distance = int.from_bytes(data, byteorder='big')  # 4660 мм
    distance_le = int.from_bytes(data, byteorder='little')  # 13330 мм

    # 6.3 Float -> bytes (показания датчиков)
    import struct

    temperature = 23.5
    temp_bytes = struct.pack('f', temperature)  # 4 байта IEEE 754
    temp_back = struct.unpack('f', temp_bytes)[0]

    # 6.4 Работа со знаковыми числами
    # Ультразвуковой датчик может вернуть -1 при ошибке
    negative_val = -100
    signed_bytes = negative_val.to_bytes(2, byteorder='big', signed=True)
    restored = int.from_bytes(signed_bytes, byteorder='big', signed=True)
    print(f"Знаковое: {restored}")  # -100


# ======================================================================================================================
# БЛОК 7: РАБОТА С BIT-ПОЛЯМИ (ФЛАГИ И МАСКИ)
# ============================================================================
# ПРИНЦИП: Один байт может нести 8 флагов состояния
def test_104():
    class SensorFlags:
        """Флаги состояния датчика в одном байте"""
        SENSOR_OK = 0x01  # Бит 0
        DATA_READY = 0x02  # Бит 1
        ERROR = 0x04  # Бит 2
        LOW_BATTERY = 0x08  # Бит 3
        CALIBRATED = 0x10  # Бит 4


    def parse_status_byte(status: int) -> dict:
        """Разобрать байт статуса на флаги"""
        return {
            'sensor_ok': bool(status & SensorFlags.SENSOR_OK),
            'data_ready': bool(status & SensorFlags.DATA_READY),
            'error': bool(status & SensorFlags.ERROR),
            'low_battery': bool(status & SensorFlags.LOW_BATTERY),
            'calibrated': bool(status & SensorFlags.CALIBRATED),
        }


    # Пример: пришёл байт 0x13 (0001 0011)
    status_byte = 0x13
    flags = parse_status_byte(status_byte)
    print(flags)  # {'sensor_ok': True, 'data_ready': True, ...}

    # Установка/сброс флагов для отправки
    cmd = 0x00
    cmd |= SensorFlags.CALIBRATED  # Установить флаг
    cmd &= ~SensorFlags.ERROR  # Сбросить флаг


# ======================================================================================================================
# БЛОК 8: BIT-ОПЕРАЦИИ ДЛЯ РАСПАКОВКИ ДАННЫХ
# ============================================================================
# ПРИНЦИП: Данные могут быть не выровнены по байтам (12-битные АЦП и т.п.)
def test_105():
    # 8.1 Извлечение битового поля (старшие 4 бита)
    byte_val = 0xAB  # 1010 1011
    high_nibble = (byte_val >> 4) & 0x0F  # 0x0A (старшие 4 бита)
    low_nibble = byte_val & 0x0F  # 0x0B (младшие 4 бита)

    # 8.2 Сборка из двух полубайтов
    high = 0x0A
    low = 0x0B
    combined = (high << 4) | low  # 0xAB

    # 8.3 Извлечение 12-битного значения из 2 байтов
    # (например, АЦП ультразвукового датчика)
    data = bytes([0xAB, 0xCD])
    # Извлекаем 12 бит (старшие 12 из 16)
    value_12bit = ((data[0] << 8) | data[1]) >> 4  # Сдвиг на 4 бита


# ======================================================================================================================
# БЛОК 9: КОНТРОЛЬНЫЕ СУММЫ (CRC, XOR, SUM)
# ============================================================================
# ПРИНЦИП: Проверка целостности пакета
def test_106():
    def crc8_maxim(data: bytes) -> int:
        """CRC-8 Maxim/Dallas (используется в 1-Wire, RFID)"""
        crc = 0x00
        for byte in data:
            crc ^= byte
            for _ in range(8):
                if crc & 0x01:
                    crc = (crc >> 1) ^ 0x8C
                else:
                    crc >>= 1
        return crc


    def xor_checksum(data: bytes) -> int:
        """XOR-контрольная сумма (часто в простых датчиках)"""
        result = 0
        for byte in data:
            result ^= byte
        return result


    def sum_checksum(data: bytes) -> int:
        """Сумма всех байт (младший байт)"""
        return sum(data) & 0xFF


    # Пример проверки целостности
    packet = bytes([0x01, 0x02, 0x03])
    checksum = xor_checksum(packet)
    print(f"XOR checksum: 0x{checksum:02X}")


# ======================================================================================================================
# БЛОК 10: СТРОКИ И БАЙТЫ (КОДИРОВКИ)
# ============================================================================
# ПРИНЦИП: UART может передавать текст (AT-команды, GPS NMEA)
def test_107():
    # 10.1 Строка -> байты (для отправки AT-команды)
    at_command = "AT+VERSION\r\n"
    cmd_bytes = at_command.encode('ascii')  # b'AT+VERSION\r\n'

    # 10.2 Байты -> строка (парсинг GPS NMEA)
    nmea_raw = b'$GPGGA,123519,4807.038,N,01131.000,E,1,08,0.9,545.4,M,46.9,M,,*47\r\n'
    nmea_str = nmea_raw.decode('ascii')
    print(nmea_str.split(',')[0])  # $GPGGA

    # 10.3 Обработка ошибок декодирования
    noisy_data = b'Temp: 23\xb0C\xff'  # \xb0 - знак градуса, \xff - ошибка
    clean_text = noisy_data.decode('ascii', errors='replace')  # Temp: 23�C�
    clean_text = noisy_data.decode('ascii', errors='ignore')  # Temp: 23C
    clean_text = noisy_data.decode('latin-1')  # Temp: 23°Cÿ


# ======================================================================================================================
# БЛОК 11: РАБОТА С БУФЕРОМ (КОЛЬЦЕВОЙ БУФЕР)
# ============================================================================
# ПРИНЦИП: UART шлёт непрерывный поток, нужно эффективное хранение
def test_108():
    from collections import deque


    class RingBuffer:
        """Простой кольцевой буфер для UART данных"""

        def __init__(self, max_size=4096):
            self.buffer = deque(maxlen=max_size)

        def write(self, data: bytes):
            """Добавить данные в буфер"""
            self.buffer.extend(data)

        def find_packet(self, start_byte=0xAA, end_byte=0x55):
            """Найти пакет в буфере"""
            # Конвертируем в bytes для поиска
            data = bytes(self.buffer)
            start_idx = data.find(bytes([start_byte]))
            if start_idx == -1:
                return None

            end_idx = data.find(bytes([end_byte]), start_idx + 1)
            if end_idx == -1:
                return None

            # Извлекаем пакет
            packet = data[start_idx:end_idx + 1]

            # Удаляем обработанные данные из буфера
            for _ in range(end_idx + 1):
                self.buffer.popleft()

            return packet


    # Пример использования
    rb = RingBuffer()
    rb.write(b'\x00\x01\xAA\x07\x01\x12\x34\x56\x78\x3C\xA2\x55\xFF')
    packet = rb.find_packet()
    print(packet.hex(':') if packet else "Пакет не найден")


# ======================================================================================================================
# БЛОК 13: ПРАКТИЧЕСКИЙ ПРИМЕР - RFID + УЛЬТРАЗВУК
# ============================================================================
# ПРИНЦИП: Объединяем всё вместе для реального сценария
def test_110():
    def process_sensor_stream():
        """
        Читаем RFID метки и данные ультразвукового датчика
        Собираем в структуру и отправляем дальше
        """
        # Имитация принятых данных
        rfid_packet = bytes.fromhex('AA 07 01 12 34 56 78 3C A2 55')
        ultrasonic_packet = bytes.fromhex('BB 04 0F 42 00 00 00 55')

        result = {
            'timestamp': 1234567890,
            'rfid': None,
            'distance_mm': None
        }

        # Парсим RFID
        if rfid_packet[0] == 0xAA:
            tag_id = int.from_bytes(rfid_packet[3:7], 'big')
            result['rfid'] = {
                'id': f"{tag_id:010d}",
                'type': 'EM4100' if rfid_packet[2] == 0x01 else 'Unknown',
                'rssi': -rfid_packet[7]
            }

        # Парсим ультразвук
        if ultrasonic_packet[0] == 0xBB:
            distance = int.from_bytes(ultrasonic_packet[2:4], 'big')
            result['distance_mm'] = distance

        # Формируем выходной пакет для передачи
        # [TIME(4)][RFID_ID(4)][DISTANCE(2)][RSSI(1)]
        output = bytearray()
        output.extend(result['timestamp'].to_bytes(4, 'big'))

        if result['rfid']:
            rfid_id = int(result['rfid']['id'])
            output.extend(rfid_id.to_bytes(4, 'big'))
            output.append(result['rfid']['rssi'] & 0xFF)

        output.extend(result['distance_mm'].to_bytes(2, 'big'))

        # Добавляем простую контрольную сумму
        checksum = sum(output) & 0xFF
        output.append(checksum)

        return bytes(output)


    # Запуск примера
    final_packet = process_sensor_stream()
    print(f"Итоговый пакет: {final_packet.hex(':')}")


# ======================================================================================================================
# БЛОК 14: ОТЛАДКА И ЛОГГИРОВАНИЕ
# ============================================================================
# ПРИНЦИП: Для отладки UART нужен читаемый вывод
def test_111():
    def hexdump(data: bytes, title: str = "HEX DUMP"):
        """Форматированный дамп байтов как в Wireshark"""
        print(f"\n{title}:")
        print("        00 01 02 03 04 05 06 07  08 09 0A 0B 0C 0D 0E 0F")
        print("-" * 60)

        for i in range(0, len(data), 16):
            chunk = data[i:i + 16]
            hex_part = ' '.join(f'{b:02X}' for b in chunk)
            # ASCII представление
            ascii_part = ''.join(chr(b) if 32 <= b < 127 else '.' for b in chunk)
            print(f"{i:08X}: {hex_part:<48} {ascii_part}")


    # Пример дампа пакета
    packet = bytes.fromhex('AA 07 01 12 34 56 78 3C A2 55')
    hexdump(packet, "RFID PACKET")

# ======================================================================================================================
# БЛОК 15: ПОЛЕЗНЫЕ ОДНОСТРОЧНИКИ (ШПАРГАЛКА)
# ============================================================================
def test_112():
    # Конвертация одного байта
    b = 65
    hex_str = f"{b:02X}"  # 41
    bin_str = f"{b:08b}"  # 01000001

    # Байты в число и обратно
    num = int.from_bytes(b'\x12\x34', 'big')  # 4660
    bts = (4660).to_bytes(2, 'big')  # b'\x12\x34'

    # Проверка бита
    is_set = (0xAB >> 3) & 1  # Проверить 3-й бит

    # Циклический сдвиг байта
    rotated = ((0xAB << 1) | (0xAB >> 7)) & 0xFF

    # Быстрый XOR всех байтов
    checksum = 0
    for b in b'\x01\x02\x03':
        checksum ^= b

    # Поиск подстроки в байтах
    pos = b'\x00\xAA\xBB\x55'.find(b'\xAA\xBB')

    # Инвертирование битов в байте
    inverted = 0x0F ^ 0xFF  # = 0xF0

    print("\n" + "=" * 60)
    print("Справочник загружен. Используйте blocks как модуль или копируйте примеры.")
    print("=" * 60)


# ======================================================================================================================
