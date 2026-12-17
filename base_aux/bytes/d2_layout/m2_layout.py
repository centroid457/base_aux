import struct
import re
from collections import namedtuple

from base_aux.bytes.d2_layout.m1_field import ByteField
from base_aux.base_lambdas.m1_lambda import *


# ======================================================================================================================
class BytePkgLayout:
    _fields: list[ByteField]

    def __init__(
            self,
            fields: list[ByteField],
            default_by_bytes: bytes | None = None,
    ):
        self._fields = fields
        self._validate_inits()
        self._init_defaults__by_bytes(default_by_bytes)

    # ------------------------------------------------------------------------------------------------------------------
    def _init_defaults__by_bytes(self, source: bytes | None = None) -> None | NoReturn:
        # 0=TYPE
        if source is None:
            return

        if not isinstance(source, (bytes, bytearray)):
            raise Exception(f"initParams type! {source=}")

        self.validate_pkg_len(source, True)

        source = bytes(source)

        # 1=WORK
        offset = 0
        for field in self._fields:
            next_offset = offset + field.length

            default = struct.unpack(field.fmt_with_byteorder, source[offset: next_offset])[0]
            field.init__default_validate(default)

            offset = next_offset

    def _validate_inits(self) -> None | NoReturn:
        if not self._fields:
            raise Exception(f"{self._fields=} blank!")

        if len(self.fieldnames) != len(set(self.fieldnames)):
            raise Exception(f"{self.fieldnames=} has same!")

        cs_field__count = sum(1 for x in self._fields if x.is_checksum)
        if cs_field__count > 1:
            raise Exception(f"only ONE! {cs_field__count=}")

        triggers_source = ''.join([str(int(field.cs_skip or 0)) for field in self._fields])
        active_high__count = len(re.findall(r'[1]+', triggers_source))
        if active_high__count > 2:
            raise Exception(f"only ONE! {active_high__count=}")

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

    def validate_pkg_len(self, source: bytes, raised: bool | None = None) -> bool | NoReturn:
        result = self.length == len(source)
        if raised and not result:
            raise Exception(f"validate_pkg_len {self.length=} != len({source=})")
        return result

    # ------------------------------------------------------------------------------------------------------------------
    def get_field__by_name(self, name: str) -> ByteField | NoReturn:
        self._validate_or_raise__names_with_original([name, ])

        for field in self._fields:
            if name == field.name:
                return field

    def get__field_cs(self) -> ByteField | None:
        for field in self._fields:
            if field.is_checksum:
                return field

    # ------------------------------------------------------------------------------------------------------------------
    def get__fields_values__default(self) -> dict[ByteField, Any]:
        return {field: field.default_decoded for field in self._fields}

    def get__fields_bytes__default(self) -> dict[ByteField, Any]:
        return {field: field.default_encoded for field in self._fields}

    # def get__fields_values(self, **kwargs) -> dict[ByteField, Any]:
    #     self._validate_or_raise__names_with_original(kwargs)
    #
    #     result = self.get__fields_values__default()
    #     for name, value in kwargs.items():
    #         result[name] = value

    # ------------------------------------------------------------------------------------------------------------------
    def cs_calc(self, **kwargs) -> int | None:
        self._validate_or_raise__names_with_original(kwargs)

        field_cs = self.get__field_cs()
        if field_cs is None:
            return

        # 1=cumulate
        cs_load = b""
        for field in self._fields:
            if field.is_checksum or field.cs_skip:
                continue

            if field.name in kwargs:
                cs_load += field.encode(kwargs[field.name])
            else:
                cs_load += field.default_encoded

        # 2=calc
        result = field_cs.cs_func(cs_load)
        return result

    # ------------------------------------------------------------------------------------------------------------------
    def build(self, **kwargs) -> bytes | NoReturn:
        self._validate_or_raise__names_with_original(kwargs)

        # 1=CS
        cs_value = self.cs_calc(**kwargs)
        if cs_value is not None:
            kwargs[self.get__field_cs().name] = cs_value

        # 2=RESULT
        result = b""
        for field in self._fields:
            if field.name in kwargs:
                result += field.encode(kwargs[field.name])
            else:
                result += field.default_encoded

        # 3=FINAL
        return result

    def build_update(self, **kwargs) -> bytes | NoReturn:
        new_defaults = self.build(**kwargs)
        self._init_defaults__by_bytes(new_defaults)
        return new_defaults

    # ------------------------------------------------------------------------------------------------------------------
    def _zip__fields_bytes(self, source: bytes) -> Iterable[tuple[ByteField, bytes]]:
        offset = 0
        for field in self._fields:
            next_offset = offset + field.length
            yield (field, source[offset: next_offset])
            offset = next_offset

    def parse__to_dict(self, source: bytes) -> dict[str, int | float | bytes | Any] | NoReturn:
        self.validate_pkg_len(source, True)

        result = dict()
        for field, bvalue in self._zip__fields_bytes(source):
            result[field.name] = field.decode(bvalue)
        return result

    def parse__to_tuple(self, source: bytes) -> tuple[int | float | bytes | Any] | NoReturn:
        return tuple(self.parse__to_dict(source).values())

    def parse__to_namedtuple(self, source: bytes) -> namedtuple | NoReturn:
        result = self.parse__to_dict(source)
        return namedtuple("Pkg", self.fieldnames)(**result)


# ======================================================================================================================
