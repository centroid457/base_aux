import pytest
from base_aux.bytes.m1_codecs import *
from base_aux.base_lambdas.m1_lambda import *
from base_aux.base_values.m3_exceptions import *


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
    order_cls = [
        Base_CodecBytes,    # same as CodecBytes_NumInt
        CodecBytes_Bool,
        CodecBytes_NumRaw,

        CodecBytes_NumFloat_255F99,
        CodecBytes_AsciiPrintable,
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
            (dict(length=1), [None, None, None, Exc__ParamsInit, None, ]),
            (dict(length=2), None),

            # SCALE ------------------------------------------
            (dict(scale=None), None),
            (dict(scale=-1), Exc__ParamsInit),
            (dict(scale=0), Exc__ParamsInit),
            (dict(scale=1.1), [None, Exc__ParamsInit, Exc__ParamsInit, Exc__ParamsInit, Exc__ParamsInit, ]),
            (dict(scale=1), None),
            (dict(scale=2), [None, Exc__ParamsInit, Exc__ParamsInit, Exc__ParamsInit, Exc__ParamsInit, ]),

            # BYTEORDER ------------------------------------------
            (dict(big_endian=None), None),
            (dict(big_endian=True), None),
            (dict(big_endian=False), None),

            # SPECIAL ------------------------------------------
            (dict(WRONG=1), TypeError),

            (dict(ljust=None), [TypeError, TypeError, TypeError, TypeError, None]),
            (dict(ljust=True), [TypeError, TypeError, TypeError, TypeError, None]),
            (dict(ljust=False), [TypeError, TypeError, TypeError, TypeError, None]),
            (dict(ljust=1), [TypeError, TypeError, TypeError, TypeError, None]),
            (dict(ljust=10), [TypeError, TypeError, TypeError, TypeError, None]),
            (dict(ljust=-10), [TypeError, TypeError, TypeError, TypeError, None]),
            (dict(ljust="123"), [TypeError, TypeError, TypeError, TypeError, None]),

            (dict(blank_byte=None), [TypeError, TypeError, TypeError, TypeError, None]),
            (dict(blank_byte=1), [TypeError, TypeError, TypeError, TypeError, None]),
            (dict(blank_byte=b'\x01'), [TypeError, TypeError, TypeError, TypeError, None]),
            (dict(blank_byte=b'\x01\x02'), [TypeError, TypeError, TypeError, TypeError, Exc__ParamsInit]),
            (dict(blank_byte=b'10'), [TypeError, TypeError, TypeError, TypeError, Exc__ParamsInit]),
        ],
    )
    def test_0__init(self, kwargs, _EXPECTED):
        if not isinstance(_EXPECTED, (list, tuple)):
            _EXPECTED = [_EXPECTED, ] * len(self.order_cls)

        for victim, _expected in zip(self.order_cls, _EXPECTED):
            Lambda(victim, **kwargs).check_expected__assert(_expected if _expected else Base_CodecBytes)


# ======================================================================================================================
class Test1_Codecs:
    codecs = {
        CodecBytes_Bool: True,
        CodecBytes_NumRaw: True,    # same as CodecBytes_NumInt
        CodecBytes_NumFloat_255F99: True,
        CodecBytes_AsciiPrintable: True,
    }

    @pytest.mark.parametrize(
        argnames="kwargs, source, _EXPECTED",   # [_decode_strict, decode_and_validate]
        argvalues=[
            # SOURCE TYPES-1=BYTEREPRESENTED ===============================
            (dict(), b'', [
                [False, Exc__BytesLength],
                [0, Exc__BytesLength],
                Exc__BytesLength,
                ['', Exc__BytesLength],
            ]),

            (dict(), b'\x00', [
                False,
                0,
                Exc__BytesLength,
                '',
            ]),
            (dict(), [0, ], [
                False,
                0,
                Exc__BytesLength,
                '',
            ]),
            (dict(), bytearray([0, ]), [
                False,
                0,
                Exc__BytesLength,
                '',
            ]),

            (dict(), b'\x01', [
                True,
                1,
                Exc__BytesLength,
                Exc__DataValidate,
            ]),
            (dict(), [1, ], [
                True,
                1,
                Exc__BytesLength,
                Exc__DataValidate,
            ]),
            (dict(), bytearray([1, ]), [
                True,
                1,
                Exc__BytesLength,
                Exc__DataValidate,
            ]),

            (dict(), b'\x5A', [
                True,
                90,
                Exc__BytesLength,
                "Z",
            ]),

            (dict(), b'\xFF', [
                True,
                255,
                Exc__BytesLength,
                Exc__DataValidate,
            ]),

            # SOURCE TYPES-2=NOT BYTES -----------------
            (dict(), -1, Exc__BytesRepresented),

            (dict(), None, Exc__BytesRepresented),
            (dict(), False, Exc__BytesRepresented),
            (dict(), 0, Exc__BytesRepresented),
            (dict(), "0", Exc__BytesRepresented),

            (dict(), True, Exc__BytesRepresented),
            (dict(), 1, Exc__BytesRepresented),
            (dict(), "1", Exc__BytesRepresented),

            (dict(), 90, Exc__BytesRepresented),
            (dict(), 255, Exc__BytesRepresented),
            (dict(), 256, Exc__BytesRepresented),

            # COUNT simple-1=BYTES ===============================
            (dict(length=2), b'\x00', [
                [False, Exc__BytesLength],
                [0, Exc__BytesLength],
                Exc__BytesLength,
                ["", Exc__BytesLength],
            ]),
            (dict(length=2), b'\x01', [
                [True, Exc__BytesLength],
                [1, Exc__BytesLength],
                Exc__BytesLength,
                [Exc__DataValidate, Exc__BytesLength],
            ]),
            (dict(length=2), b'\x5A', [
                [True, Exc__BytesLength],
                [90, Exc__BytesLength],
                Exc__BytesLength,
                ["Z", Exc__BytesLength],
            ]),
            (dict(length=2), b'\xFF', [
                [True, Exc__BytesLength],
                [255, Exc__BytesLength],
                Exc__BytesLength,
                [Exc__DataValidate, Exc__BytesLength],
            ]),

            (dict(length=2), b'\x00\x00', [
                False,
                0,
                0.0,
                '',
            ]),
            (dict(length=2), b'\x00\x01', [
                True,
                1,
                0.01,
                Exc__DataValidate,
            ]),
            (dict(length=2), b'\x01\x00', [
                True,
                256,
                1.00,
                Exc__DataValidate,
            ]),
            (dict(length=2), b'\x5A\x00', [
                True,
                23040,
                90.00,
                "Z",
            ]),
            (dict(length=2), b'\x00\x5A', [
                True,
                90,
                0.90,
                "Z",
            ]),
            (dict(length=2), b'\xFF\xFF', [
                True,
                65535,
                Exc__DataValidate,
                Exc__DataValidate,
            ]),
            (dict(length=2), b'\xFF\x63', [
                True,
                65379,
                255.99,
                Exc__DataValidate,
            ]),

            # COUNT simple-2=NOT BYTES -----------------
            (dict(length=2), False, Exc__BytesRepresented),
            (dict(length=2), True, Exc__BytesRepresented),
            (dict(length=2), 'hello', Exc__BytesRepresented),
        ],
    )
    def test_1__decode(self, kwargs, source, _EXPECTED):
        for index, (codec, test) in enumerate(self.codecs.items()):
            # SKIPS ------
            if not test:
                continue

            # PREP EXPECTED ------
            if not isinstance(_EXPECTED, (list, tuple)):
                _EXPECTED = [_EXPECTED, ] * len(self.codecs)

            _expected_for_codec = _EXPECTED[index]
            if not isinstance(_expected_for_codec, (list, tuple)):
                _expected_for_codec = [_expected_for_codec, ] * 2

            # TEST ------
            victim = codec(**kwargs)
            Lambda(victim._decode_strict, source).check_expected__assert(_expected_for_codec[0])
            Lambda(victim.decode_and_validate, source).check_expected__assert(_expected_for_codec[1])

    # ------------------------------------------------------------------------------------------------------------------
    @pytest.mark.parametrize(
        argnames="kwargs, source, _EXPECTED",   # [_encode_strict, encode_and_validate]
        argvalues=[
            # SOURCE TYPES-1=BYTEREPRESENTED ===============================
            (dict(), b'', [Exc__BytesRepresented, Exc__BytesLength]),

            (dict(), b'\x00', [Exc__BytesRepresented, b'\x00']),
            (dict(), [0, ], [Exc__BytesRepresented, b'\x00']),
            (dict(), bytearray([0, ]), [Exc__BytesRepresented, b'\x00']),

            (dict(), b'\x01', [Exc__BytesRepresented, b'\x01']),
            (dict(), [1, ], [Exc__BytesRepresented, b'\x01']),
            (dict(), bytearray([1, ]), [Exc__BytesRepresented, b'\x01']),

            (dict(), b'\xFF', [Exc__BytesRepresented, b'\xFF']),  # ALWAYS return as passed!!!

            # SOURCE TYPES-2=NOT BYTES -----------------
            (dict(), -1, b'\x01'),  # CAREFUL!

            (dict(), None, b'\x00'),
            (dict(), False, b'\x00'),
            (dict(), 0, b'\x00'),
            (dict(), "0", b'\x01'),  # CAREFUL!

            (dict(), True, b'\x01'),
            (dict(), 1, b'\x01'),
            (dict(), "1", b'\x01'),

            (dict(), 255, b'\x01'),
            (dict(), 256, b'\x01'),

            # COUNT simple-1=BYTES ===============================
            (dict(length=2), b'\x00', [Exc__BytesRepresented, Exc__BytesLength]),
            (dict(length=2), b'\x01', [Exc__BytesRepresented, Exc__BytesLength]),
            (dict(length=2), b'\xFF', [Exc__BytesRepresented, Exc__BytesLength]),

            (dict(length=2), b'\x00\x00', [Exc__BytesRepresented, b'\x00\x00']),
            (dict(length=2), b'\x01\x00', [Exc__BytesRepresented, b'\x01\x00']),
            (dict(length=2), b'\xFF\xFF', [Exc__BytesRepresented, b'\xFF\xFF']),

            # COUNT simple-2=NOT BYTES -----------------
            (dict(length=2), False, b'\x00\x00'),
            (dict(length=2), True, b'\x00\x01'),
            (dict(length=2), 'hello', b'\x00\x01'),
        ],
    )
    def test_2__encode(self, kwargs, source, _EXPECTED):
        if not isinstance(_EXPECTED, (list, tuple)):
            _EXPECTED = [_EXPECTED, ] * 2

        victim = self.codec(**kwargs)
        Lambda(victim._encode_strict, source).check_expected__assert(_EXPECTED[0])
        Lambda(victim.encode_and_validate, source).check_expected__assert(_EXPECTED[1])


# ======================================================================================================================
