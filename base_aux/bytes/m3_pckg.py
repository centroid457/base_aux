from typing import *
import json

from base_aux.base_values.m3_exceptions import *

from base_aux.bytes.m1_codecs import *
from base_aux.bytes.m2_fieldspec import *


# ======================================================================================================================
class BytePackage:
    """
    Разобранные данные пакета.
    pkg[name]        -> декодированное значение (через codec)
    pkg[name] = x    -> кодирование (число через кодек; bytes/list[int] — как есть)
    """
    schema: 'BytePackageSchema'
    _bytearray: bytearray

    crc_range: tuple[int, int]
    crc_func: Callable[[bytes], int] = None

    def __init__(self, schema: 'BytePackageSchema', source: TYPING__BYTES_DRAFT | None = None, crc_range: tuple[int, int] = None, crc_func: Callable[[TYPING__BYTES_DRAFT], int] = None) -> None | NoReturn:
        self.schema = schema

        if source is None:
            self._bytearray = self._build_empty()
        else:
            if not is__bytes_represented(source):
                raise Exc__BytesRepresented(f"is__bytes_represented=FALSE/{source=}")
            self._bytearray = bytearray(source)

        if crc_range is not None:
            self.crc_range = crc_range
        else:
            self.crc_range = (0, self.length)
        if crc_func is not None:
            self.crc_func = crc_func

        self.check_or_raise__length()

    # ==================================================================================================================
    def __str__(self) -> str:
        result = f"{self.__class__.__name__}(len={len(self._bytearray)},hex={self.to_hex()},schema={self.schema.name})"
        return result

    def to_bytes(self) -> bytes:
        return bytes(self._bytearray)

    def to_hex(self, sep: str = ':') -> str:
        return self.to_bytes().hex(sep)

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
    def get__field(self, name: str) -> ByteFieldSpec | NoReturn:
        return self.schema.get_field(name)

    def check_field_exists(self, name: str) -> bool:
        try:
            self.schema.get_field(name)
            return True
        except:
            return False

    # ------------------------------------------------------------------------------------------------------------------
    def __getitem__(self, name: str) -> Any | NoReturn:
        return self.get_field__value(name)

    def get_field__raw(self, name: str) -> bytes | NoReturn:
        field = self.get__field(name)
        return field._extract_bytes(self._bytearray)

    def get_field__value(self, name: str) -> Any | NoReturn:
        field = self.get__field(name)
        return field.decode(self._bytearray)

    # ------------------------------------------------------------------------------------------------------------------
    def __setitem__(self, name: str, value: Any) -> None | NoReturn:
        self.set_field__value(name, value)

    def set_field__value(self, name: str, value: Any, crc_update: bool = True) -> None | NoReturn:
        field = self.get__field(name)
        raw = field.encode(value)  # codec.encode_and_validate: bytes как есть, иначе через кодек НО все равно проверка типов проводится
        self._bytearray[field.index: field._index__next_field] = raw

        if crc_update and field.index in range(*self.crc_range) and not field.is_crc:
            self.crc_update()

    # ==================================================================================================================
    def crc_update(self) -> None | NoReturn:
        crc_field = self.schema.get_field__crc()
        if self.crc_func and crc_field:
            crc_field_name = crc_field.name
            crc_value = self.crc_func(self._bytearray[self.crc_range[0]: self.crc_range[1]])
            self.set_field__value(crc_field_name, crc_value, crc_update=False)

    # ==================================================================================================================
    def _build_empty(self) -> bytearray:
        """Сборка пакета из default-значений полей fields (или пустых значений кодеков)."""
        buf = bytearray(self.schema.length)
        for field in self.schema:
            # 1=def value ------------------
            def_value = None
            if field.default is not None:
                def_value = field.default
            elif field.codec.blank_value is not None:
                def_value = field.codec.blank_value

            # 2=raw value ------------------
            raw = field.encode(def_value)
            buf[field.index: field._index__next_field] = raw

        return bytearray(buf)

    # ==================================================================================================================
    # ==================================================================================================================
    # ==================================================================================================================
    # ==================================================================================================================
    # ==================================================================================================================
    # ==================================================================================================================
    # ==================================================================================================================
    # ==================================================================================================================
    # TODO: FINISH or DEL!!!
    # TODO: FINISH or DEL!!!
    # TODO: FINISH or DEL!!!
    def validate(self) -> tuple[bool, list[str]]:
        errors: list[str] = []
        if len(self._bytearray) != self.schema.length:
            errors.append(f"length: ожидалось {self.schema.length}, получено {len(self._bytearray)}")
            return (False, errors)
        for field in self.schema:
            if not field.validate(self._bytearray):
                errors.append(f"{field.name}: invalid")
        return (not errors, errors)


# ======================================================================================================================
