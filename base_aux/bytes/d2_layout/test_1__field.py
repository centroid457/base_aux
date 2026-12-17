import struct

import pytest

from base_aux.bytes.d2_layout.m1_field import *
from base_aux.base_lambdas.m1_lambda import Lambda


# ======================================================================================================================
class Test0_ByteField():
    # FIXME: ref to my style
    # ------------------------------------------------------------------------------------------------------------------
    @pytest.mark.parametrize("name, fmt, exception", [
        # ok
        ("n1", "B", None),
        ("n1", ">B", None),
        ("n1", "<B", None),
        ("n1", "=B", None),
        ("n1", "@B", None),
        ("n1", "!B", None),
        ("n1", "2s", None),
        ("n1", "<2s", None),
        ("n1", "10s", None),
        ("n1", "s", None),
        ("n1", "I", None),
        ("n1", "f", None),
        ("n1", "d", None),

        # raises
        ("_n1", "B", Exception),      # cant use in namedtuple
        ("__n1", "B", Exception),
        ("n1", "", Exception),        # blank fmt
        ("n1", None, Exception),
    ])
    def test00__init__name_fmt(self, name, fmt, exception):
        Lambda(ByteField, name, fmt).check_expected__assert(
            ByteField if exception is None else exception
        )

    # ------------------------------------------------------------------------------------------------------------------
    @pytest.mark.parametrize("name, fmt, exception", [
        # counter only for s
        ("n1", "2s", None),
        ("n1", "10s", None),
        ("n1", ">2s", None),
        ("n1", "<2s", None),
        ("n1", "s", None),            # no counter — ok
        ("n1", "B", None),            # no counter — ok

        # raises: counter with non-s
        ("n1", "2B", Exception),
        ("n1", "3H", Exception),
        ("n1", "2I", Exception),
        ("n1", "4h", Exception),
        ("n1", "2f", Exception),
        ("n1", ">2B", Exception),
        ("n1", "<3H", Exception),
    ])
    def test01__init__counter_fmt(self, name, fmt, exception):
        Lambda(ByteField, name, fmt).check_expected__assert(
            ByteField if exception is None else exception
        )

    # ------------------------------------------------------------------------------------------------------------------
    @pytest.mark.parametrize("name, fmt, cs_skip, cs_func, exception", [
        # no cs
        ("n1", "B", None, None, None),
        ("n1", "B", False, None, None),
        ("n1", "B", True, None, None),      # cs_skip without cs_func — ok

        # cs_func, cs_skip=None => auto True
        ("n1", "B", None, lambda b: 0, None),
        ("n1", "B", True, lambda b: 0, None),

        # raises
        ("n1", "B", False, lambda b: 0, Exception),   # BOTH
    ])
    def test02__init__cs(self, name, fmt, cs_skip, cs_func, exception):
        Lambda(ByteField, name, fmt, None, cs_skip, cs_func).check_expected__assert(
            ByteField if exception is None else exception
        )

    def test03__init__cs_skip_auto(self):
        # cs_func given, cs_skip=None => cs_skip becomes True
        f = ByteField("n1", "B", cs_func=lambda b: 0)
        assert f.cs_skip is True
        assert f.is_checksum is True

    def test04__init__cs_skip_explicit(self):
        # cs_skip=True + cs_func => ok
        f = ByteField("n1", "B", cs_skip=True, cs_func=lambda b: 0)
        assert f.cs_skip is True
        assert f.is_checksum is True

    def test05__init__cs_skip_false_no_func(self):
        # cs_skip=False without cs_func => not checksum
        f = ByteField("n1", "B", cs_skip=False)
        assert f.cs_skip is False
        assert f.is_checksum is False

    # ------------------------------------------------------------------------------------------------------------------
    @pytest.mark.parametrize("name, fmt, default, exception", [
        # ok defaults
        ("n1", "B", 0, None),
        ("n1", "B", 255, None),
        ("n1", "B", None, None),        # auto 0
        ("n1", "2s", b"\x00\x00", None),
        ("n1", "2s", b"\x01\x02", None),
        ("n1", "2s", b"", None),        # auto b""
        ("n1", "2s", None, None),       # auto b""
        ("n1", "I", 123456, None),
        ("n1", "f", 1.5, None),
        ("n1", ">f", 1.5, None),
        ("n1", "<f", 1.5, None),

        # raises: value not fitting fmt
        ("n1", "B", 1000, Exception),   # > 255
        ("n1", "B", -1, Exception),     # < 0
        ("n1", "B", b"\x00", Exception),  # bytes for int fmt
        ("n1", "2s", 0, Exception),     # int for s fmt
        ("n1", "2s", b"\x00\x00\x00", None),  # pack truncates to 2s — ok
        ("n1", "f", "abc", Exception),  # str for float
    ])
    def test06__init__default(self, name, fmt, default, exception):
        Lambda(ByteField, name, fmt, default).check_expected__assert(
            ByteField if exception is None else exception
        )

    def test07__init__default_auto_zero(self):
        f = ByteField("n1", "B")
        assert f.default_decoded == 0

    def test08__init__default_auto_bytes(self):
        f = ByteField("n1", "2s")
        assert f.default_decoded == b""

    # ------------------------------------------------------------------------------------------------------------------
    @pytest.mark.parametrize("name, fmt, expected", [
        ("n1", "B", ">B"),
        ("n1", ">B", ">B"),
        ("n1", "<B", "<B"),
        ("n1", "=B", "=B"),
        ("n1", "@B", "@B"),
        ("n1", "!B", "!B"),
        ("n1", "2s", ">2s"),
        ("n1", "<2s", "<2s"),
        ("n1", "I", ">I"),
        ("n1", "f", ">f"),
    ])
    def test10__fmt_with_byteorder(self, name, fmt, expected):
        f = ByteField(name, fmt)
        assert f.fmt_with_byteorder == expected

    # ------------------------------------------------------------------------------------------------------------------
    @pytest.mark.parametrize("name, fmt, expected", [
        ("n1", "B", 1),
        ("n1", "b", 1),
        ("n1", "H", 2),
        ("n1", "h", 2),
        ("n1", "I", 4),
        ("n1", "i", 4),
        ("n1", "f", 4),
        ("n1", "d", 8),
        ("n1", "2s", 2),
        ("n1", "10s", 10),
        ("n1", ">2s", 2),
        ("n1", "<2s", 2),
        ("n1", "s", 1),           # s without counter = 1s
    ])
    def test11__length(self, name, fmt, expected):
        f = ByteField(name, fmt)
        assert f.length == expected

    # ------------------------------------------------------------------------------------------------------------------
    @pytest.mark.parametrize("name, fmt, default, expected", [
        ("n1", "B", 0, b"\x00"),
        ("n1", "B", 255, b"\xff"),
        ("n1", ">B", 1, b"\x01"),
        ("n1", "<H", 0x0102, b"\x02\x01"),
        ("n1", ">H", 0x0102, b"\x01\x02"),
        ("n1", "2s", b"\x01\x02", b"\x01\x02"),
        ("n1", "2s", b"", b"\x00\x00"),       # pack pads s
        ("n1", "2s", b"\x01", b"\x01\x00"),   # pack pads s
        ("n1", "I", 0, b"\x00\x00\x00\x00"),
        ("n1", "<I", 1, b"\x01\x00\x00\x00"),
        ("n1", ">I", 1, b"\x00\x00\x00\x01"),
        ("n1", "s", b"\x01", b"\x01"),
        ("n1", "s", b"", b"\x00"),            # s without counter = 1s
    ])
    def test12__encode__default(self, name, fmt, default, expected):
        f = ByteField(name, fmt, default)
        assert f.encode() == expected
        assert f.default_encoded == expected

    @pytest.mark.parametrize("name, fmt, default, source, expected", [
        ("n1", "B", 0, 5, b"\x05"),
        ("n1", "B", 0, 0, b"\x00"),
        ("n1", "B", 0, 255, b"\xff"),
        ("n1", ">H", 0, 0x0102, b"\x01\x02"),
        ("n1", "<H", 0, 0x0102, b"\x02\x01"),
        ("n1", "2s", b"", b"\x01\x02", b"\x01\x02"),
        ("n1", "2s", b"", b"", b"\x00\x00"),
        ("n1", "s", b"", b"\x01", b"\x01"),
        ("n1", "f", 0.0, 1.5, struct.pack(">f", 1.5)),
    ])
    def test13__encode__source(self, name, fmt, default, source, expected):
        f = ByteField(name, fmt, default)
        assert f.encode(source) == expected

    @pytest.mark.parametrize("name, fmt, default, source, exception", [
        ("n1", "B", 0, 1000, Exception),
        ("n1", "B", 0, -1, Exception),
        ("n1", "B", 0, b"\x00", Exception),
        ("n1", "2s", b"", 0, Exception),
        ("n1", "s", b"", 0, Exception),
    ])
    def test14__encode__raises(self, name, fmt, default, source, exception):
        f = ByteField(name, fmt, default)
        Lambda(f.encode, source).check_expected__assert(exception)

    # ------------------------------------------------------------------------------------------------------------------
    @pytest.mark.parametrize("name, fmt, default, source, expected", [
        ("n1", "B", 0, b"\x05", 5),
        ("n1", "B", 0, b"\x00", 0),
        ("n1", "B", 0, b"\xff", 255),
        ("n1", ">H", 0, b"\x01\x02", 0x0102),
        ("n1", "<H", 0, b"\x02\x01", 0x0102),
        ("n1", "2s", b"", b"\x01\x02", b"\x01\x02"),
        ("n1", "2s", b"", b"\x00\x00", b"\x00\x00"),
        ("n1", "2s", b"", b"\x01\x00", b"\x01\x00"),
        ("n1", "s", b"", b"\x01", b"\x01"),
        ("n1", "f", 0.0, struct.pack(">f", 1.5), 1.5),
    ])
    def test15__decode__source(self, name, fmt, default, source, expected):
        f = ByteField(name, fmt, default)
        assert f.decode(source) == expected

    def test16__decode__none(self):
        # decode(None) => default_decoded
        f = ByteField("n1", "B", 7)
        assert f.decode() == 7
        assert f.decode(None) == 7

    @pytest.mark.parametrize("name, fmt, default, source, exception", [
        ("n1", "B", 0, b"", Exception),
        ("n1", "B", 0, b"\x00\x00", Exception),
        ("n1", ">H", 0, b"\x00", Exception),
    ])
    def test17__decode__raises(self, name, fmt, default, source, exception):
        f = ByteField(name, fmt, default)
        Lambda(f.decode, source).check_expected__assert(exception)

    # ------------------------------------------------------------------------------------------------------------------
    @pytest.mark.parametrize("name, fmt, default, expected", [
        ("n1", "B", 0, False),
        ("n1", "B", 5, False),
        ("n1", "2s", b"", False),
    ])
    def test20__is_checksum__false(self, name, fmt, default, expected):
        f = ByteField(name, fmt, default)
        assert f.is_checksum is expected

    def test21__is_checksum__true(self):
        f = ByteField("n1", "B", cs_func=lambda b: 0)
        assert f.is_checksum is True

    # ------------------------------------------------------------------------------------------------------------------
    def test30__roundtrip__encode_decode(self):
        f = ByteField("n1", "<H", 0x1234)
        encoded = f.encode()
        assert f.decode(encoded) == 0x1234

    def test31__roundtrip__bytes_fmt(self):
        f = ByteField("n1", "4s", b"abcd")
        encoded = f.encode()
        assert encoded == b"abcd"
        assert f.decode(encoded) == b"abcd"

    # ------------------------------------------------------------------------------------------------------------------
    def test40__init__default_validate__reinit(self):
        f = ByteField("n1", "B", 1)
        f.init__default_validate(5)
        assert f.default_decoded == 5
        assert f.default_encoded == b"\x05"

    def test41__init__default_validate__none(self):
        f = ByteField("n1", "B", 7)
        f.init__default_validate(None)
        assert f.default_decoded == 0

        f2 = ByteField("n1", "2s", b"ab")
        f2.init__default_validate(None)
        assert f2.default_decoded == b""

    def test42__init__default_validate__raises(self):
        f = ByteField("n1", "B", 1)
        Lambda(f.init__default_validate, 1000).check_expected__assert(Exception)

    # ------------------------------------------------------------------------------------------------------------------
    @pytest.mark.parametrize("cls, fmt, expected", [
        (ByteField,   "B",  ">B"),
        (ByteFieldBE, "B",  ">B"),
        (ByteFieldLE, "B",  "<B"),
        (ByteFieldLE, ">B", ">B"),    # явный префикс побеждает
        (ByteFieldLE, "<B", "<B"),
        (ByteFieldBE, "<B", "<B"),
        (ByteFieldLE, "2s", "<2s"),
        (ByteFieldBE, "2s", ">2s"),
    ])
    def test__fmt_with_byteorder__classes(self, cls, fmt, expected):
        f = cls("n1", fmt)
        assert f.fmt_with_byteorder == expected

    def test__length__LE(self):
        assert ByteFieldLE("n1", "H").length == 2
        assert ByteFieldLE("n1", "<H").length == 2

    def test__encode__LE(self):
        f = ByteFieldLE("n1", "H", 0x0102)
        assert f.encode() == b"\x02\x01"

    def test__decode__LE(self):
        f = ByteFieldLE("n1", "H")
        assert f.decode(b"\x02\x01") == 0x0102

    def test__roundtrip__LE(self):
        f = ByteFieldLE("n1", "<I", 0x01020304)
        assert f.decode(f.encode()) == 0x01020304

    # def test__eq__BE_vs_LE__documented(self):
    #     # ВНИМАНИЕ: dataclass __eq__ не учитывает DEFAULT_BIGENDIAN!
    #     # Этот тест фиксирует текущее (спорное) поведение.
    #     assert ByteFieldBE("n1", "B") == ByteFieldLE("n1", "B")   # True сейчас
    #     # Если поправите __eq__ — тест нужно инвертировать.


# ======================================================================================================================
