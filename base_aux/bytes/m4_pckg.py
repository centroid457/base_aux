from typing import *

from base_aux.base_values.m3_exceptions import *

from base_aux.bytes.m1_codecs import *
from base_aux.bytes.m2_fieldspec import *
from base_aux.bytes.m3_layout import *


# ======================================================================================================================
class BytePackage:
    """
    Разобранные данные пакета.
    pkg[name]        -> декодированное значение (через codec)
    pkg[name] = x    -> кодирование (число через кодек; bytes/list[int] — как есть)
    """
    layout: BytePackageLayout = None
    _bytearray: bytearray = None

    def __init__(self, layout: BytePackageLayout, source: TYPING__BYTES_DRAFT | dict[str, Any] | None = None) -> None | NoReturn:
        self.layout = layout

        if source is None:
            self._bytearray = bytearray(self.layout.build())
        elif isinstance(source, dict):
            self._bytearray = bytearray(self.layout.build(**source))
        else:
            if not is__bytes_represented(source):
                raise Exc__BytesRepresented(f"is__bytes_represented=FALSE/{source=}")
            self._bytearray = bytearray(source)

        self.check_or_raise__length()

    # ==================================================================================================================
    def __str__(self) -> str:
        result = f"{self.__class__.__name__}(len={len(self._bytearray)},layout={self.layout.name},hex={self.to_hex()})"
        return result

    def to_bytes(self, payload_only: bool = None) -> bytes:
        if payload_only:
            return self.layout.get_payload(self._bytearray)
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
            source = self.layout.get_payload(self._bytearray)
        else:
            source = self._bytearray

        for item in source:
            result += r"\x" + bytes([item, ]).hex().upper()

        return result

    def to_dict(self, payload_only: bool = None) -> dict[str, Any] | NoReturn:
        return self.layout.parse(self._bytearray, payload_only=payload_only)

    # ==================================================================================================================
    def __len__(self) -> int:
        return len(self._bytearray)

    @property
    def length(self) -> int:
        return len(self._bytearray)

    def check_or_raise__length(self) -> None | NoReturn:
        if len(self._bytearray) != self.layout.length:
            raise Exc__BytesLength(f"{self.layout.name}: ожидалось {self.layout.length=} байт, получено {len(self._bytearray)=}")

    # ==================================================================================================================
    def get__field(self, name: str) -> Base_ByteFieldSpec | None:
        return self.layout.get_field(name)

    def check_field_exists(self, name: str) -> bool:
        return self.layout.get_field(name) is not None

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

        return field.extract_bytes(self._bytearray)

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
        self._bytearray[field.index: field.index__next_field] = raw

        if (
                cs_update
                and
                field.is_payload
        ):
            self.checksum_update()

    # ------------------------------------------------------------------------------------------------------------------
    def drop_field(self, name: str) -> None | NoReturn:
        field = self.get__field(name)
        if not field:
            raise IndexError(f"{name=} not in fields, not in pckg attrs")

    # ==================================================================================================================
    def checksum_update(self) -> None | NoReturn:
        cs_field = self.layout.get_field__cs()
        if cs_field:
            cs_value = self.layout.cs_calc(self._bytearray)
            self.set_field__value(cs_field.name, cs_value, cs_update=False)

    # ==================================================================================================================
    def validate(self) -> bool:
        return not self.find_errors()

    def find_errors(self) -> list[str]:
        errors = []

        # 1=length ------------------
        try:
            self.check_or_raise__length()
        except Exception as exc:
            errors.append(f"{exc!r}")

        # 2=checksum ----------------
        if not self.layout.cs_validate(self._bytearray):
            errors.append(f"checksum FAIL")

        # 3=fields ------------------
        for field in self.layout:
            try:
                field.validate(self._bytearray, raise_exc=True)
            except Exception as exc:
                errors.append(f"{field.name=}={exc!r}")
        return errors


# ======================================================================================================================
