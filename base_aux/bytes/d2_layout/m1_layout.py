import struct
import re
from collections import namedtuple
from dataclasses import dataclass

from base_aux.bytes.m1_typing import *
from base_aux.bytes.m2_checksum import *
from base_aux.base_lambdas.m1_lambda import *


# ======================================================================================================================
@dataclass(frozen=True)
class PkgFunc:
    func: Callable[[bytes], int | float | bytes]
    start: int | None = None
    stop: int | None = None

    priority: int = 0     # order in PkgLayout.build

    def __call__(self, source: bytes) -> int | float | Any:
        payload = self._slice_payload(source)
        return self.func(payload)

    def _slice_payload(self, source: bytes) -> bytes:
        if not self.start and not self.stop:
            return source

        start = self.start or 0
        stop = self.stop or len(source)
        return source[start:stop]


# ======================================================================================================================
@dataclass
class ByteField:
    name: str
    fmt: str     # с префиксом '<'/'>' или без (=> глобальный BE)
    default_decoded: Any | bytes | None = None  # decoded value

    pkg_func: PkgFunc | None = None     # used only in pkgLayout!!!

    def __post_init__(self):
        """
        GOAL
        reinit+validate default
        """
        if self.name.startswith("_"):
            raise Exception(f"{self.name=} cant use in namedtuple!")

        if not self.fmt:
            raise Exception(f"{self.fmt=} blank!")

        self.init__default(self.default_decoded)

    def init__default(self, source: Any | None = None) -> None | NoReturn:
        if source is None:
            if self.fmt_with_byteorder.endswith('s'):
                source = b''
            else:
                source = 0

        self.default_decoded = source

        # _validate_or_raise__values_with_fmt
        struct.pack(self.fmt_with_byteorder, self.default_decoded)

    # ----------------------------------------------------------------------------------------------------------------------
    @property
    def fmt_with_byteorder(self) -> str:
        # если префикса нет — подставляем глобальный (или всегда '>')
        return self.fmt if self.fmt[0] in '@=<>!' else f'>{self.fmt}'

    @property
    def length(self) -> int:
        return struct.calcsize(self.fmt_with_byteorder)

    @property
    def pkg_func__priority(self) -> int | None:
        if self.pkg_func:
            return self.pkg_func.priority or 0

    # ----------------------------------------------------------------------------------------------------------------------
    def encode(self, source: Any | None = None) -> bytes:
        source = source if source is not None else self.default_decoded
        return struct.pack(self.fmt_with_byteorder, source)

    def decode(self, source: bytes | None = None) -> int | float | bytes | NoReturn:
        if source is None:
            return self.default_decoded
        return struct.unpack(self.fmt_with_byteorder, source)[0]


# ======================================================================================================================
class BytePkgLayout:
    _fields: list[ByteField]

    def __init__(
            self,
            fields: list[ByteField],
            default_by_bytes: bytes | None = None,
    ):
        self._fields = fields
        self._init_defaults__by_bytes(default_by_bytes)
        self._validate_inits()

    # ------------------------------------------------------------------------------------------------------------------
    def _init_defaults__by_bytes(self, source: bytes | None = None) -> None | NoReturn:
        # 0=TYPE
        if source is None:
            return

        if not isinstance(source, (bytes, bytearray)):
            raise Exception(f"initParams type! {source=}")

        if not self.validate_pkg_len(source):
            raise Exception(f"validate_pkg_len")

        source = bytes(source)

        # 1=WORK
        offset = 0
        for field in self._fields:
            next_offset = offset + field.length

            default = struct.unpack(field.fmt_with_byteorder, source[offset: next_offset])[0]
            field.init__default(default)

            offset = next_offset

    def _validate_inits(self) -> None | NoReturn:
        if not self._fields:
            raise Exception(f"{self._fields=} blank!")

        if len(self.fieldnames) != len(set(self.fieldnames)):
            raise Exception(f"{self.fieldnames=} has same!")

        priorities = self.get_fields__with_funcs()
        if len(priorities) != len(set(priorities)):
            raise Exception(f"{priorities=} has same!")

    def _validate_or_raise__names_with_original(self, names: Iterable[str]) -> None | NoReturn:
        """
        SPECIALLY CREATED FOR
        check kwargs in self.build
        """
        if not set(self.fieldnames).issuperset(set(names)):
            raise Exception(f"{self.fieldnames=} not upperset {names=}")

    # ------------------------------------------------------------------------------------------------------------------
    @property
    def length(self) -> int:
        return sum([field.length for field in self._fields])

    @property
    def fieldnames(self) -> list[str]:
        return [field.name for field in self._fields]

    def validate_pkg_len(self, source: bytes) -> bool:
        return self.length == len(source)

    # ------------------------------------------------------------------------------------------------------------------
    def get_field__by_name(self, name: str) -> ByteField | Raised:
        self._validate_or_raise__names_with_original([name, ])

        for field in self._fields:
            if name == field.name:
                return field

    def get_fields__with_funcs(self) -> list[ByteField]:
        return sorted(filter(lambda x: x.pkg_func is not None, self._fields), key=lambda x: x.pkg_func__priority)

    # ------------------------------------------------------------------------------------------------------------------
    def build(self, **kwargs) -> bytes | NoReturn:
        self._validate_or_raise__names_with_original(kwargs)

        # 1=RESULT BARE
        fieldname_bytes: dict[str, bytes] = dict()
        for field in self._fields:
            if field.name in kwargs:
                result_i = field.encode(kwargs[field.name])
            else:
                result_i = field.encode()

            fieldname_bytes[field.name] = result_i

        # 2=RECALC
        for field in self.get_fields__with_funcs():
            new_value = field.pkg_func(b''.join(fieldname_bytes.values()))
            fieldname_bytes[field.name] = field.encode(new_value)

        # 3=FINAL
        return b''.join(fieldname_bytes.values())

    def build_update(self, **kwargs) -> bytes | NoReturn:
        new_defaults = self.build(**kwargs)
        self._init_defaults__by_bytes(new_defaults)
        return new_defaults

    # ------------------------------------------------------------------------------------------------------------------
    def _zip__field_bytes(self, source: bytes) -> Iterable[tuple[ByteField, bytes]]:
        offset = 0
        for field in self._fields:
            next_offset = offset + field.length
            yield (field, source[offset: next_offset])
            offset = next_offset

    def parse__to_dict(self, source: bytes) -> dict[str, int | float | bytes | Any] | NoReturn:
        self.validate_pkg_len(source)

        result = dict()
        for field, bvalue in self._zip__field_bytes(source):
            result[field.name] = field.decode(bvalue)
        return result

    def parse__to_tuple(self, source: bytes) -> tuple[int | float | bytes | Any] | NoReturn:
        return tuple(self.parse__to_dict(source).values())

    def parse__to_namedtuple(self, source: bytes) -> namedtuple | NoReturn:
        result = self.parse__to_dict(source)
        return namedtuple("Pkg", self.fieldnames)(**result)


# ======================================================================================================================
