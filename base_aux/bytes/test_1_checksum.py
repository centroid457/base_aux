import pytest

from base_aux.bytes.m1_checksum import *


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
