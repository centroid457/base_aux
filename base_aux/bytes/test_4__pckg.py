import pytest
import json

from base_aux.base_lambdas.m1_lambda import *
from base_aux.base_values.m3_exceptions import *

from base_aux.bytes.m0_checksum import *
from base_aux.bytes.m4_pckg import *


# ======================================================================================================================
LAYOUT_EXAMPLE__TYPES = BytePackageLayout("example__types", cs_func=crc8__smbus, fields=[
    ByteFieldSpec_RawStart("rawstart", 0, BytesCodec_Raw(), [0xF1, ]),

    ByteFieldSpec_Payload("raw", 1, BytesCodec_Raw()),
    ByteFieldSpec_Payload("fill", 2, BytesCodec_RawFill(2)),
    ByteFieldSpec_Payload("bool", 4, BytesCodec_Bool()),
    ByteFieldSpec_Payload("int", 5, BytesCodec_UInt()),
    ByteFieldSpec_Payload("float_255f99", 6, BytesCodec_Float_255F99()),
    ByteFieldSpec_Payload("ascii", 8, BytesCodec_AsciiPrintable()),

    ByteFieldSpec_CS("checksum", 9, BytesCodec_UInt()),
    ByteFieldSpec_RawStop("rawstop", 10, BytesCodec_Raw(), [0xF2, ])
])

LAYOUT_EXAMPLE__DICT = dict(
    rawstart= b'\xF1',
    raw=b'\x00',
    fill=b'\x00\x00',
    bool=False,
    int=0,
    float_255f99=0.0,
    ascii="",
    checksum=0,
    rawstop=b'\xF2',
)


# ======================================================================================================================
def test_1__pckg():
    victim = BytePackage(LAYOUT_EXAMPLE__TYPES)
    print(victim.to_hex())
    assert victim.to_hex() == "F1:00:00:00:00:00:00:00:00:00:F2"

    # victim_dict = victim.to_dict()
    # print(json.dumps(victim_dict, indent=2))

    print(victim.to_dict())
    assert victim.to_dict() == LAYOUT_EXAMPLE__DICT

    assert victim["rawstart"] == b'\xF1'
    assert victim["raw"] == b'\x00'
    assert victim["fill"] == b'\x00\x00'
    assert victim["bool"] == False
    assert victim["int"] == 0
    assert victim["float_255f99"] == 0.0
    assert victim["ascii"] == ""
    assert victim["checksum"] == 0
    assert victim["rawstop"] == b'\xF2'

    # assert victim.rawstart == b'\xF1'
    # assert victim.raw == b'\x00'
    # assert victim.fill == b'\x00\x00'
    # assert victim.bool == False
    # assert victim.int == 0
    # assert victim.float_255f99 == 0.0
    # assert victim.ascii == ""
    # assert victim.checksum == 0
    # assert victim.rawstop == b'\xF2'

    victim["fill"] = b'\x01'
    print(victim.to_dict())
    print(victim.to_hex())
    print(victim.to_hex_escaped())
    assert victim["fill"] == b'\x01\x01'
    assert victim["checksum"] == 246

    victim["bool"] = True
    print(victim.to_dict())
    print(victim.to_hex())
    print(victim.to_hex_escaped())
    assert victim["bool"] == True

    victim["int"] = 2
    print(victim.to_dict())
    print(victim.to_hex())
    print(victim.to_hex_escaped())
    assert victim["int"] == 2

    with pytest.raises(Exc__DataValidate):
        victim["int"] = 256


# ======================================================================================================================
