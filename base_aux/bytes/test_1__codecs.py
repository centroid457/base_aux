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
        CodecBytes_Str,
        CodecBytes_NumRaw,
        CodecBytes_NumFloat_Int1Frac1,
    ]

    @pytest.mark.parametrize(
        argnames="kwargs, _EXPECTED",
        argvalues=[
            # BLANK ------------------------------------------
            (dict(), None),

            # COUNT ------------------------------------------
            (dict(count=None), None),
            (dict(count=-1), Exc__WrongUsage),
            (dict(count=0), Exc__WrongUsage),
            (dict(count=1.1), Exc__WrongUsage),
            (dict(count=1), [None, None, None, None, Exc__WrongUsage, ]),
            (dict(count=2), [None, None, None, None, None, ]),

            # SCALE ------------------------------------------
            (dict(scale=None), None),
            (dict(scale=-1), Exc__WrongUsage),
            (dict(scale=0), Exc__WrongUsage),
            (dict(scale=1.1), [None, Exc__WrongUsage, Exc__WrongUsage, Exc__WrongUsage, Exc__WrongUsage, ]),
            (dict(scale=1), None),
            (dict(scale=2), [None, Exc__WrongUsage, Exc__WrongUsage, Exc__WrongUsage, Exc__WrongUsage, ]),

            # BYTEORDER ------------------------------------------
            (dict(big_endian=None), None),
            (dict(big_endian=True), None),
            (dict(big_endian=False), None),

            # SPECIAL ------------------------------------------
            (dict(WRONG=1), TypeError),

            (dict(ljust=None), [TypeError, TypeError, None, TypeError, TypeError]),
            (dict(ljust=True), [TypeError, TypeError, None, TypeError, TypeError]),
            (dict(ljust=False), [TypeError, TypeError, None, TypeError, TypeError]),
            (dict(ljust=1), [TypeError, TypeError, None, TypeError, TypeError]),
            (dict(ljust=10), [TypeError, TypeError, None, TypeError, TypeError]),
            (dict(ljust=-10), [TypeError, TypeError, None, TypeError, TypeError]),
            (dict(ljust="123"), [TypeError, TypeError, None, TypeError, TypeError]),

            (dict(blank_byte=None), [TypeError, TypeError, None, TypeError, TypeError]),
            (dict(blank_byte=1), [TypeError, TypeError, None, TypeError, TypeError]),
            (dict(blank_byte=b'\x01'), [TypeError, TypeError, None, TypeError, TypeError]),
            (dict(blank_byte=b'\x01\x02'), [TypeError, TypeError, Exc__WrongUsage, TypeError, TypeError]),
            (dict(blank_byte=b'10'), [TypeError, TypeError, Exc__WrongUsage, TypeError, TypeError]),
        ],
    )
    def test_0__init(self, kwargs, _EXPECTED):
        if not isinstance(_EXPECTED, (list, tuple)):
            _EXPECTED = [_EXPECTED, ] * len(self.order_cls)

        for victim, _expected in zip(self.order_cls, _EXPECTED):
            Lambda(victim, **kwargs).check_expected__assert(_expected if _expected else Base_CodecBytes)


# ======================================================================================================================
class Test1_CodecBytes_Bool:
    codec = CodecBytes_Bool

    @pytest.mark.parametrize(
        argnames="kwargs, source, _EXPECTED",   # [_decode_strict, decode_and_validate]
        argvalues=[
            # SOURCE TYPES -----------------
            # byterepresented
            (dict(), b'', [False, Exc__Overflow]),

            (dict(), b'\x00', [False, False]),
            (dict(), [0, ], [False, False]),
            (dict(), bytearray([0, ]), [False, False]),

            (dict(), b'\x01', [True, True]),
            (dict(), [1, ], [True, True]),
            (dict(), bytearray([1, ]), [True, True]),

            # NOT bytes
            (dict(), None, [Exc__WrongUsage, Exc__WrongUsage]),

            (dict(), False, [Exc__WrongUsage, Exc__WrongUsage]),
            (dict(), 0, [Exc__WrongUsage, Exc__WrongUsage]),
            (dict(), "0", [Exc__WrongUsage, Exc__WrongUsage]),

            (dict(), True, [Exc__WrongUsage, Exc__WrongUsage]),
            (dict(), 1, [Exc__WrongUsage, Exc__WrongUsage]),
            (dict(), "1", [Exc__WrongUsage, Exc__WrongUsage]),

            # VALUES -----------------
            (dict(), b'\x00', [False, False]),
            (dict(), b'\x01', [True, True]),
            (dict(), b'\xFF', [True, True]),

            # COUNT -----------------
            (dict(count=2), b'\x00', [False, Exc__Overflow]),
            (dict(count=2), b'\x01', [True, Exc__Overflow]),
            (dict(count=2), b'\xFF', [True, Exc__Overflow]),

            (dict(count=2), b'\x00\x00', [False, False]),
            (dict(count=2), b'\x01\x00', [True, True]),
            (dict(count=2), b'\xFF\xFF', [True, True]),
        ],
    )
    def test_1__decode(self, kwargs, source, _EXPECTED):
        victim = self.codec(**kwargs)
        Lambda(victim._decode_strict, source).check_expected__assert(_EXPECTED[0])
        Lambda(victim.decode_and_validate, source).check_expected__assert(_EXPECTED[1])

    @pytest.mark.parametrize(
        argnames="kwargs, source, _EXPECTED",   # [_encode_strict, encode_any_and_validate]
        argvalues=[
            # SOURCE TYPES -----------------
            # byterepresented
            (dict(), b'', [Exc__WrongUsage, Exc__Overflow]),

            (dict(), b'\x00', [Exc__WrongUsage, b'\x00']),
            (dict(), [0, ], [Exc__WrongUsage, b'\x00']),
            (dict(), bytearray([0, ]), [Exc__WrongUsage, b'\x00']),

            (dict(), b'\x01', [Exc__WrongUsage, b'\x01']),
            (dict(), [1, ], [Exc__WrongUsage, b'\x01']),
            (dict(), bytearray([1, ]), [Exc__WrongUsage, b'\x01']),

            # NOT bytes
            (dict(), None, [b'\x00', b'\x00']),

            (dict(), False, [b'\x00', b'\x00']),
            (dict(), 0, [b'\x00', b'\x00']),
            (dict(), "0", [b'\x01', b'\x01']),  # CAREFUL!

            (dict(), True, [b'\x01', b'\x01']),
            (dict(), 1, [b'\x01', b'\x01']),
            (dict(), "1", [b'\x01', b'\x01']),

            # VALUES -----------------
            (dict(), False, [b'\x00', b'\x00']),
            (dict(), True, [b'\x01', b'\x01']),
            (dict(), 'hello', [b'\x01', b'\x01']),

            # COUNT -----------------
            (dict(count=2), False, [b'\x00\x00', b'\x00\x00']),
            (dict(count=2), True, [b'\x00\x01', b'\x00\x01']),
            (dict(count=2), 'hello', [b'\x00\x01', b'\x00\x01']),
        ],
    )
    def test_2__encode(self, kwargs, source, _EXPECTED):
        victim = self.codec(**kwargs)
        Lambda(victim._encode_strict, source).check_expected__assert(_EXPECTED[0])
        Lambda(victim.encode_any_and_validate, source).check_expected__assert(_EXPECTED[1])


# ======================================================================================================================
