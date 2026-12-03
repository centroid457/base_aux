import pytest

from base_aux.base_lambdas.m1_lambda import Lambda
from base_aux.base_values.m3_exceptions import Exc__WrongUsage

from base_aux.bytes.m1_checksum import sum8__xor44__atorch_dl24
from base_aux.bytes.m2_codecs import BytesCodec_Raw, BytesCodec_UInt, BytesCodec_Bool
from base_aux.bytes.m3_fieldspec import *
from base_aux.bytes.m4_layout import BytePackageLayout


# ======================================================================================================================
class LayoutExamples:
    MONITOR = BytePackageLayout("monitor", cs_func=sum8__xor44__atorch_dl24, fields=[
        ByteFieldSpec_RawStart("rawstart", 0, BytesCodec_Raw(2), [0xFF, 0x55]),

        ByteFieldSpec_Payload("msg_type", 2, BytesCodec_UInt(), 1),
        ByteFieldSpec_Payload("dev_type", 3, BytesCodec_UInt()),

        ByteFieldSpec_Payload("voltage", 4, BytesCodec_UInt(3)),
        ByteFieldSpec_Payload("current", 7, BytesCodec_UInt(3)),
        ByteFieldSpec_Payload("power", 10, BytesCodec_UInt(3)),
        ByteFieldSpec_Payload("power_counter", 13, BytesCodec_UInt(4)),
        ByteFieldSpec_Payload("price", 17, BytesCodec_UInt(3)),

        ByteFieldSpec_Payload("frequency", 20, BytesCodec_UInt(2)),
        ByteFieldSpec_Payload("pfactor", 22, BytesCodec_UInt(2)),
        ByteFieldSpec_Payload("temp", 24, BytesCodec_UInt(2)),

        ByteFieldSpec_Payload("time_h", 26, BytesCodec_UInt(2)),
        ByteFieldSpec_Payload("time_m", 28, BytesCodec_UInt()),
        ByteFieldSpec_Payload("time_s", 29, BytesCodec_UInt()),

        ByteFieldSpec_Payload("backlight", 30, BytesCodec_Bool()),
        ByteFieldSpec_Payload("unk", 31, BytesCodec_Raw(4)),

        ByteFieldSpec_CS("checksum", 35, BytesCodec_UInt()),
    ])
    CMD_REQUEST = BytePackageLayout("cmd_request", [
        ByteFieldSpec_RawStart("rawstart", 0, BytesCodec_Raw(2), [0xB1, 0xB2]),

        ByteFieldSpec_Payload("cmd", 2, BytesCodec_UInt()),
        ByteFieldSpec_Payload("value", 3, BytesCodec_UInt(2)),

        ByteFieldSpec_RawStop("rawstop", 5, BytesCodec_Raw(), [0xb6, ]),
    ])
    CMD_RESPONCE = BytePackageLayout("cmd_responce", [
        ByteFieldSpec_RawStart("rawstart", 0, BytesCodec_Raw(2), [0xCA, 0xCB]),

        ByteFieldSpec_Payload("value", 2, BytesCodec_UInt(3)),

        ByteFieldSpec_RawStop("rawstop", 5, BytesCodec_Raw(2), [0xCE, 0xCF]),
    ])


# ======================================================================================================================
class Test1__Layout:
    @pytest.mark.parametrize(
        argnames="layout, source, _EXPECTED",
        argvalues=[
            (LayoutExamples.MONITOR, dict(), b'\xff\x55\x01\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x45'),

            (LayoutExamples.CMD_REQUEST, dict(), b'\xb1\xb2\x00\x00\x00\xb6'),
            (LayoutExamples.CMD_REQUEST, dict(cmd=1), b'\xb1\xb2\x01\x00\x00\xb6'),
            (LayoutExamples.CMD_REQUEST, dict(value=255), b'\xb1\xb2\x00\x00\xFF\xb6'),
            (LayoutExamples.CMD_REQUEST, dict(cmd=255, value=255), b'\xb1\xb2\xFF\x00\xFF\xb6'),
            (LayoutExamples.CMD_REQUEST, dict(WRONG=255), Exc__WrongUsage),

            (LayoutExamples.CMD_RESPONCE, dict(), b'\xca\xcb\x00\x00\x00\xce\xcf'),
        ],
    )
    def test_1__build__part(self, layout, source, _EXPECTED):
        Lambda(layout.build, **source).check_expected__assert(_EXPECTED)

    @pytest.mark.parametrize(
        argnames="layout, vdict_cover, vdict_payload, vbytes",
        argvalues=[
            (LayoutExamples.CMD_REQUEST, dict(rawstart=b'\xB1\xB2', rawstop=b'\xb6'), dict(cmd=0, value=0), b'\xb1\xb2\x00\x00\x00\xb6'),
            (LayoutExamples.CMD_REQUEST, dict(rawstart=b'\xB1\xB2', rawstop=b'\xb6'), dict(cmd=255, value=0), b'\xb1\xb2\xFF\x00\x00\xb6'),
            (LayoutExamples.CMD_REQUEST, dict(rawstart=b'\xB1\xB2', rawstop=b'\xb6'), dict(cmd=0, value=255), b'\xb1\xb2\x00\x00\xFF\xb6'),
            (LayoutExamples.CMD_REQUEST, dict(rawstart=b'\xB1\xB2', rawstop=b'\xb6'), dict(cmd=255, value=255), b'\xb1\xb2\xFF\x00\xFF\xb6'),
        ],
    )
    def test_2__build_parse__full(self, layout, vdict_cover, vdict_payload, vbytes):
        Lambda(layout.build, **vdict_cover, **vdict_payload).check_expected__assert(vbytes)
        Lambda(layout.parse, vbytes).check_expected__assert(dict(**vdict_cover, **vdict_payload))
        Lambda(layout.parse, vbytes, payload_only=True).check_expected__assert(vdict_payload)


# ======================================================================================================================
