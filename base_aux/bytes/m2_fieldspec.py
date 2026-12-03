from typing import *

from dataclasses import dataclass
from enum import Enum

from base_aux.bytes.m1_codecs import *


# ======================================================================================================================
TYPING__BYTE_FIELD_VALIDATOR = Callable[[tuple[bytes, Any]], bool | NoReturn]


# ======================================================================================================================
@dataclass(frozen=False)    # DONT USE TRUE! cause of __post_init__
class Base_ByteFieldSpec:
    """
    NOTE: not an object for some field
    but just an object for specification of some field!
    """
    name: str
    index: int      # dont delete index!!!
    codec: Base_BytesCodec
    default: Any | None = None

    validator: TYPING__BYTE_FIELD_VALIDATOR = None      # CHECKING FIELD!!! additional user validator TODO: delete???

    IS_CHECKSUM = False
    IS_RAWSTART = False
    IS_RAWSTOP = False

    @property
    def is_payload(self) -> bool:
        return not any([self.IS_CHECKSUM, self.IS_RAWSTART, self.IS_RAWSTOP])

    # ------------------------------------------------------------------------------------------------------------------
    def __post_init__(self):
        if self.default is None:
            self.default = self.codec.blank_value

    # ------------------------------------------------------------------------------------------------------------------
    @property
    def length(self) -> int:
        return self.codec.length

    @property
    def index__next_field(self) -> int:
        return self.index + self.length

    # ------------------------------------------------------------------------------------------------------------------
    def extract_bytes(self, pckg: bytes) -> bytes:
        return pckg[self.index: self.index__next_field]

    # ------------------------------------------------------------------------------------------------------------------
    def decode(self, pckg: bytes) -> Any | NoReturn:
        return self.codec.decode_and_validate(self.extract_bytes(pckg))

    def encode(self, value: Any) -> bytes | NoReturn:
        return self.codec.encode_and_validate(value)

    # ------------------------------------------------------------------------------------------------------------------
    def validate(self, pckg: bytes, raise_exc: bool = None) -> bool:
        try:
            raw: bytes = self.extract_bytes(pckg)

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


# ======================================================================================================================
class ByteFieldSpec_Payload(Base_ByteFieldSpec):
    pass


class ByteFieldSpec_CS(Base_ByteFieldSpec):
    IS_CHECKSUM = True


class ByteFieldSpec_RawStart(Base_ByteFieldSpec):
    IS_RAWSTART = True


class ByteFieldSpec_RawStop(Base_ByteFieldSpec):
    IS_RAWSTOP = True


# ======================================================================================================================
