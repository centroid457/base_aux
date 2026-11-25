from typing import *

from dataclasses import dataclass, field
from base_aux.bytes.m1_codecs import *


# ======================================================================================================================
@dataclass
class ByteFieldSpec:
    name: str
    index: int
    codec: Base_BytesCodec
    default: Any = None

    # validator: Callable = None  # TODO: for what???

    def __post_init__(self):
        pass

    @property
    def length(self) -> int:
        return self.codec.length

    @property
    def _index__next_field(self) -> int:
        return self.index + self.length

    # ------------------------------------------------------------------------------------------------------------------
    def _extract_bytes(self, pckg: bytes) -> bytes:
        return pckg[self.index: self._index__next_field]

    # ------------------------------------------------------------------------------------------------------------------
    def decode(self, pckg: bytes) -> Any | NoReturn:
        return self.codec.decode_and_validate(self._extract_bytes(pckg))

    def encode(self, value: Any) -> bytes | NoReturn:
        return self.codec.encode_and_validate(value)

    # ------------------------------------------------------------------------------------------------------------------
    # TODO: FINISH!!! is it really need???
    # TODO: FINISH!!! is it really need???
    # TODO: FINISH!!! is it really need???
    # def check(self, pckg: bytes) -> list[str]:
    #     raw = self._extract_bytes(pckg)
    #     # длина уже проверена extract'ом? нет — проверяем явно
    #     if len(raw) != self.length:
    #         return [f"{self.name}: ожидалось {self.length} байт, получено {len(raw)}"]
    #
    #     v = self.validator
    #     if v is None:
    #         return []
    #     if isinstance(v, int):
    #         return [] if int.from_bytes(raw, "big") == v else [f"{self.name}: ожидалось {v:#04x}, получено {raw.hex()}"]
    #     if isinstance(v, (list, tuple)):
    #         return [] if list(raw) == list(v) else [f"{self.name}: не совпало {raw.hex()}"]
    #     try:
    #         return [] if v(raw) else [f"{self.name}: валидатор не прошёл"]
    #     except Exception as e:
    #         return [f"{self.name}: валидатор бросил {e!r}"]


# ======================================================================================================================
