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
    pkg.raw(name)    -> сырые байты поля
    pkg[name] = x    -> кодирование (число через кодек; bytes/list[int] — как есть)
    pkg.validate()   -> (ok, errors)
    """
    schema: 'ByteSchema'
    source: bytes

    def __init__(self, schema: 'ByteSchema', source: TYPING__BYTES_DRAFT | None = None) -> None | NoReturn:
        self.schema = schema

        if source is None:
            self.source = self._build_empty_source()
        else:
            if not is__bytes_represented(source):
                raise Exc__BytesRepresented(f"is__bytes_represented=FALSE/{source=}")
            raw = bytes(source)
            if len(raw) != schema.length:
                raise Exc__BytesLength(f"{self.schema.name}: ожидалось {schema.length=} байт, получено {len(raw)=}")
            self.source = raw

        self._refresh_cache()

    # ------------------------------------------------------------------------------------------------------------------
    def _build_empty_source(self) -> bytes:
        """Сборка пакета из default-значений полей (или байтов валидатора)."""
        buf = bytearray(self.schema.length)
        for field in self.schema.fields:
            if field.default is not None:
                raw = field.encode(field.default)
            else:
                # пустое значение: для codec'ов, требующих bytes-represented (Start/Stop) —
                # нужен явный default, иначе encode(0) кинет валидатор кодека.
                # Для числовых/ascii — 0/пустая строка.
                try:
                    raw = field.encode(0)
                except Exception:
                    raw = b"\x00" * field.length
            if len(raw) != field.length:
                raise Exc__BytesLength(f"{self.schema.name}.{field.name}: default длина {len(raw)} != {field.length}")
            buf[field.index: field._index__next_field] = raw
        return bytes(buf)

    def _refresh_cache(self) -> None:
        self._raws: dict[str, bytes] = {}
        self._values: dict[str, Any] = {}
        for field in self.schema.fields:
            raw = field._extract_bytes(self.source)
            self._raws[field.name] = raw
            try:
                self._values[field.name] = field.codec.decode_and_validate(raw)
            except Exception:
                # битые данные не должны валить конструктор — покажем через validate()
                self._values[field.name] = None

    # ------------------------------------------------------------------------------------------------------------------
    def __len__(self) -> int:
        return len(self.source)

    def __getitem__(self, name: str) -> Any:
        return self._values[name]

    def __setitem__(self, name: str, value: Any) -> None:
        field = self.schema.get_field[name]
        raw = field.encode(value)  # codec.encode_and_validate: bytes как есть, иначе через кодек
        self.source = self.source[: field.index] + raw + self.source[field._index__next_field:]
        self._raws[name] = raw
        self._values[name] = field.codec.decode_and_validate(raw)

    # ------------------------------------------------------------------------------------------------------------------
    def get_field__value(self, name: str) -> Any:
        return self._values[name]

    def get_field__raw(self, name: str) -> bytes:
        return self._raws[name]

    def get__field(self, name: str) -> ByteFieldSpec | NoReturn:
        return self.schema.get_field[name]

    # ------------------------------------------------------------------------------------------------------------------
    def check_field_exists(self, name: str) -> bool:
        try:
            self.schema.get_field(name)
            return True
        except:
            return False

    # ------------------------------------------------------------------------------------------------------------------
    def as_dict(self) -> dict[str, Any]:
        return dict(self._values)

    # ------------------------------------------------------------------------------------------------------------------
    def validate(self) -> tuple[bool, list[str]]:
        errors: list[str] = []
        if len(self.source) != self.schema.length:
            errors.append(f"length: ожидалось {self.schema.length}, получено {len(self.source)}")
            return (False, errors)
        for field in self.schema.fields:
            if not field.validate(self.source):
                errors.append(f"{field.name}: invalid")
        return (not errors, errors)

    def validate_or_raise(self) -> "BytePackage":
        ok, errors = self.validate()
        if not ok:
            raise Exc__DataValidate(f"[{self.schema.name}] " + "; ".join(errors))
        return self

    # ------------------------------------------------------------------------------------------------------------------
    def __str__(self) -> str:
        ok, _ = self.validate()
        lines = [f"<BytePackage schema={self.schema.name} len={len(self.source)} valid={ok}>",
                 f"  raw: {self.source.hex(':')}"]
        for field in self.schema.fields:
            lines.append(f"  {field.name:<14} = {self._values[field.name]!r:<20} ({self._raws[field.name].hex(' ')})")
        return "\n".join(lines)


# ======================================================================================================================
