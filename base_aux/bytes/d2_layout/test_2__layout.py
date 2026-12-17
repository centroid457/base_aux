import struct

import pytest

from base_aux.bytes.d2_layout.m1_field import ByteField
from base_aux.bytes.d2_layout.m2_layout import BytePkgLayout
from base_aux.bytes.m2_checksum import sum8__modulo256
from base_aux.base_lambdas.m1_lambda import Lambda


# ======================================================================================================================
class Test0_BytePkgLayout():
    # ------------------------------------------------------------------------------------------------------------------
    @pytest.mark.parametrize("fields, exception", [
        # ok
        ([ByteField("n1", "B")], None),
        ([ByteField("n1", "B"), ByteField("n2", "B")], None),
        ([ByteField("n1", "2s"), ByteField("n2", "I")], None),

        # raises: empty
        ([], Exception),

        # raises: duplicate names
        ([ByteField("n1", "B"), ByteField("n1", "B")], Exception),

        # raises: two checksums
        ([
            ByteField("n1", "B"),
            ByteField("cs1", "B", cs_func=sum8__modulo256),
            ByteField("cs2", "B", cs_func=sum8__modulo256),
        ], Exception),
    ])
    def test00__init__fields(self, fields, exception):
        Lambda(BytePkgLayout, fields).check_expected__assert(
            BytePkgLayout if exception is None else exception
        )

    # ------------------------------------------------------------------------------------------------------------------
    @pytest.mark.parametrize("fields, exception", [
        # one CRC (auto cs_skip=True) — ok
        ([
            ByteField("n1", "B"),
            ByteField("cs", "B", cs_func=sum8__modulo256),
        ], None),

        # one CRC + one explicit cs_skip=True (non-CRC) — ok
        ([
            ByteField("n1", "B"),
            ByteField("skip", "B", cs_skip=True),
            ByteField("cs", "B", cs_func=sum8__modulo256),
        ], None),

        # no CRC, no cs_skip — ok
        ([ByteField("n1", "B"), ByteField("n2", "B")], None),

        # no CRC, one cs_skip=True — ok
        ([ByteField("n1", "B"), ByteField("skip", "B", cs_skip=True)], None),
    ])
    def test01__init__cs_skip_ok(self, fields, exception):
        Lambda(BytePkgLayout, fields).check_expected__assert(
            BytePkgLayout if exception is None else exception
        )

    # ------------------------------------------------------------------------------------------------------------------
    @pytest.mark.parametrize("fields, defaults, exception", [
        # ok
        ([ByteField("n1", "B")], None, None),
        ([ByteField("n1", "B")], b"\x00", None),
        ([ByteField("n1", "B")], b"\x05", None),
        ([ByteField("n1", "B"), ByteField("n2", "B")], b"\x01\x02", None),
        ([ByteField("n1", "2s"), ByteField("n2", "I")], b"ab\x00\x00\x00\x01", None),

        # raises: wrong type
        ([ByteField("n1", "B")], 1, Exception),
        ([ByteField("n1", "B")], "00", Exception),
        ([ByteField("n1", "B")], bytearray(b"\x00"), None),     # bytearray — ok

        # raises: wrong length
        ([ByteField("n1", "B")], b"", Exception),
        ([ByteField("n1", "B")], b"\x00\x00", Exception),
        ([ByteField("n1", "B"), ByteField("n2", "B")], b"\x00", Exception),
        ([ByteField("n1", "B"), ByteField("n2", "B")], b"\x00\x00\x00", Exception),
    ])
    def test02__init__default_by_bytes(self, fields, defaults, exception):
        Lambda(BytePkgLayout, fields, defaults).check_expected__assert(
            BytePkgLayout if exception is None else exception
        )

    def test03__init__default_by_bytes__sets_defaults(self):
        obj = BytePkgLayout(
            [ByteField("n1", "B"), ByteField("n2", ">H")],
            b"\x05\x01\x02",
        )
        assert obj.get_field__by_name("n1").default_decoded == 5
        assert obj.get_field__by_name("n2").default_decoded == 0x0102

    # ------------------------------------------------------------------------------------------------------------------
    @pytest.mark.parametrize("fields, expected", [
        ([ByteField("n1", "B")], 1),
        ([ByteField("n1", "B"), ByteField("n2", "B")], 2),
        ([ByteField("n1", "2s"), ByteField("n2", "I")], 6),
        ([ByteField("n1", ">H"), ByteField("n2", "<H")], 4),
        ([ByteField("n1", "B"), ByteField("cs", "B", cs_func=sum8__modulo256)], 2),
        ([ByteField("n1", "B"), ByteField("cs", ">H", cs_func=sum8__modulo256)], 3),
    ])
    def test10__length(self, fields, expected):
        obj = BytePkgLayout(fields)
        assert obj.length == expected

    # ------------------------------------------------------------------------------------------------------------------
    @pytest.mark.parametrize("fields, expected", [
        ([ByteField("n1", "B")], ["n1"]),
        ([ByteField("n1", "B"), ByteField("n2", "B")], ["n1", "n2"]),
        ([ByteField("n1", "2s"), ByteField("n2", "I")], ["n1", "n2"]),
    ])
    def test11__fieldnames(self, fields, expected):
        obj = BytePkgLayout(fields)
        assert obj.fieldnames == expected

    # ------------------------------------------------------------------------------------------------------------------
    @pytest.mark.parametrize("fields, source, expected", [
        ([ByteField("n1", "B")], b"\x00", True),
        ([ByteField("n1", "B")], b"\x00\x00", False),
        ([ByteField("n1", "B")], b"", False),
        ([ByteField("n1", "B"), ByteField("n2", "B")], b"\x00\x00", True),
        ([ByteField("n1", "B"), ByteField("n2", "B")], b"\x00", False),
    ])
    def test12__validate_pkg_len(self, fields, source, expected):
        obj = BytePkgLayout(fields)
        assert obj.validate_pkg_len(source) is expected

    def test13__validate_pkg_len__raised(self):
        obj = BytePkgLayout([ByteField("n1", "B")])
        Lambda(obj.validate_pkg_len, b"\x00\x00", True).check_expected__assert(Exception)

    # ------------------------------------------------------------------------------------------------------------------
    def test20__get_field__by_name__ok(self):
        f1 = ByteField("n1", "B")
        f2 = ByteField("n2", ">H")
        obj = BytePkgLayout([f1, f2])
        assert obj.get_field__by_name("n1") is f1
        assert obj.get_field__by_name("n2") is f2

    def test21__get_field__by_name__raises(self):
        obj = BytePkgLayout([ByteField("n1", "B")])
        Lambda(obj.get_field__by_name, "n111").check_expected__assert(Exception)

    # ------------------------------------------------------------------------------------------------------------------
    def test22__get__field_cs__none(self):
        obj = BytePkgLayout([ByteField("n1", "B"), ByteField("n2", "B")])
        assert obj.get__field_cs() is None

    def test23__get__field_cs__found(self):
        cs = ByteField("cs", "B", cs_func=sum8__modulo256)
        obj = BytePkgLayout([ByteField("n1", "B"), cs])
        assert obj.get__field_cs() is cs

    # ------------------------------------------------------------------------------------------------------------------
    @pytest.mark.parametrize("fields, values, expected", [
        # no CRC
        ([ByteField("n1", "B")], dict(), b"\x00"),
        ([ByteField("n1", "B")], dict(n1=1), b"\x01"),
        ([ByteField("n1", "B")], dict(n1=255), b"\xff"),

        ([ByteField("n1", "B"), ByteField("n2", "B")], dict(), b"\x00\x00"),
        ([ByteField("n1", "B"), ByteField("n2", "B")], dict(n1=1), b"\x01\x00"),
        ([ByteField("n1", "B"), ByteField("n2", "B")], dict(n2=2), b"\x00\x02"),
        ([ByteField("n1", "B"), ByteField("n2", "B")], dict(n1=1, n2=2), b"\x01\x02"),

        # endianness per-field
        ([ByteField("n1", ">H"), ByteField("n2", "<H")], dict(n1=0x0102, n2=0x0304), b"\x01\x02\x04\x03"),
        ([ByteField("n1", "<H")], dict(n1=0x0102), b"\x02\x01"),
        ([ByteField("n1", ">H")], dict(n1=0x0102), b"\x01\x02"),

        # bytes field
        ([ByteField("n1", "2s")], dict(), b"\x00\x00"),
        ([ByteField("n1", "2s")], dict(n1=b"ab"), b"ab"),

        # default from __init__
        ([ByteField("n1", "B", 5)], dict(), b"\x05"),
        ([ByteField("n1", "B", 5)], dict(n1=7), b"\x07"),

        # raises: unknown name
        ([ByteField("n1", "B")], dict(n111=1), Exception),

        # raises: bad value
        ([ByteField("n1", "B")], dict(n1=1000), Exception),
    ])
    def test30__build__no_cs(self, fields, values, expected):
        obj = BytePkgLayout(fields)
        Lambda(obj.build, **values).check_expected__assert(expected)

    # ------------------------------------------------------------------------------------------------------------------
    @pytest.mark.parametrize("fields, values, expected", [
        # single-byte cs over single byte
        ([
             ByteField("n1", "B"),
             ByteField("cs", "B", cs_func=sum8__modulo256),
         ], dict(n1=1), b"\x01\x01"),
        ([
             ByteField("n1", "B"),
             ByteField("cs", "B", cs_func=sum8__modulo256),
         ], dict(n1=0), b"\x00\x00"),

        # cs over two bytes
        ([
             ByteField("n1", "B"),
             ByteField("n2", "B"),
             ByteField("cs", "B", cs_func=sum8__modulo256),
         ], dict(n1=1, n2=2), b"\x01\x02\x03"),
        ([
             ByteField("n1", "B"),
             ByteField("n2", "B"),
             ByteField("cs", "B", cs_func=sum8__modulo256),
         ], dict(n1=0x80, n2=0x80), b"\x80\x80\x00"),   # sum=256 & 0xFF = 0

        # cs skips explicit cs_skip field
        ([
             ByteField("n1", "B"),
             ByteField("skip", "B", cs_skip=True),
             ByteField("cs", "B", cs_func=sum8__modulo256),
         ], dict(n1=1, skip=100), b"\x01\x64\x01"),

        # cs field is not included in its own calculation
        ([
             ByteField("n1", "B"),
             ByteField("cs", "B", cs_func=sum8__modulo256),
         ], dict(n1=5, cs=99), b"\x05\x05"),               # cs=99 ignored, recalc=5

        # cs at the beginning
        ([
             ByteField("cs", "B", cs_func=sum8__modulo256),
             ByteField("n1", "B"),
         ], dict(n1=7), b"\x07\x07"),

        # cs as H (2 bytes)
        ([
             ByteField("n1", "B"),
             ByteField("cs", ">H", cs_func=sum8__modulo256),
         ], dict(n1=5), b"\x05\x00\x05"),
    ])
    def test31__build__with_cs(self, fields, values, expected):
        obj = BytePkgLayout(fields)
        assert obj.build(**values) == expected

    # ------------------------------------------------------------------------------------------------------------------
    def test32__build__cs_priority_ignored(self):
        # cs field may be anywhere, its value in kwargs is ignored
        obj = BytePkgLayout([
            ByteField("n1", "B"),
            ByteField("cs", "B", cs_func=sum8__modulo256),
            ByteField("n2", "B"),
        ])
        assert obj.build(n1=1, n2=2) == b"\x01\x03\x02"
        assert obj.build(n1=1, cs=99, n2=2) == b"\x01\x03\x02"

    # ------------------------------------------------------------------------------------------------------------------
    def test40__build_update(self):
        obj = BytePkgLayout([ByteField("n1", "B"), ByteField("n2", "B")])
        assert obj.build() == b"\x00\x00"
        assert obj.build(n1=1) == b"\x01\x00"
        assert obj.build(n2=2) == b"\x00\x02"

        assert obj.build_update() == b"\x00\x00"
        assert obj.build_update(n1=1) == b"\x01\x00"
        assert obj.build_update(n2=2) == b"\x01\x02"

        # defaults now reflect last update
        assert obj.get_field__by_name("n1").default_decoded == 1
        assert obj.get_field__by_name("n2").default_decoded == 2

    def test41__build_update__with_cs(self):
        obj = BytePkgLayout([
            ByteField("n1", "B"),
            ByteField("cs", "B", cs_func=sum8__modulo256),
        ])
        assert obj.build_update(n1=5) == b"\x05\x05"
        assert obj.get_field__by_name("n1").default_decoded == 5
        assert obj.get_field__by_name("cs").default_decoded == 5

        assert obj.build_update(n1=7) == b"\x07\x07"

    # ------------------------------------------------------------------------------------------------------------------
    @pytest.mark.parametrize("fields, source, expected", [
        ([ByteField("n1", "B")], b"\x00", dict(n1=0)),
        ([ByteField("n1", "B")], b"\x05", dict(n1=5)),
        ([ByteField("n1", "B"), ByteField("n2", "B")], b"\x01\x02", dict(n1=1, n2=2)),
        ([ByteField("n1", ">H")], b"\x01\x02", dict(n1=0x0102)),
        ([ByteField("n1", "<H")], b"\x02\x01", dict(n1=0x0102)),
        ([ByteField("n1", "2s")], b"ab", dict(n1=b"ab")),
    ])
    def test50__parse__to_dict(self, fields, source, expected):
        obj = BytePkgLayout(fields)
        assert obj.parse__to_dict(source) == expected

    @pytest.mark.parametrize("fields, source, expected", [
        ([ByteField("n1", "B")], b"\x05", (5,)),
        ([ByteField("n1", "B"), ByteField("n2", "B")], b"\x01\x02", (1, 2)),
        ([ByteField("n1", ">H")], b"\x01\x02", (0x0102,)),
    ])
    def test51__parse__to_tuple(self, fields, source, expected):
        obj = BytePkgLayout(fields)
        assert obj.parse__to_tuple(source) == expected

    def test52__parse__to_namedtuple(self):
        obj = BytePkgLayout([ByteField("n1", "B"), ByteField("n2", "B")])
        result = obj.parse__to_namedtuple(b"\x01\x02")
        assert result.n1 == 1
        assert result.n2 == 2

    @pytest.mark.parametrize("fields, source, exception", [
        ([ByteField("n1", "B")], b"", Exception),
        ([ByteField("n1", "B")], b"\x00\x00", Exception),
        ([ByteField("n1", "B"), ByteField("n2", "B")], b"\x00", Exception),
    ])
    def test53__parse__raises_len(self, fields, source, exception):
        obj = BytePkgLayout(fields)
        Lambda(obj.parse__to_dict, source).check_expected__assert(exception)

    # ------------------------------------------------------------------------------------------------------------------
    def test60__roundtrip__build_parse(self):
        fields = [
            ByteField("id", "B", 1),
            ByteField("start", "2s", b"\x55\x05"),
            ByteField("value", ">H", 0x0102),
            ByteField("cs", "B", cs_func=sum8__modulo256),
        ]
        obj = BytePkgLayout(fields)

        raw = obj.build()
        parsed = obj.parse__to_dict(raw)

        assert parsed["id"] == 1
        assert parsed["start"] == b"\x55\x05"
        assert parsed["value"] == 0x0102
        # cs = 1 + 0x55 + 0x05 + 0x01 + 0x02 = 0x5E
        assert parsed["cs"] == 0x5E

    def test61__roundtrip__default_by_bytes_then_build(self):
        fields = [
            ByteField("n1", "B"),
            ByteField("n2", "B"),
        ]
        obj = BytePkgLayout(fields, b"\x07\x08")
        assert obj.build() == b"\x07\x08"
        assert obj.build(n1=1) == b"\x01\x08"


# ======================================================================================================================
