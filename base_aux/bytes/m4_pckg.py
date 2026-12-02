from typing import *

from base_aux.base_values.m3_exceptions import *

from base_aux.bytes.m1_codecs import *
from base_aux.bytes.m2_fieldspec import *
from base_aux.bytes.m3_schema import *


# ======================================================================================================================
class BytePackage:
    """
    Разобранные данные пакета.
    pkg[name]        -> декодированное значение (через codec)
    pkg[name] = x    -> кодирование (число через кодек; bytes/list[int] — как есть)
    """
    schema: BytePackageSchema = None
    _bytearray: bytearray = None

    def __init__(self, schema: BytePackageSchema, source: TYPING__BYTES_DRAFT | None = None) -> None | NoReturn:
        self.schema = schema

        if source is None:
            self._bytearray = bytearray(self.schema.build_empty())
        else:
            if not is__bytes_represented(source):
                raise Exc__BytesRepresented(f"is__bytes_represented=FALSE/{source=}")
            self._bytearray = bytearray(source)

        self.check_or_raise__length()

    # ==================================================================================================================
    def __str__(self) -> str:
        result = f"{self.__class__.__name__}(len={len(self._bytearray)},schema={self.schema.name},hex={self.to_hex()})"
        return result

    def to_bytes(self, payload_only: bool = None) -> bytes:
        if payload_only:
            return self.schema.get_payload(self._bytearray)
        else:
            return bytes(self._bytearray)

    def to_hex(self, sep: str = ':', payload_only: bool = None) -> str:
        return self.to_bytes(payload_only).hex(sep).upper()

    def to_hex_escaped(self, payload_only: bool = None) -> str:
        """
        direct bytes/hex view with escape

        useful when we need debugging values to quick add in tests or other code directly with escapes
        without ascii representation
        \xF1\x00\x01\x01\x01\x02\x00\x00\x00\xB8\xF2
        """
        result = ''
        if payload_only:
            source = self.schema.get_payload(self._bytearray)
        else:
            source = self._bytearray

        for item in source:
            result += r"\x" + bytes([item, ]).hex().upper()

        return result

    def to_dict(self) -> dict[str, Any]:
        result = {}
        for field in self.schema:
            result[field.name] = field.decode(self._bytearray)
        return result

    # ==================================================================================================================
    def __len__(self) -> int:
        return len(self._bytearray)

    @property
    def length(self) -> int:
        return len(self._bytearray)

    def check_or_raise__length(self) -> None | NoReturn:
        if len(self._bytearray) != self.schema.length:
            raise Exc__BytesLength(f"{self.schema.name}: ожидалось {self.schema.length=} байт, получено {len(self._bytearray)=}")

    # ==================================================================================================================
    def get__field(self, name: str) -> Base_ByteFieldSpec | None:
        return self.schema.get_field(name)

    def check_field_exists(self, name: str) -> bool:
        return self.schema.get_field(name) is not None

    # ------------------------------------------------------------------------------------------------------------------
    # def __getattr__(self, item: str) -> Any | NoReturn:
    #     # __setattr__ is not work good! so DONT USE GETATTR!!!
    #     return self.get_field__value(item)

    def __getitem__(self, name: str) -> Any | NoReturn:
        return self.get_field__value(name)

    def get_field__raw(self, name: str) -> bytes | NoReturn:
        field = self.get__field(name)
        if not field:
            raise IndexError(f"{name=} not in fields, not in pckg attrs")

        return field._extract_bytes(self._bytearray)

    def get_field__value(self, name: str) -> Any | NoReturn:
        field = self.get__field(name)
        if not field:
            raise IndexError(f"{name=} not in fields, not in pckg attrs")
        return field.decode(self._bytearray)

    # ------------------------------------------------------------------------------------------------------------------
    # def __setattr__(self, key, value: Any) -> None | NoReturn:
    #     # NOTE: DONT WORKING!!!
    #     field = self.get__field(key)
    #     if not field:
    #         raise IndexError(f"{key=} not in fields, not in pckg attrs")
    #
    #     self.set_field__value(key, value)

    def __setitem__(self, name: str, value: Any) -> None | NoReturn:
        self.set_field__value(name, value)

    def set_field__value(self, name: str, value: Any, cs_update: bool = True) -> None | NoReturn:
        field = self.get__field(name)
        if not field:
            raise IndexError(f"{name=} not in fields, not in pckg attrs")

        raw = field.encode(value)  # codec.encode_and_validate: bytes как есть, иначе через кодек НО все равно проверка типов проводится
        self._bytearray[field.index: field._index__next_field] = raw

        if (
                cs_update
                and
                field.IS_PAYLOAD
        ):
            self.checksum_update()

    # ==================================================================================================================
    def checksum_update(self) -> None | NoReturn:
        cs_field = self.schema.get_field__cs()
        if cs_field:
            cs_value = self.schema.cs_calc(self._bytearray)
            self.set_field__value(cs_field.name, cs_value, cs_update=False)

    # ==================================================================================================================
    def validate(self) -> bool:
        return not self.find_errors()

    def find_errors(self) -> list[str]:
        errors = []
        try:
            self.check_or_raise__length()
        except Exception as exc:
            errors.append(f"{exc!r}")

        for field in self.schema:
            try:
                field.validate(self._bytearray, raise_exc=True)
            except Exception as exc:
                errors.append(f"{field.name=}={exc!r}")
        return errors


# ======================================================================================================================
