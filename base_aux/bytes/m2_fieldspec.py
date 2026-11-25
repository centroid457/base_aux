from typing import *

from dataclasses import dataclass, field
from base_aux.bytes.m1_codecs import *


# ======================================================================================================================
@dataclass
class FieldSpec:
    name: str
    index: int
    length: int = 1
    codec_cls: type[Base_CodecBytes] = CodecBytes_BytesRaw
    codec_kwargs: dict[str, Any] = field(default_factory=dict)
    validator: Callable = None
    default: Any = None

    def __post_init__(self):
        if "length" in self.codec_kwargs:
            raise Exc__ParamsInit("length задаётся в FieldSpec, не в codec_kwargs")
        self.codec = self.codec_cls(length=self.length, **self.codec_kwargs)

    @property
    def _index__next_field(self) -> int:
        return self.index + self.length

    # ------------------------------------------------------------------------------------------------------------------
    def _extract_bytes(self, source: bytes) -> bytes:
        return source[self.index: self._index__next_field]

    # ------------------------------------------------------------------------------------------------------------------
    def decode(self, source: bytes) -> Any | NoReturn:
        return self.codec.decode_and_validate(self._extract_bytes(source))

    def encode(self, value: Any) -> bytes | NoReturn:
        return self.codec.encode_and_validate(value)

    # ------------------------------------------------------------------------------------------------------------------
    # TODO: FINISH!!!
    # TODO: FINISH!!!
    # TODO: FINISH!!!
    def check(self, source: bytes) -> list[str]:
        raw = self._extract_bytes(source)
        # длина уже проверена extract'ом? нет — проверяем явно
        if len(raw) != self.length:
            return [f"{self.name}: ожидалось {self.length} байт, получено {len(raw)}"]
        v = self.validator
        if v is None:
            return []
        if isinstance(v, int):
            return [] if int.from_bytes(raw, "big") == v else [f"{self.name}: ожидалось {v:#04x}, получено {raw.hex()}"]
        if isinstance(v, (list, tuple)):
            return [] if list(raw) == list(v) else [f"{self.name}: не совпало {raw.hex()}"]
        try:
            return [] if v(raw) else [f"{self.name}: валидатор не прошёл"]
        except Exception as e:
            return [f"{self.name}: валидатор бросил {e!r}"]


# ======================================================================================================================
