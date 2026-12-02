import pytest
from base_aux.base_lambdas.m1_lambda import *
from base_aux.base_values.m3_exceptions import *

from base_aux.bytes.m1_codecs import *


# ======================================================================================================================
@pytest.mark.parametrize(
    argnames="source, _EXPECTED",
    argvalues=[
        ('ABC', (False, False, False)),
        (1, (False, False, False)),
        (True, (False, False, False)),
        (None, (False, False, False)),

        (b'ABC', (True, False, True)),
        (b'', (True, False, True)),
        (b'\x00', (True, False, True)),
        (b'\n', (True, False, True)),
        (bytearray(b'ABC'), (True, False, True)),

        (123, (False, False, False)),
        ([1,2,3], (False, True, True)),
        ((1,2,3), (False, True, True)),
    ],
)
def test_1__check_funcs(source, _EXPECTED):
    Lambda(is__raw_bytes, source).check_expected__assert(_EXPECTED[0])
    Lambda(is__int_seq, source).check_expected__assert(_EXPECTED[1])
    Lambda(is__bytes_represented, source).check_expected__assert(_EXPECTED[2])


# ======================================================================================================================
class Test0_Inits:
    CODECS = [
        Base_BytesCodec,    # same as BytesCodec_UInt
        BytesCodec_UInt,

        BytesCodec_Raw,
        BytesCodec_RawFill,
        BytesCodec_Bool,

        BytesCodec_Float_255F99,
        BytesCodec_AsciiPrintable,
    ]

    @pytest.mark.parametrize(
        argnames="kwargs, _EXPECTED",
        argvalues=[
            # BLANK ------------------------------------------
            (dict(), None),

            # COUNT ------------------------------------------
            (dict(length=None), None),
            (dict(length=-1), Exc__ParamsInit),
            (dict(length=0), Exc__ParamsInit),
            (dict(length=1.1), Exc__ParamsInit),
            (dict(length=1), [None, None, None, None, None, Exc__ParamsInit, None, ]),
            (dict(length=2), None),

            # SCALE ------------------------------------------
            (dict(multiplier=None), None),
            (dict(multiplier=-1), Exc__ParamsInit),
            (dict(multiplier=0), Exc__ParamsInit),
            (dict(multiplier=1.1), [None, None, Exc__ParamsInit, Exc__ParamsInit, Exc__ParamsInit, Exc__ParamsInit, Exc__ParamsInit, ]),
            (dict(multiplier=1), None),
            (dict(multiplier=2), [None, None, Exc__ParamsInit, Exc__ParamsInit, Exc__ParamsInit, Exc__ParamsInit, Exc__ParamsInit, ]),

            # BYTEORDER ------------------------------------------
            (dict(big_endian=None), None),
            (dict(big_endian=True), None),
            (dict(big_endian=False), [None, None, Exc__ParamsInit, Exc__ParamsInit, None, None, None, ]),

            # SPECIAL ------------------------------------------
            (dict(WRONG=1), TypeError),

            (dict(ljust=None), [TypeError, TypeError, TypeError, TypeError, TypeError, TypeError, None]),
            (dict(ljust=True), [TypeError, TypeError, TypeError, TypeError, TypeError, TypeError, None]),
            (dict(ljust=False), [TypeError, TypeError, TypeError, TypeError, TypeError, TypeError, None]),
            (dict(ljust=1), [TypeError, TypeError, TypeError, TypeError, TypeError, TypeError, None]),
            (dict(ljust=10), [TypeError, TypeError, TypeError, TypeError, TypeError, TypeError, None]),
            (dict(ljust=-10), [TypeError, TypeError, TypeError, TypeError, TypeError, TypeError, None]),
            (dict(ljust="123"), [TypeError, TypeError, TypeError, TypeError, TypeError, TypeError, None]),

            (dict(blank_byte=None), [TypeError, TypeError, TypeError, TypeError, TypeError, TypeError, None]),
            (dict(blank_byte=1), [TypeError, TypeError, TypeError, TypeError, TypeError, TypeError, None]),
            (dict(blank_byte=b'\x01'), [TypeError, TypeError, TypeError, TypeError, TypeError, TypeError, None]),
            (dict(blank_byte=b'\x01\x02'), [TypeError, TypeError, TypeError, TypeError, TypeError, TypeError, Exc__ParamsInit]),
            (dict(blank_byte=b'10'), [TypeError, TypeError, TypeError, TypeError, TypeError, TypeError, Exc__ParamsInit]),
        ],
    )
    def test_0__init(self, kwargs, _EXPECTED):
        if not isinstance(_EXPECTED, (list, tuple)):
            _EXPECTED = [_EXPECTED, ] * len(self.CODECS)

        for victim, _expected in zip(self.CODECS, _EXPECTED):
            Lambda(victim, **kwargs).check_expected__assert(_expected if _expected else Base_BytesCodec)


# ======================================================================================================================
CODECS: dict[type, bool] = {
    # DISABLE manually for debugging purpose
    BytesCodec_Raw: True,
    # BytesCodec_Raw: False,
    BytesCodec_RawFill: True,
    # BytesCodec_RawFill: False,
    BytesCodec_Bool: True,
    # BytesCodec_Bool: False,
    BytesCodec_UInt: True,
    # BytesCodec_UInt: False,
    BytesCodec_Float_255F99: True,
    # BytesCodec_Float_255F99: False,
    BytesCodec_AsciiPrintable: True,
    # BytesCodec_AsciiPrintable: False,
}


TEST_CASES = [
    # ==================================================================================================================
    # LENGTH-1=BYTEREPRESENTED -----------------------------------------------------------------------------------------
    (dict(length=1), b'', [
        [b'', Exc__BytesLength,                 b'', Exc__BytesLength],
        [b'', Exc__BytesLength,                 b'', Exc__BytesLength],
        [False, Exc__BytesLength,               Exc__DataValidate, Exc__BytesLength],
        [0, Exc__BytesLength,                   Exc__DataValidate, Exc__BytesLength],
        [Exc__ParamsInit, Exc__ParamsInit,      Exc__ParamsInit, Exc__ParamsInit],
        ['', Exc__BytesLength,                  Exc__DataValidate, Exc__BytesLength],
    ]),

    (dict(length=1), b'\x00', [
        [b'\x00', b'\x00',                      b'\x00', b'\x00'],
        [b'\x00', b'\x00',                      b'\x00', b'\x00'],
        [False, False,                          Exc__DataValidate, b'\x00'],
        [0, 0,                                  Exc__DataValidate, b'\x00'],
        [Exc__ParamsInit, Exc__ParamsInit,      Exc__ParamsInit, Exc__ParamsInit],
        ['','',                                 Exc__DataValidate, b'\x00'],
    ]),
    (dict(length=1), [0, ], [
        [b'\x00', b'\x00',                      b'\x00', b'\x00'],
        [b'\x00', b'\x00',                      b'\x00', b'\x00'],
        [False, False,                          Exc__DataValidate, b'\x00'],
        [0, 0,                                  Exc__DataValidate, b'\x00'],
        [Exc__ParamsInit, Exc__ParamsInit,      Exc__ParamsInit, Exc__ParamsInit],
        ['', '',                                Exc__DataValidate, b'\x00'],
    ]),
    (dict(length=1), bytearray([0, ]), [
        [b'\x00', b'\x00',                      b'\x00', b'\x00'],
        [b'\x00', b'\x00',                      b'\x00', b'\x00'],
        [False, False,                          Exc__DataValidate, b'\x00'],
        [0, 0,                                  Exc__DataValidate, b'\x00'],
        [Exc__ParamsInit, Exc__ParamsInit,      Exc__ParamsInit, Exc__ParamsInit],
        ['', '',                                Exc__DataValidate, b'\x00'],
    ]),

    (dict(length=1), b'\x01', [
        [b'\x01', b'\x01',                      b'\x01', b'\x01'],
        [b'\x01', b'\x01',                      b'\x01', b'\x01'],
        [True, True,                            Exc__DataValidate, b'\x01'],
        [1, 1,                                  Exc__DataValidate, b'\x01'],
        [Exc__ParamsInit, Exc__ParamsInit,      Exc__ParamsInit, Exc__ParamsInit],
        [Exc__DataValidate, Exc__DataValidate,  Exc__DataValidate, b'\x01'],
    ]),
    (dict(length=1), [1, ], [
        [b'\x01', b'\x01',                      b'\x01', b'\x01'],
        [b'\x01', b'\x01',                      b'\x01', b'\x01'],
        [True, True,                            Exc__DataValidate, b'\x01'],
        [1, 1,                                  Exc__DataValidate, b'\x01'],
        [Exc__ParamsInit, Exc__ParamsInit,      Exc__ParamsInit, Exc__ParamsInit],
        [Exc__DataValidate, Exc__DataValidate,  Exc__DataValidate, b'\x01'],
    ]),
    (dict(length=1), bytearray([1, ]), [
        [b'\x01', b'\x01',                      b'\x01', b'\x01'],
        [b'\x01', b'\x01',                      b'\x01', b'\x01'],
        [True, True,                            Exc__DataValidate, b'\x01'],
        [1, 1,                                  Exc__DataValidate, b'\x01'],
        [Exc__ParamsInit, Exc__ParamsInit,      Exc__ParamsInit, Exc__ParamsInit],
        [Exc__DataValidate, Exc__DataValidate,  Exc__DataValidate, b'\x01'],
    ]),

    (dict(length=1), b'\x5A', [
        [b'\x5A', b'\x5A',                      b'\x5A', b'\x5A'],
        [b'\x5A', b'\x5A',                      b'\x5A', b'\x5A'],
        [True, True,                            Exc__DataValidate, b'\x5A'],
        [90, 90,                                Exc__DataValidate, b'\x5A'],
        [Exc__ParamsInit, Exc__ParamsInit,      Exc__ParamsInit, Exc__ParamsInit],
        ['Z', 'Z',                              Exc__DataValidate, b'\x5A'],
    ]),

    (dict(length=1), b'\xFF', [
        [b'\xFF', b'\xFF',                      b'\xFF', b'\xFF'],
        [b'\xFF', b'\xFF',                      b'\xFF', b'\xFF'],
        [True, True,                            Exc__DataValidate, b'\xFF'],
        [255, 255,                              Exc__DataValidate, b'\xFF'],
        [Exc__ParamsInit, Exc__ParamsInit,      Exc__ParamsInit, Exc__ParamsInit],
        [Exc__DataValidate, Exc__DataValidate,  Exc__DataValidate, b'\xFF'],
    ]),

    # LENGTH=1=2=NOT BYTES-1=BOOLS -------------------------------------------------------------------------------------
    (dict(length=1), None, [
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__BytesRepresented, Exc__BytesRepresented,  b'\x00', b'\x00'],
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__ParamsInit, Exc__ParamsInit,              Exc__ParamsInit, Exc__ParamsInit],
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
     ]),
    (dict(length=1), False, [
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__BytesRepresented, Exc__BytesRepresented,  b'\x00', b'\x00'],
        [Exc__BytesRepresented, Exc__BytesRepresented,  b'\x00', b'\x00'],
        [Exc__ParamsInit, Exc__ParamsInit,              Exc__ParamsInit, Exc__ParamsInit],
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
     ]),
    (dict(length=1), True, [
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__BytesRepresented, Exc__BytesRepresented,  b'\x01', b'\x01'],
        [Exc__BytesRepresented, Exc__BytesRepresented,  b'\x01', b'\x01'],
        [Exc__ParamsInit, Exc__ParamsInit,              Exc__ParamsInit, Exc__ParamsInit],
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
    ]),

    # LENGTH=1-2=NOT BYTES-2=STR ---------------------------------------------------------------------------------------
    (dict(length=1), "0", [
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__BytesRepresented, Exc__BytesRepresented,  b'\x01', b'\x01'],
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__ParamsInit, Exc__ParamsInit,              Exc__ParamsInit, Exc__ParamsInit],
        [Exc__BytesRepresented, Exc__BytesRepresented,  b"0", b"0"],
     ]),
    (dict(length=1), "1", [
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__BytesRepresented, Exc__BytesRepresented,  b'\x01', b'\x01'],
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__ParamsInit, Exc__ParamsInit,              Exc__ParamsInit, Exc__ParamsInit],
        [Exc__BytesRepresented, Exc__BytesRepresented,  b"1", b"1"],
     ]),
    (dict(length=1), "hello", [
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__BytesRepresented, Exc__BytesRepresented,  b'\x01', b'\x01'],
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__ParamsInit, Exc__ParamsInit,              Exc__ParamsInit, Exc__ParamsInit],
        [Exc__BytesRepresented, Exc__BytesRepresented,  b"hello", Exc__BytesLength],
    ]),

    # LENGTH=1-2=NOT BYTES-3=INT ---------------------------------------------------------------------------------------
    (dict(length=1), -1, [
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__BytesRepresented, Exc__BytesRepresented,  b'\x01', b'\x01'],
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__ParamsInit, Exc__ParamsInit,              Exc__ParamsInit, Exc__ParamsInit],
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
    ]),
    (dict(length=1), 0, [
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__BytesRepresented, Exc__BytesRepresented,  b'\x00', b'\x00'],
        [Exc__BytesRepresented, Exc__BytesRepresented,  b'\x00', b'\x00'],
        [Exc__ParamsInit, Exc__ParamsInit,              Exc__ParamsInit, Exc__ParamsInit],
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
    ]),
    (dict(length=1), 1, [
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__BytesRepresented, Exc__BytesRepresented,  b'\x01', b'\x01'],
        [Exc__BytesRepresented, Exc__BytesRepresented,  b'\x01', b'\x01'],
        [Exc__ParamsInit, Exc__ParamsInit,              Exc__ParamsInit, Exc__ParamsInit],
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
    ]),
    (dict(length=1), 90, [
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__BytesRepresented, Exc__BytesRepresented,  b'\x01', b'\x01'],
        [Exc__BytesRepresented, Exc__BytesRepresented,  b'\x5A', b'\x5A'],
        [Exc__ParamsInit, Exc__ParamsInit,              Exc__ParamsInit, Exc__ParamsInit],
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
     ]),
    (dict(length=1), 255, [
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__BytesRepresented, Exc__BytesRepresented,  b'\x01', b'\x01'],
        [Exc__BytesRepresented, Exc__BytesRepresented,  b'\xFF', b'\xFF'],
        [Exc__ParamsInit, Exc__ParamsInit,              Exc__ParamsInit, Exc__ParamsInit],
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
     ]),
    (dict(length=1), 256, [
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__BytesRepresented, Exc__BytesRepresented,  b'\x01', b'\x01'],
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__ParamsInit, Exc__ParamsInit,              Exc__ParamsInit, Exc__ParamsInit],
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
     ]),
    # LENGTH=1-2=NOT BYTES-4=FLOAT -------------------------------------------------------------------------------------
    (dict(length=1), 0.99, [
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__BytesRepresented, Exc__BytesRepresented,  b'\x01', b'\x01'],
        [Exc__BytesRepresented, Exc__BytesRepresented,  b'\x01', b'\x01'],
        [Exc__ParamsInit, Exc__ParamsInit,              Exc__ParamsInit, Exc__ParamsInit],
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
    ]),

    # LENGTH=2-1=BYTES =================================================================================================
    (dict(length=2), b'\x00', [
        [b'\x00', Exc__BytesLength,             b'\x00', Exc__BytesLength],
        [b'\x00', Exc__BytesLength,             b'\x00\x00', b'\x00\x00'],
        [False, Exc__BytesLength,               Exc__DataValidate, Exc__BytesLength],
        [0, Exc__BytesLength,                   Exc__DataValidate, Exc__BytesLength],
        [Exc__BytesLength, Exc__BytesLength,    Exc__DataValidate, Exc__BytesLength],
        ["", Exc__BytesLength,                  Exc__DataValidate, Exc__BytesLength],
    ]),
    (dict(length=2), b'\x01', [
        [b'\x01', Exc__BytesLength,             b'\x01', Exc__BytesLength],
        [b'\x01', Exc__BytesLength,             b'\x01\x01', b'\x01\x01'],
        [True, Exc__BytesLength,                Exc__DataValidate, Exc__BytesLength],
        [1, Exc__BytesLength,                   Exc__DataValidate, Exc__BytesLength],
        [Exc__BytesLength, Exc__BytesLength,    Exc__DataValidate, Exc__BytesLength],
        [Exc__DataValidate, Exc__BytesLength,   Exc__DataValidate, Exc__BytesLength],
    ]),
    (dict(length=2), b'\x5A', [
        [b'\x5A', Exc__BytesLength,             b'\x5A', Exc__BytesLength],
        [b'\x5A', Exc__BytesLength,             b'\x5A\x5A', b'\x5A\x5A'],
        [True, Exc__BytesLength,                Exc__DataValidate, Exc__BytesLength],
        [90, Exc__BytesLength,                  Exc__DataValidate, Exc__BytesLength],
        [Exc__BytesLength, Exc__BytesLength,    Exc__DataValidate, Exc__BytesLength],
        ["Z", Exc__BytesLength,                 Exc__DataValidate, Exc__BytesLength],
    ]),
    (dict(length=2), b'\xFF', [
        [b'\xFF', Exc__BytesLength,             b'\xFF', Exc__BytesLength],
        [b'\xFF', Exc__BytesLength,             b'\xFF\xFF', b'\xFF\xFF'],
        [True, Exc__BytesLength,                Exc__DataValidate, Exc__BytesLength],
        [255, Exc__BytesLength,                 Exc__DataValidate, Exc__BytesLength],
        [Exc__BytesLength, Exc__BytesLength,    Exc__DataValidate, Exc__BytesLength],
        [Exc__DataValidate, Exc__BytesLength,   Exc__DataValidate, Exc__BytesLength],
    ]),

    (dict(length=2), b'\x00\x00', [
        [b'\x00\x00', b'\x00\x00',  b'\x00\x00', b'\x00\x00'],
        [b'\x00\x00', b'\x00\x00',  b'\x00\x00', b'\x00\x00'],
        [False, False,              Exc__DataValidate, b'\x00\x00'],
        [0, 0,                      Exc__DataValidate, b'\x00\x00'],
        [0.0, 0.0,                  Exc__DataValidate, b'\x00\x00'],
        ['', '',                    Exc__DataValidate, b'\x00\x00'],
    ]),
    (dict(length=2), b'\x00\x01', [
        [b'\x00\x01', b'\x00\x01',              b'\x00\x01', b'\x00\x01'],
        [b'\x00\x01', b'\x00\x01',              b'\x00\x01', b'\x00\x01'],
        [True, True,                            Exc__DataValidate, b'\x00\x01'],
        [1, 1,                                  Exc__DataValidate, b'\x00\x01'],
        [0.01, 0.01,                            Exc__DataValidate, b'\x00\x01'],
        [Exc__DataValidate, Exc__DataValidate,  Exc__DataValidate, b'\x00\x01'],
    ]),
    (dict(length=2), b'\x01\x00', [
        [b'\x01\x00', b'\x01\x00',              b'\x01\x00', b'\x01\x00'],
        [b'\x01\x00', b'\x01\x00',              b'\x01\x00', b'\x01\x00'],
        [True, True,                            Exc__DataValidate, b'\x01\x00'],
        [256, 256,                              Exc__DataValidate, b'\x01\x00'],
        [1.0, 1.0,                              Exc__DataValidate, b'\x01\x00'],
        [Exc__DataValidate, Exc__DataValidate,  Exc__DataValidate, b'\x01\x00'],
    ]),
    (dict(length=2), b'\x5A\x00', [
        [b'\x5A\x00', b'\x5A\x00',  b'\x5A\x00', b'\x5A\x00'],
        [b'\x5A\x00', b'\x5A\x00',  b'\x5A\x00', b'\x5A\x00'],
        [True, True,                Exc__DataValidate, b'\x5A\x00'],
        [23040, 23040,              Exc__DataValidate, b'\x5A\x00'],
        [90.0, 90.0,                Exc__DataValidate, b'\x5A\x00'],
        ["Z", "Z",                  Exc__DataValidate, b'\x5A\x00'],
    ]),
    (dict(length=2), b'\x00\x5A', [
        [b'\x00\x5A', b'\x00\x5A',  b'\x00\x5A', b'\x00\x5A'],
        [b'\x00\x5A', b'\x00\x5A',  b'\x00\x5A', b'\x00\x5A'],
        [True, True,                Exc__DataValidate, b'\x00\x5A'],
        [90, 90,                    Exc__DataValidate, b'\x00\x5A'],
        [0.90, 0.90,                Exc__DataValidate, b'\x00\x5A'],
        ["Z", "Z",                  Exc__DataValidate, b'\x00\x5A'],
    ]),
    (dict(length=2), b'\xFF\xFF', [
        [b'\xFF\xFF', b'\xFF\xFF',              b'\xFF\xFF', b'\xFF\xFF'],
        [b'\xFF\xFF', b'\xFF\xFF',              b'\xFF\xFF', b'\xFF\xFF'],
        [True, True,                            Exc__DataValidate, b'\xFF\xFF'],
        [65535, 65535,                          Exc__DataValidate, b'\xFF\xFF'],
        [Exc__DataValidate, Exc__DataValidate,  Exc__DataValidate, b'\xFF\xFF'],
        [Exc__DataValidate, Exc__DataValidate,  Exc__DataValidate, b'\xFF\xFF'],
    ]),
    (dict(length=2), b'\xFF\x63', [
        [b'\xFF\x63', b'\xFF\x63',              b'\xFF\x63', b'\xFF\x63'],
        [b'\xFF\x63', b'\xFF\x63',              b'\xFF\x63', b'\xFF\x63'],
        [True, True,                            Exc__DataValidate, b'\xFF\x63'],
        [65379, 65379,                          Exc__DataValidate, b'\xFF\x63'],
        [255.99, 255.99,                        Exc__DataValidate, b'\xFF\x63'],
        [Exc__DataValidate, Exc__DataValidate,  Exc__DataValidate, b'\xFF\x63'],
    ]),

    # LENGTH=2-2=NOT BYTES ----------------------------------------------------------------------------------------
    (dict(length=2), None, [
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__BytesRepresented, Exc__BytesRepresented,  b'\x00\x00', b'\x00\x00'],
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
    ]),
    (dict(length=2), False, [
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__BytesRepresented, Exc__BytesRepresented,  b'\x00\x00', b'\x00\x00'],
        [Exc__BytesRepresented, Exc__BytesRepresented,  b'\x00\x00', b'\x00\x00'],
        [Exc__BytesRepresented, Exc__BytesRepresented,  b'\x00\x00', b'\x00\x00'],  # исключительно!!! isinstance(False, int) == True!!!
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
     ]),
    (dict(length=2), True, [
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__BytesRepresented, Exc__BytesRepresented,  b'\x00\x01', b'\x00\x01'],
        [Exc__BytesRepresented, Exc__BytesRepresented,  b'\x00\x01', b'\x00\x01'],
        [Exc__BytesRepresented, Exc__BytesRepresented,  b'\x01\x00', b'\x01\x00'],  # исключительно!!! isinstance(True, int) == True!!!
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
     ]),

    # LENGTH=1-2=NOT BYTES-2=STR ---------------------------------------------------------------------------------------
    (dict(length=2), 'hello', [
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__BytesRepresented, Exc__BytesRepresented,  b'\x00\x01', b'\x00\x01'],
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__BytesRepresented, Exc__BytesRepresented,  b'hello', Exc__BytesLength],
     ]),

    # LENGTH=1-2=NOT BYTES-3=INT ---------------------------------------------------------------------------------------
    (dict(length=2), 255, [
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__BytesRepresented, Exc__BytesRepresented,  b'\x00\x01', b'\x00\x01'],
        [Exc__BytesRepresented, Exc__BytesRepresented,  b'\x00\xFF', b'\x00\xFF'],
        [Exc__BytesRepresented, Exc__BytesRepresented,  b'\xFF\x00', b'\xFF\x00'],
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
    ]),
    (dict(length=2), 256, [
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__BytesRepresented, Exc__BytesRepresented,  b'\x00\x01', b'\x00\x01'],
        [Exc__BytesRepresented, Exc__BytesRepresented,  b'\x01\x00', b'\x01\x00'],
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
    ]),

    # LENGTH=1-2=NOT BYTES-4=FLOAT -------------------------------------------------------------------------------------
    (dict(length=2), 0.99, [
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__BytesRepresented, Exc__BytesRepresented,  b'\x00\x01', b'\x00\x01'],
        [Exc__BytesRepresented, Exc__BytesRepresented,  b'\x00\x01', b'\x00\x01'],
        [Exc__BytesRepresented, Exc__BytesRepresented,  b'\x00\x63', b'\x00\x63'],
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
    ]),
    (dict(length=2), 255.99, [
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__BytesRepresented, Exc__BytesRepresented,  b'\x00\x01', b'\x00\x01'],
        [Exc__BytesRepresented, Exc__BytesRepresented,  b'\x01\x00', b'\x01\x00'],
        [Exc__BytesRepresented, Exc__BytesRepresented,  b'\xFF\x63', b'\xFF\x63'],
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
    ]),
    (dict(length=2), 255.991, [
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__BytesRepresented, Exc__BytesRepresented,  Exc__DataValidate, Exc__DataValidate],
        [Exc__BytesRepresented, Exc__BytesRepresented, b'\x00\x01', b'\x00\x01'],
        [Exc__BytesRepresented, Exc__BytesRepresented, b'\x01\x00', b'\x01\x00'],
        [Exc__BytesRepresented, Exc__BytesRepresented, b'\xFF\x63', b'\xFF\x63'],   # принудительное округление!!!
        [Exc__BytesRepresented, Exc__BytesRepresented, Exc__DataValidate, Exc__DataValidate],
    ]),

    # SCALE ------------------------------------------------------------------------------------------------------------
    (dict(multiplier=10, length=1), b'\x00', [
        [Exc__ParamsInit, Exc__ParamsInit,      Exc__ParamsInit, Exc__ParamsInit],
        [Exc__ParamsInit, Exc__ParamsInit,      Exc__ParamsInit, Exc__ParamsInit],
        [Exc__ParamsInit, Exc__ParamsInit,      Exc__ParamsInit, Exc__ParamsInit],
        [0, 0,                                  Exc__DataValidate, b'\x00'],
        [Exc__ParamsInit, Exc__ParamsInit,      Exc__ParamsInit, Exc__ParamsInit],
        [Exc__ParamsInit, Exc__ParamsInit,      Exc__ParamsInit, Exc__ParamsInit],
    ]),
    (dict(multiplier=10, length=1), b'\x01', [
        [Exc__ParamsInit, Exc__ParamsInit,      Exc__ParamsInit, Exc__ParamsInit],
        [Exc__ParamsInit, Exc__ParamsInit,      Exc__ParamsInit, Exc__ParamsInit],
        [Exc__ParamsInit, Exc__ParamsInit,      Exc__ParamsInit, Exc__ParamsInit],
        [10, 10,                                Exc__DataValidate, b'\x01'],
        [Exc__ParamsInit, Exc__ParamsInit,      Exc__ParamsInit, Exc__ParamsInit],
        [Exc__ParamsInit, Exc__ParamsInit,      Exc__ParamsInit, Exc__ParamsInit],
    ]),
    (dict(multiplier=0.1, length=1), b'\x01', [
        [Exc__ParamsInit, Exc__ParamsInit,      Exc__ParamsInit, Exc__ParamsInit],
        [Exc__ParamsInit, Exc__ParamsInit,      Exc__ParamsInit, Exc__ParamsInit],
        [Exc__ParamsInit, Exc__ParamsInit,      Exc__ParamsInit, Exc__ParamsInit],
        [0.1, 0.1,                              Exc__DataValidate, b'\x01'],
        [Exc__ParamsInit, Exc__ParamsInit,      Exc__ParamsInit, Exc__ParamsInit],
        [Exc__ParamsInit, Exc__ParamsInit,      Exc__ParamsInit, Exc__ParamsInit],
    ]),
    (dict(multiplier=10, length=1), b'\xFF', [
        [Exc__ParamsInit, Exc__ParamsInit,      Exc__ParamsInit, Exc__ParamsInit],
        [Exc__ParamsInit, Exc__ParamsInit,      Exc__ParamsInit, Exc__ParamsInit],
        [Exc__ParamsInit, Exc__ParamsInit,      Exc__ParamsInit, Exc__ParamsInit],
        [2550, 2550,                            Exc__DataValidate, b'\xFF'],
        [Exc__ParamsInit, Exc__ParamsInit,      Exc__ParamsInit, Exc__ParamsInit],
        [Exc__ParamsInit, Exc__ParamsInit,      Exc__ParamsInit, Exc__ParamsInit],
    ]),

    (dict(multiplier=10, length=1), 0, [
        [Exc__ParamsInit, Exc__ParamsInit,              Exc__ParamsInit, Exc__ParamsInit],
        [Exc__ParamsInit, Exc__ParamsInit,              Exc__ParamsInit, Exc__ParamsInit],
        [Exc__ParamsInit, Exc__ParamsInit,              Exc__ParamsInit, Exc__ParamsInit],
        [Exc__BytesRepresented, Exc__BytesRepresented,  b'\x00', b'\x00'],
        [Exc__ParamsInit, Exc__ParamsInit,              Exc__ParamsInit, Exc__ParamsInit],
        [Exc__ParamsInit, Exc__ParamsInit,              Exc__ParamsInit, Exc__ParamsInit],
    ]),
    (dict(multiplier=10, length=1), 1, [
        [Exc__ParamsInit, Exc__ParamsInit,              Exc__ParamsInit, Exc__ParamsInit],
        [Exc__ParamsInit, Exc__ParamsInit,              Exc__ParamsInit, Exc__ParamsInit],
        [Exc__ParamsInit, Exc__ParamsInit,              Exc__ParamsInit, Exc__ParamsInit],
        [Exc__BytesRepresented, Exc__BytesRepresented,  b'\x00', b'\x00'],
        [Exc__ParamsInit, Exc__ParamsInit,              Exc__ParamsInit, Exc__ParamsInit],
        [Exc__ParamsInit, Exc__ParamsInit,              Exc__ParamsInit, Exc__ParamsInit],
    ]),
    (dict(multiplier=0.1, length=1), 0.1, [
        [Exc__ParamsInit, Exc__ParamsInit,              Exc__ParamsInit, Exc__ParamsInit],
        [Exc__ParamsInit, Exc__ParamsInit,              Exc__ParamsInit, Exc__ParamsInit],
        [Exc__ParamsInit, Exc__ParamsInit,              Exc__ParamsInit, Exc__ParamsInit],
        [Exc__BytesRepresented, Exc__BytesRepresented,  b'\x01', b'\x01'],
        [Exc__ParamsInit, Exc__ParamsInit,              Exc__ParamsInit, Exc__ParamsInit],
        [Exc__ParamsInit, Exc__ParamsInit,              Exc__ParamsInit, Exc__ParamsInit],
    ]),
    (dict(multiplier=10, length=1), 255, [
        [Exc__ParamsInit, Exc__ParamsInit,              Exc__ParamsInit, Exc__ParamsInit],
        [Exc__ParamsInit, Exc__ParamsInit,              Exc__ParamsInit, Exc__ParamsInit],
        [Exc__ParamsInit, Exc__ParamsInit,              Exc__ParamsInit, Exc__ParamsInit],
        [Exc__BytesRepresented, Exc__BytesRepresented,  b'\x1A', b'\x1A'],     # 25.5-->26
        [Exc__ParamsInit, Exc__ParamsInit,              Exc__ParamsInit, Exc__ParamsInit],
        [Exc__ParamsInit, Exc__ParamsInit,              Exc__ParamsInit, Exc__ParamsInit],
    ]),

    (dict(multiplier=0.1, length=1), 1, [
        [Exc__ParamsInit, Exc__ParamsInit, Exc__ParamsInit, Exc__ParamsInit],
        [Exc__ParamsInit, Exc__ParamsInit, Exc__ParamsInit, Exc__ParamsInit],
        [Exc__ParamsInit, Exc__ParamsInit, Exc__ParamsInit, Exc__ParamsInit],
        [Exc__BytesRepresented, Exc__BytesRepresented,      b'\x0A', b'\x0A'],
        [Exc__ParamsInit, Exc__ParamsInit, Exc__ParamsInit, Exc__ParamsInit],
        [Exc__ParamsInit, Exc__ParamsInit, Exc__ParamsInit, Exc__ParamsInit],
    ]),
    (dict(multiplier=0.1, length=1), 10, [
        [Exc__ParamsInit, Exc__ParamsInit, Exc__ParamsInit, Exc__ParamsInit],
        [Exc__ParamsInit, Exc__ParamsInit, Exc__ParamsInit, Exc__ParamsInit],
        [Exc__ParamsInit, Exc__ParamsInit, Exc__ParamsInit, Exc__ParamsInit],
        [Exc__BytesRepresented, Exc__BytesRepresented,      b'\x64', b'\x64'],  # -->100
        [Exc__ParamsInit, Exc__ParamsInit, Exc__ParamsInit, Exc__ParamsInit],
        [Exc__ParamsInit, Exc__ParamsInit, Exc__ParamsInit, Exc__ParamsInit],
    ]),
]


# ======================================================================================================================
class Test1_Codecs:
    def test_0__direct(self):
        pass
        # print(BytesCodec_Float_255F99()._encode_strict(True))
        # Lambda(BytesCodec_Raw()._encode_strict, 256).check_expected__assert(Exc__DataValidate)

    @pytest.mark.parametrize(
        argnames="index_func",   # [_decode_strict, decode_and_validate, _enc/enc_validate]
        argvalues=[
            0,  # _decode_strict
            1,  # decode_and_validate
            2,  # _encode_strict
            3,  # encode_and_validate
        ],
    )
    @pytest.mark.parametrize(
        argnames="codec_cls",
        argvalues=CODECS,
    )
    @pytest.mark.parametrize(
        argnames="test_case",
        argvalues=TEST_CASES,
    )
    def test_1__full_grid(self, codec_cls, index_func, test_case):
        if not CODECS.get(codec_cls, False):
            pytest.skip(f"{codec_cls.__name__}")

        index_codec = list(CODECS).index(codec_cls)
        kwargs, source, _EXPECTED = test_case
        _expected_for_codec = _EXPECTED[index_codec]

        # TEST ------
        try:
            victim = codec_cls(**kwargs)
        except Exception as exc:
            Lambda(exc).check_expected__assert(_expected_for_codec[index_func])
            return

        func_links = [
            victim._decode_strict,
            victim.decode_and_validate,
            victim._encode_strict,
            victim.encode_and_validate,
        ]
        Lambda(func_links[index_func], source).check_expected__assert(_expected_for_codec[index_func])


# ======================================================================================================================
class Test2_SInt:
    """
    Отдельная параметризация для BytesCodec_SInt — не раздуваем TEST_CASES,
    но получаем полную картину по всем кейсам (pytest не остановится на первом).
    """
    @pytest.mark.parametrize(
        argnames="length, min_value, max_value",
        argvalues=[
            (1, -128, 127),
            (2, -32_768, 32_767),
            (3, -8_388_608, 8_388_607),
            (4, -2_147_483_648, 2_147_483_647),
            (8, -9_223_372_036_854_775_808, 9_223_372_036_854_775_807),
        ],
    )
    def test_0__bounds(self, length, min_value, max_value):
        victim = BytesCodec_SInt(length)

        # round-trip на границах
        Lambda(victim.decode_and_validate, victim.encode_and_validate(min_value)).check_expected__assert(min_value)
        Lambda(victim.decode_and_validate, victim.encode_and_validate(max_value)).check_expected__assert(max_value)

        # выход за границы
        Lambda(victim.encode_and_validate, min_value - 1).check_expected__assert(Exc__DataValidate)
        Lambda(victim.encode_and_validate, max_value + 1).check_expected__assert(Exc__DataValidate)

    @pytest.mark.parametrize(
        argnames="length, raw, expected_value",
        argvalues=[
            # NOTABLE HUMAN
            (1, b'\x00', 0),
            (1, b'\x11', 17),
            (1, b'\x22', 34),
            (1, b'\x33', 51),
            (1, b'\x44', 68),
            (1, b'\x55', 85),
            (1, b'\x66', 102),
            (1, b'\x77', 119),
            (1, b'\x88', -120),
            (1, b'\x99', -103),
            (1, b'\xAA', -86),
            (1, b'\xBB', -69),
            (1, b'\xCC', -52),
            (1, b'\xDD', -35),
            (1, b'\xEE', -18),
            (1, b'\xFF', -1),

            (2, b'\x00\x00', 0),
            (2, b'\x00\x11', 17),
            (2, b'\x11\x22', 4386),

            # ---------------------------------------
            # 1 byte
            (1, b'\x00', 0),
            (1, b'\x7F', 127),
            (1, b'\x80', -128),
            (1, b'\xFF', -1),
            # 2 bytes (big-endian default)
            (2, b'\x00\x00', 0),
            (2, b'\x7F\xFF', 32_767),
            (2, b'\x80\x00', -32_768),
            (2, b'\xFF\xFF', -1),
            # 4 bytes
            (4, b'\x7F\xFF\xFF\xFF', 2_147_483_647),
            (4, b'\x80\x00\x00\x00', -2_147_483_648),
            (4, b'\xFF\xFF\xFF\xFF', -1),
        ],
    )
    def test_1__decode(self, length, raw, expected_value):
        victim = BytesCodec_SInt(length)
        Lambda(victim.decode_and_validate, raw).check_expected__assert(expected_value)

    @pytest.mark.parametrize(
        argnames="length, value, expected_raw",
        argvalues=[
            (1, 0, b'\x00'),
            (1, 127, b'\x7F'),
            (1, -128, b'\x80'),
            (1, -1, b'\xFF'),
            (2, 0, b'\x00\x00'),
            (2, 32_767, b'\x7F\xFF'),
            (2, -32_768, b'\x80\x00'),
            (2, -1, b'\xFF\xFF'),
            (4, 2_147_483_647, b'\x7F\xFF\xFF\xFF'),
            (4, -2_147_483_648, b'\x80\x00\x00\x00'),
            (4, -1, b'\xFF\xFF\xFF\xFF'),
        ],
    )
    def test_2__encode(self, length, value, expected_raw):
        victim = BytesCodec_SInt(length)
        Lambda(victim.encode_and_validate, value).check_expected__assert(expected_raw)

    @pytest.mark.parametrize(
        argnames="length, value, _EXPECTED",
        argvalues=[
            (1, -129, Exc__DataValidate),
            (1, 128, Exc__DataValidate),
            (2, -32_769, Exc__DataValidate),
            (2, 32_768, Exc__DataValidate),
            (1, None, Exc__DataValidate),      # не bytes и не число -> упадёт на codec
            (1, "abc", Exc__DataValidate),     # не число
        ],
    )
    def test_3__invalid(self, length, value, _EXPECTED):
        victim = BytesCodec_SInt(length)
        Lambda(victim.encode_and_validate, value).check_expected__assert(_EXPECTED)

    @pytest.mark.parametrize(
        argnames="length, big_endian, value, expected_raw",
        argvalues=[
            (2, True, 17, b'\x00\x11'),
            (2, False, 17, b'\x11\x00'),

            (2, True, 4386, b'\x11\x22'),
            (2, False, 4386, b'\x22\x11'),

            (2, True, 258, b'\x01\x02'),
            (2, False, 258, b'\x02\x01'),

            (2, True, -258, b'\xFE\xFE'),
            (2, False, -258, b'\xFE\xFE'),
        ],
    )
    def test_4__byteorder(self, length, big_endian, value, expected_raw):
        victim = BytesCodec_SInt(length, big_endian=big_endian)
        Lambda(victim.encode_and_validate, value).check_expected__assert(expected_raw)
        Lambda(victim.decode_and_validate, expected_raw).check_expected__assert(value)


# ======================================================================================================================
CODEC_CLS__FLOAT = {
    2: BytesCodec_Float16_IEEE754,
    4: BytesCodec_Float32_IEEE754,
    8: BytesCodec_Float64_IEEE754,
}
class Test3_FloatIEEE754:
    """
    Отдельная параметризация для BytesCodec_Float_IEEE754 (binary16 / binary32 / binary64).
    Эталонные значения — из struct.pack, проверены независимо.
    """
    @pytest.mark.parametrize(
        argnames="length, _EXPECTED",
        argvalues=[
            (1, Exc__ParamsInit),
            (3, Exc__ParamsInit),
            (5, Exc__ParamsInit),
            (16, Exc__ParamsInit),
            (0, Exc__ParamsInit),
            (-1, Exc__ParamsInit),
        ],
    )
    def test_0__init(self, length, _EXPECTED):
        Lambda(BytesCodec_Float16_IEEE754, length=length).check_expected__assert(_EXPECTED)

    # ------------------------------------------------------------------------------------------------------------------
    @pytest.mark.parametrize(
        argnames="length, value, expected_hex",
        argvalues=[
            # binary16 (half precision) ----------------------------------------
            (2, 0.0,          "0000"),
            (2, -0.0,         "8000"),
            (2, 1.0,          "3C00"),
            (2, -1.0,         "BC00"),
            (2, 0.5,          "3800"),
            (2, 65504.0,      "7BFF"),    # max finite binary16
            (2, 0.00006103515625, "0400"),  # min normal binary16 = 2^-14
            # binary32 (single precision) --------------------------------------
            (4, 0.0,          "00000000"),
            (4, 1.0,          "3F800000"),
            (4, -1.0,         "BF800000"),
            (4, 0.5,          "3F000000"),
            (4, 3.1415927,    "40490FDB"),
            # binary64 (double precision) --------------------------------------
            (8, 0.0,          "0000000000000000"),
            (8, 1.0,          "3FF0000000000000"),
            (8, -1.0,         "BFF0000000000000"),
            (8, 3.141592653589793, "400921FB54442D18"),

            # BINARY16 (half) — только представимые точно ----------------------
            (2, 0.0, "0000"),
            (2, -0.0, "8000"),
            (2, 0.25, "3400"),
            (2, -0.25, "b400"),
            (2, 0.5, "3800"),
            (2, -0.5, "B800"),
            (2, 1.0, "3C00"),
            (2, -1.0, "BC00"),

            (2, 2.0, "4000"),
            (2, 3.0, "4200"),
            (2, 4.0, "4400"),
            (2, 5.0, "4500"),
            (2, 8.0, "4800"),
            (2, 16.0, "4C00"),
            (2, 32.0, "5000"),
            (2, 1024.0, "6400"),
            (2, 65504.0, "7BFF"),  # max finite binary16
            (2, 0.00006103515625, "0400"),  # min normal = 2^-14

            # BINARY32 (single) ------------------------------------------------
            (4, 0.0, "00000000"),
            (4, -0.0, "80000000"),
            (4, 1.0, "3F800000"),
            (4, -1.0, "BF800000"),
            (4, 0.5, "3F000000"),
            (4, 2.0, "40000000"),
            (4, 3.0, "40400000"),
            (4, 4.0, "40800000"),
            (4, 100.0, "42C80000"),
            (4, 1000.0, "447A0000"),

            # BINARY64 (double) ------------------------------------------------
            (8, 0.0, "0000000000000000"),
            (8, -0.0, "8000000000000000"),
            (8, 1.0, "3FF0000000000000"),
            (8, -1.0, "BFF0000000000000"),
            (8, 0.5, "3FE0000000000000"),
            (8, 2.0, "4000000000000000"),
            (8, 3.0, "4008000000000000"),
            (8, 100.0, "4059000000000000"),
            (8, 3.141592653589793, "400921FB54442D18"),

        ],
    )
    def test_1__encode1_known(self, length, value, expected_hex):
        victim = CODEC_CLS__FLOAT[length]()
        Lambda(victim.encode_and_validate, value).check_expected__assert(bytes.fromhex(expected_hex))

    @pytest.mark.parametrize(
        argnames="length, value, _EXPECTED",
        argvalues=[
            (2, "abc", Exc__DataValidate),
            (2, None, Exc__DataValidate),
            (4, "abc", Exc__DataValidate),
            (4, None, Exc__DataValidate),
            (8, "abc", Exc__DataValidate),
            (8, None, Exc__DataValidate),
        ],
    )
    def test_1__encode2_invalid(self, length, value, _EXPECTED):
        victim = CODEC_CLS__FLOAT[length]()
        Lambda(victim.encode_and_validate, value).check_expected__assert(_EXPECTED)

    @pytest.mark.parametrize(
        argnames="length, value, expected_hex",
        argvalues=[
            # (4, 3.1415927,    "40490FDB"),
            # [actual_value=3.1415927410125732/_EXPECTED=3.1415927]
            # Причина: 3.1415927 в binary32 не представим точно. При decode получаем 3.1415927410125732, а не 3.1415927. Это не баг кодека — это природа float32.


            # BINARY16 (half) — только представимые точно ----------------------
            (2,  0.0,   "0000"),
            (2, -0.0,   "8000"),
            (2, 0.5,    "3800"),
            (2, -0.5,       "B800"),
            (2, 0.25, "3400"),
            (2, -0.25, "b400"),
            (2,  1.0,     "3C00"),
            (2, -1.0,     "BC00"),

            (2,  2.0,     "4000"),
            (2,  3.0,     "4200"),
            (2,  4.0,     "4400"),
            (2,  5.0,     "4500"),
            (2,  8.0,     "4800"),
            (2,  16.0,    "4C00"),
            (2, 32.0,     "5000"),
            (2, 1024.0,   "6400"),
            (2, 65504.0,  "7BFF"),      # max finite binary16
            (2, 0.00006103515625, "0400"),  # min normal = 2^-14

            # BINARY32 (single) ------------------------------------------------
            (4,  0.0,     "00000000"),
            (4, -0.0,     "80000000"),
            (4,  1.0,     "3F800000"),
            (4, -1.0,     "BF800000"),
            (4,  0.5,     "3F000000"),
            (4,  2.0,     "40000000"),
            (4,  3.0,     "40400000"),
            (4,  4.0,     "40800000"),
            (4, 100.0,    "42C80000"),
            (4, 1000.0,   "447A0000"),

            # BINARY64 (double) ------------------------------------------------
            (8,  0.0,     "0000000000000000"),
            (8, -0.0,     "8000000000000000"),
            (8,  1.0,     "3FF0000000000000"),
            (8, -1.0,     "BFF0000000000000"),
            (8,  0.5,     "3FE0000000000000"),
            (8,  2.0,     "4000000000000000"),
            (8,  3.0,     "4008000000000000"),
            (8, 100.0,    "4059000000000000"),
            (8, 3.141592653589793, "400921FB54442D18"),
        ],
    )
    def test_2__decode_known(self, length, value, expected_hex):
        victim = CODEC_CLS__FLOAT[length]()
        Lambda(victim.decode_and_validate, bytes.fromhex(expected_hex)).check_expected__assert(value)

    @pytest.mark.parametrize(
        argnames="length, value",
        argvalues=[
            (2, 0.0),
            (2, 1.0),
            (2, -1.0),
            (2, 100.5),
            (4, 3.1415927),
            (4, -123.456),
            (8, 3.141592653589793),
            (8, -1.234567890123),
        ],
    )
    # ------------------------------------------------------------------------------------------------------------------
    def test_3__roundtrip1_value(self, length, value):
        victim = CODEC_CLS__FLOAT[length]()
        raw = victim.encode_and_validate(value)
        # binary16/32 теряют точность — round-trip сравниваем с тем, что реально кодируется
        decoded = victim.decode_and_validate(raw)
        Lambda(victim.encode_and_validate, decoded).check_expected__assert(raw)

    @pytest.mark.parametrize(
        argnames="length, expected_hex",
        argvalues=[
            (2, "0000"),
            (2, "3C00"),
            (2, "BC00"),
            (2, "3800"),
            (4, "00000000"),
            (4, "3F800000"),
            (4, "BF800000"),
            (4, "3F000000"),
            (4, "40490FDB"),
            (8, "0000000000000000"),
            (8, "3FF0000000000000"),
            (8, "BFF0000000000000"),
            (8, "400921FB54442D18"),
        ],
    )
    def test_3__roundtrip2_hex(self, length, expected_hex):
        """
        Проверяем round-trip: decode(raw) -> encode -> raw.
        Точное значение float не сравниваем — binary16/32 теряют точность,
        а литерал 3.1415927 не представим в binary32 точно.
        """
        victim = CODEC_CLS__FLOAT[length]()
        raw = bytes.fromhex(expected_hex)
        decoded = victim.decode_and_validate(raw)
        Lambda(victim.encode_and_validate, decoded).check_expected__assert(raw)

    # ------------------------------------------------------------------------------------------------------------------
    @pytest.mark.parametrize(
        argnames="length, big_endian, value, expected_hex",
        argvalues=[
            (2, True,  1.0, "3C00"),
            (2, False, 1.0, "003C"),
            (4, True,  1.0, "3F800000"),
            (4, False, 1.0, "0000803F"),
            (8, True,  1.0, "3FF0000000000000"),
            (8, False, 1.0, "000000000000F03F"),
        ],
    )
    def test_5__byteorder(self, length, big_endian, value, expected_hex):
        victim = CODEC_CLS__FLOAT[length](big_endian=big_endian)
        Lambda(victim.encode_and_validate, value).check_expected__assert(bytes.fromhex(expected_hex))
        Lambda(victim.decode_and_validate, bytes.fromhex(expected_hex)).check_expected__assert(value)

    @pytest.mark.parametrize(
        argnames="length, value",
        argvalues=[
            (2, float('inf')),
            (2, float('-inf')),
            (2, float('nan')),
            (4, float('inf')),
            (8, float('nan')),
        ],
    )
    def test_6__special_floats(self, length, value):
        """
        NaN/Inf struct кодирует. Круговая проверка: encode даёт валидные байты,
        decode возвращает *что-то* соответствующей категории.
        """
        import math
        victim = CODEC_CLS__FLOAT[length]()
        raw = victim.encode_and_validate(value)
        assert len(raw) == length
        decoded = victim.decode_and_validate(raw)
        if math.isnan(value):
            assert math.isnan(decoded)
        else:
            assert decoded == value


# ======================================================================================================================
