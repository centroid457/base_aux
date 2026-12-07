from typing import *
from types import SimpleNamespace
import pytest

import struct
import time
import hid
from collections import namedtuple
import re

from base_aux.bytes.m0_typing import TYPING__BYTES_DRAFT
from base_aux.base_lambdas.m1_lambda import *


# ======================================================================================================================
class BytePkgLayout:
    # todo: add CRC??? as in BytePackageLayout from base_aux.dytes!
    names_fmt: dict[str, str]
    _defaults: dict[str, Any | bytes | None]
    _bigendian: bool = True

    # ------------------------------------------------------------------------------------------------------------------
    def __init__(self, names_fmt: dict[str, str], defaults: dict | bytes = None, bigendian: bool | None = None) -> None | NoReturn:
        self.names_fmt = names_fmt

        # NOTE: place before _defaults!!!
        if bigendian is not None:
            self._bigendian = bigendian

        self._init_defaults(defaults)

        # FINALISE!
        self._validate_inits()

    # ------------------------------------------------------------------------------------------------------------------
    def _init_defaults(self, source: dict | bytes | bytearray = None) -> None | NoReturn:
        source_dict = None
        if source is None:
            source_dict = dict()
        elif isinstance(source, dict):
            source_dict = source
        elif isinstance(source, (bytes, bytearray)):
            values = struct.unpack(self._fmt, bytes(source))
            source_dict = dict(zip(self.names_fmt, values))
        else:
            Exception(f"initParams type! {source=}")

        defaults = dict.fromkeys(self.names_fmt, 0)
        for name, fmt in self.names_fmt.items():
            if fmt.endswith('s'):
                defaults[name] = b''

        defaults.update(source_dict)
        self._defaults = defaults

    # ------------------------------------------------------------------------------------------------------------------
    @property
    def _fmt(self) -> str:
        result = ">" if self._bigendian else "<"
        result += ''.join(self.names_fmt.values())
        return result

    # ------------------------------------------------------------------------------------------------------------------
    @staticmethod
    def count_unpack_fields(fmt: str):
        # Убираем префикс порядка байт
        if fmt and fmt[0] in '@=<>!':
            fmt = fmt[1:]

        count = 0
        # Ищем числа и следующие за ними символы формата
        for num_str, char in re.findall(r'(\d*)([a-zA-Z?])', fmt):
            num = int(num_str) if num_str else 1

            if char == 'x':
                continue  # padding, не возвращает значение
            elif char in ('s', 'p'):
                count += 1  # строка всегда одно поле, даже с числом
            else:
                count += num  # остальные символы с числом - это повторения

        return count

    # ------------------------------------------------------------------------------------------------------------------
    def _validate_inits(self) -> None | NoReturn:
        # 1=FMT
        expected_fields = self.count_unpack_fields(self._fmt)
        if len(self.names_fmt) != expected_fields:
            raise Exception(f"{len(self.names_fmt)=}/{expected_fields=}")

        # 2=DEFAULTS
        self._validate_or_raise__names_with_original(self._defaults)
        self._validate_or_raise__values_with_fmt(self._defaults)

    def _validate_or_raise__names_with_original(self, names: Iterable[str]) -> None | NoReturn:
        if not set(self.names_fmt).issuperset(set(names)):
            raise Exception(f"{self.names_fmt=} not upperset {names=}")

    def _validate_or_raise__values_with_fmt(self, source: dict[str, Any]) -> None | NoReturn:
        struct.pack(self._fmt, *source.values())

    # ------------------------------------------------------------------------------------------------------------------
    def build(self, **kwargs) -> bytes | NoReturn:
        self._validate_or_raise__names_with_original(kwargs)

        defaults_copy = dict(self._defaults)
        defaults_copy.update(kwargs)
        return struct.pack(self._fmt, *defaults_copy.values())

    # ------------------------------------------------------------------------------------------------------------------
    def parse__to_tuple(self, source: bytes) -> tuple[int | float | bytes | Any] | NoReturn:
        return struct.unpack(self._fmt, source)

    def parse__to_dict(self, source: bytes) -> dict[str, int | float | bytes | Any] | NoReturn:
        values = self.parse__to_tuple(source)
        return dict(zip(self.names_fmt, values))

    def parse__to_namedtuple(self, source: bytes) -> namedtuple | NoReturn:
        result = self.parse__to_dict(source)
        return namedtuple("Pkg", self.names_fmt)(**result)


# ======================================================================================================================
class Test0_BytePckgLayout():
    @pytest.mark.parametrize("fmt, expected", [
        (">e", 1),
        (">10sHHb", 4),  # (10s - одно поле, H, H, b)
        (">4h", 4),
        (">2s3xI", 2),  # (2s - одно, 3x пропускаем, I - одно)
    ])
    def test_00__count_unpack_fields(self, fmt, expected):
        Lambda(BytePkgLayout.count_unpack_fields, fmt).check_expected__assert(expected)

    # ------------------------------------------------------------------------------------------------------------------
    @pytest.mark.parametrize("names_fmt, defaults, init_exception", [
        (dict(n1='B'), None, None),
        (dict(n1='B'), dict(n1=1), None),
        (dict(n1='B', n2='B'), dict(n2=1), None),

        # raises
        (dict(n1='B'), 1, Exception),
        (dict(n1='B'), dict(n1=1000), Exception),
        (dict(n1='B'), dict(n111=1), Exception),

        # bytes
        (dict(n1='B'), b"\x00", None),
        (dict(n1='B'), b"\x00\x00", Exception),
        (dict(n1='B'), dict(n1=b"\x00"), Exception),    # потому что значение INT!!!
        (dict(n1='B'), dict(n1=1), None),
        (dict(n1='s'), dict(n1=b"\x00"), None),     # здесь чистый raw! поэтому нет ошибки!!!
        (dict(n1='s'), dict(n1=b"\x00\x00"), None), # валидация проходит потому что обрезается значение!
        (dict(n1='s'), dict(n1=0), Exception),

    ])
    def test_0__init(self, names_fmt, defaults, init_exception):
        Lambda(BytePkgLayout, names_fmt, defaults).check_expected__assert(BytePkgLayout if init_exception is None else init_exception)

    # ------------------------------------------------------------------------------------------------------------------
    @pytest.mark.parametrize("names_fmt, defaults, values, expected", [
        # len1
        (dict(n1='B'), dict(), dict(), b'\x00'),
        (dict(n1='B'), dict(), dict(n1=1), b'\x01'),
        (dict(n1='B'), dict(n1=1), dict(), b'\x01'),
        (dict(n1='B'), dict(n1=1), dict(n1=2), b'\x02'),

        (dict(n1='B'), dict(n1=1), dict(n1=1000), Exception),
        (dict(n1='B'), dict(n1=1), dict(n1111=2), Exception),

        # len2
        (dict(n1='B', n2='B'), dict(), dict(), b'\x00\x00'),
        (dict(n1='B', n2='B'), dict(n1=1), dict(n2=2), b'\x01\x02'),

        (dict(n1='B', n2='B'), b'\x01\x01', dict(n2=2), b'\x01\x02'),
        (dict(n1='B', n2='B'), b'\x01\x01', dict(), b'\x01\x01'),

        (dict(n1='s'), dict(n1=b"\x00\x00"), dict(), b'\x00'),
        (dict(n1='s'), dict(n1=b"\x00\x00"), dict(), b'\x00'),
    ])
    def test_1__build(self, names_fmt, defaults, values, expected):
        obj = BytePkgLayout(names_fmt, defaults)
        Lambda(obj.build, **values).check_expected__assert(expected)

    # ------------------------------------------------------------------------------------------------------------------
    @pytest.mark.parametrize("names_fmt, defaults, source, expected", [
        (dict(n1='B'), dict(), b'\x00', dict(n1=0)),
        (dict(n1='B'), dict(), b'\x01', dict(n1=1)),
        (dict(n1='B'), dict(n1=9), b'\x01', dict(n1=1)),
        (dict(n1='B'), dict(n1=9), b'\x02', dict(n1=2)),
    ])
    def test_2__parse__tuple_dict(self, names_fmt, defaults, source, expected):
        obj = BytePkgLayout(names_fmt, defaults)
        Lambda(obj.parse__to_tuple, source).check_expected__assert(tuple(expected.values()))
        Lambda(obj.parse__to_dict, source).check_expected__assert(expected)


# ======================================================================================================================
