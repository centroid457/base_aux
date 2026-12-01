from typing import *

from dataclasses import dataclass
from enum import Enum

from base_aux.bytes.m1_codecs import *


# ======================================================================================================================
TYPING__BYTE_FIELD_VALIDATOR = Callable[[tuple[bytes, Any]], bool | NoReturn]


# ======================================================================================================================
class Enum_FieldType(Enum):
    CRC = "CRC"
    RAW = "RAW"
    RAWSTART = "RAWSTART"
    RAWSTOP = "RAWSTOP"


# ======================================================================================================================
@dataclass(frozen=True)
class Base_ByteFieldSpec:
    name: str
    index: int
    codec: Base_BytesCodec
    default: Any | None = None

    validator: TYPING__BYTE_FIELD_VALIDATOR = None      # CHECKING FIELD!!! additional user validator

    # def __post_init__(self):
    #     pass

    # ------------------------------------------------------------------------------------------------------------------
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
    def validate(self, pckg: bytes, raise_exc: bool = None) -> bool:
        try:
            raw: bytes = self._extract_bytes(pckg)

            # validate-1=codec data
            value: Any = self.codec.decode_and_validate(raw)    # raise
            self.codec.encode_and_validate(value)               # raise

            # validate-2=field data
            if self.validator:
                return self.validator((raw, value)) is True     # raise
            else:
                return True

        except Exception as exc:
            if raise_exc:
                raise exc
            return False

    # ------------------------------------------------------------------------------------------------------------------
    @property
    def is_crc(self) -> bool:
        return isinstance(self.codec, BytesCodec_Crc)

    @property
    def is_rawbytes(self) -> bool:
        return bool(self.codec._VALUE__AS_RAW_BYTES)


# ======================================================================================================================
# TODO: apply
# TODO: apply
# TODO: apply
# TODO: apply
class ByteFieldSpec_Crc(Base_ByteFieldSpec): ...

class ByteFieldSpec_Raw(Base_ByteFieldSpec): ...
class ByteFieldSpec_RawStart(ByteFieldSpec_Raw): ...
class ByteFieldSpec_RawStop(ByteFieldSpec_Raw): ...


# ======================================================================================================================
