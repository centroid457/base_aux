import pytest

from base_aux.base_lambdas.m1_lambda import Lambda
from base_aux.bytes.m0_typing import *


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
