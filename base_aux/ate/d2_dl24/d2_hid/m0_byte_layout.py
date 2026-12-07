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
    _defaults: dict[str, Any | bytes | None]  # todo add direct bytes!
    _bigendian: bool = True

    # ------------------------------------------------------------------------------------------------------------------
    def __init__(self, names_fmt: dict[str, str], defaults: dict = None, bigendian: bool | None = None):
        self.names_fmt = names_fmt
        self._defaults = defaults

        if bigendian is not None:
            self._bigendian = bigendian

        self._validate_inits()
        self._defaults_normolize()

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

    def _validate_or_raise__names_with_original(self, names: Iterable[str]) -> None | NoReturn:
        if not set(self.names_fmt).issuperset(set(names)):
            raise Exception(f"{self.names_fmt=} not upperset {names=}")

    def _defaults_normolize(self) -> None | NoReturn:
        defaults_fmt = dict.fromkeys(self.names_fmt, 0)
        defaults_fmt.update(self._defaults)
        self._defaults = defaults_fmt

    # ------------------------------------------------------------------------------------------------------------------
    def build(self, **kwargs) -> bytes | NoReturn:
        self._validate_or_raise__names_with_original(kwargs)

        defaults_copy = dict(self._defaults)
        defaults_copy.update(kwargs)
        return struct.pack(self._fmt, *defaults_copy.values())

    # ------------------------------------------------------------------------------------------------------------------
    def parse__to_tuple(self, source: bytes) -> tuple[int | float | Any] | NoReturn:
        return struct.unpack(self._fmt, source)

    def parse__to_dict(self, source: bytes) -> dict[str, int | float | Any] | NoReturn:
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
    def test__0_count_unpack_fields(self, fmt, expected):
        Lambda(BytePkgLayout.count_unpack_fields, fmt).check_expected__assert(expected)

    @pytest.mark.parametrize("names_fmt, defaults, init_exception, values, expected", [
        (dict(n1='B'), dict(), None, dict(), b'\x00'),
        (dict(n1='B'), dict(), None, dict(n1=1), b'\x01'),
        (dict(n1='B'), dict(n1=1), None, dict(), b'\x01'),
        (dict(n1='B'), dict(n1=1), None, dict(n1=2), b'\x02'),
        (dict(n1='B'), dict(n1=1), None, dict(n1111=2), Exception),

        # raises
        (dict(n1='B'), dict(n111=1), Exception, dict(), b'\x00'),
    ])
    def test_1__init__and_pack(self, names_fmt, defaults, init_exception, values, expected):
        if init_exception is not None:
            with pytest.raises(init_exception):
                obj = BytePkgLayout(names_fmt, defaults)
            return

        obj = BytePkgLayout(names_fmt, defaults)
        Lambda(obj.build, **values).check_expected__assert(expected)

    @pytest.mark.parametrize("names_fmt, defaults, source, expected", [
        (dict(n1='B'), dict(), b'\x00', dict(n1=0)),
        (dict(n1='B'), dict(), b'\x01', dict(n1=1)),
        (dict(n1='B'), dict(n1=9), b'\x01', dict(n1=1)),
        (dict(n1='B'), dict(n1=9), b'\x02', dict(n1=2)),
    ])
    def test_2__unpack__tuple_dict(self, names_fmt, defaults, source, expected):
        obj = BytePkgLayout(names_fmt, defaults)
        Lambda(obj.parse__to_tuple, source).check_expected__assert(tuple(expected.values()))
        Lambda(obj.parse__to_dict, source).check_expected__assert(expected)


# ======================================================================================================================
