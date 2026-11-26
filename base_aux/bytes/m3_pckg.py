from typing import *
import json

from base_aux.base_values.m3_exceptions import *

from base_aux.bytes.m1_codecs import *
from base_aux.bytes.m2_fieldspec import *


# ======================================================================================================================
class Base_BytePackage:
    def __init__(self, source: list[int] | bytes, schema):
        self.source: list[int] | bytes = source
        self.schema: dict[str, tuple[int, int] | tuple[int, int, bool]] = schema

    @property
    def length_expected(self) -> int:
        pass

    @property
    def source_bytes(self) -> bytes:
        pass

    @property
    def source_ints(self) -> list[int]:
        pass

    def __str__(self):
        pass


# ======================================================================================================================
class BytePackage:
    """
    Разобранные данные пакета.
    pkg[name]        -> декодированное значение (через codec)
    pkg.raw(name)    -> сырые байты поля
    pkg[name] = x    -> кодирование (число через кодек; bytes/list[int] — как есть)
    pkg.validate()   -> (ok, errors)
    """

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
        for f in self.schema.fields:
            if f.default is not None:
                raw = f.encode(f.default)
            else:
                # пустое значение: для codec'ов, требующих bytes-represented (Start/Stop) —
                # нужен явный default, иначе encode(0) кинет валидатор кодека.
                # Для числовых/ascii — 0/пустая строка.
                try:
                    raw = f.encode(0)
                except Exception:
                    raw = b"\x00" * f.length
            if len(raw) != f.length:
                raise Exc__BytesLength(f"{self.schema.name}.{f.name}: default длина {len(raw)} != {f.length}")
            buf[f.index: f._index__next_field] = raw
        return bytes(buf)

    def _refresh_cache(self) -> None:
        self._raws: dict[str, bytes] = {}
        self._values: dict[str, Any] = {}
        for f in self.schema.fields:
            raw = f._extract_bytes(self.source)
            self._raws[f.name] = raw
            try:
                self._values[f.name] = f.codec.decode_and_validate(raw)
            except Exception:
                # битые данные не должны валить конструктор — покажем через validate()
                self._values[f.name] = None

    # ------------------------------------------------------------------------------------------------------------------
    def __len__(self) -> int:
        return len(self.source)

    def __contains__(self, name: str) -> bool:
        return name in self.schema.fields_by_name

    def __getitem__(self, name: str) -> Any:
        return self._values[name]

    def __setitem__(self, name: str, value: Any) -> None:
        f = self.schema.fields_by_name[name]
        raw = f.encode(value)  # codec.encode_and_validate: bytes как есть, иначе через кодек
        self.source = self.source[: f.index] + raw + self.source[f._index__next_field:]
        self._raws[name] = raw
        self._values[name] = f.codec.decode_and_validate(raw)

    # ------------------------------------------------------------------------------------------------------------------
    def get(self, name: str, default: Any = None) -> Any:
        return self._values.get(name, default)

    def raw(self, name: str) -> bytes:
        return self._raws[name]

    def field(self, name: str) -> ByteFieldSpec:
        return self.schema.fields_by_name[name]

    def as_dict(self) -> dict[str, Any]:
        return dict(self._values)

    # ------------------------------------------------------------------------------------------------------------------
    def validate(self) -> tuple[bool, list[str]]:
        errors: list[str] = []
        if len(self.source) != self.schema.length:
            errors.append(f"length: ожидалось {self.schema.length}, получено {len(self.source)}")
            return (False, errors)
        for f in self.schema.fields:
            if not f.validate(self.source):
                errors.append(f"{f.name}: invalid")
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
        for f in self.schema.fields:
            lines.append(f"  {f.name:<14} = {self._values[f.name]!r:<20} ({self._raws[f.name].hex(' ')})")
        return "\n".join(lines)


# ======================================================================================================================
