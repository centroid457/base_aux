import struct
import re
from collections import namedtuple
from dataclasses import dataclass

from base_aux.bytes.m1_typing import *
from base_aux.bytes.m2_checksum import *
from base_aux.base_lambdas.m1_lambda import *


# ======================================================================================================================
@dataclass
class ByteField:
    name: str
    fmt: str
    bigendian: bool = True
    default: Any = None


class BytePkgLayoutSimple1:
    pass



# ======================================================================================================================
class BytePkgLayoutSimple1:
    """
    DEPRECATE!!!
    """
    # TODO: CHANGE to separated fields!!!!

    names_fmt: dict[str, str]
    _defaults: dict[str, Any | bytes | None]
    _bigendian: bool = True
    _cs_func: Checksum | None = None

    # ------------------------------------------------------------------------------------------------------------------
    def __init__(
            self,
            names_fmt: dict[str, str],
            defaults: dict | bytes = None,
            bigendian: bool | None = None,
            cs_func: Checksum = None,
    ) -> None | NoReturn:
        self.names_fmt = names_fmt
        self._cs_func = cs_func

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

        self._validate_or_raise__names_nt_appropriate()
        self._validate_or_raise__cs_func()

    def _validate_or_raise__names_with_original(self, names: Iterable[str]) -> None | NoReturn:
        if not set(self.names_fmt).issuperset(set(names)):
            raise Exception(f"{self.names_fmt=} not upperset {names=}")

    def _validate_or_raise__names_nt_appropriate(self) -> None | NoReturn:
        for name in self.names_fmt:
            if name.startswith("_"):
                raise Exception(f"{name=} cant use in namedtuple! {self.names_fmt=}")

    def _validate_or_raise__values_with_fmt(self, source: dict[str, Any]) -> None | NoReturn:
        struct.pack(self._fmt, *source.values())

    def _validate_or_raise__cs_func(self) -> None | NoReturn:
        if self._cs_func is None:
            return
        if not isinstance(self._cs_func, Checksum):
            raise Exception(f"Checksum! {self._cs_func!r}")
        if self._cs_func.fieldname not in self.names_fmt:
            raise Exception(f"{self._cs_func.fieldname=} not in {self.names_fmt=}")

    # ------------------------------------------------------------------------------------------------------------------
    def build(self, **kwargs) -> bytes | NoReturn:
        self._validate_or_raise__names_with_original(kwargs)

        defaults_copy = dict(self._defaults)

        for name, value in kwargs.items():
            if value is not None:
                defaults_copy[name] = value
        result = struct.pack(self._fmt, *defaults_copy.values())

        if self._cs_func:
            cs_value = self._cs_func(result)
            defaults_copy[self._cs_func.fieldname] = cs_value
            result = struct.pack(self._fmt, *defaults_copy.values())

        return result

    def build_update(self, **kwargs) -> bytes | NoReturn:
        new_defaults = self.build(**kwargs)
        self._init_defaults(new_defaults)
        return new_defaults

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
