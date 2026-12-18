from typing import *
import re
import struct
from dataclasses import dataclass

from base_aux.bytes.d2_layout.m0_typing import TYPING__VALUE_DECODED__DRAFT, TYPING__VALUE_DECODED__FINAL


# ======================================================================================================================
@dataclass
class ByteField:
    # TODO: add offset!!! to add direct clear check package!!! and parce field without layout
    name: str
    fmt: str     # с префиксом '<'/'>' или без (=> глобальный BE)

    default_decoded: TYPING__VALUE_DECODED__FINAL = None

    # used only in pkgLayout!!!
    cs_skip: bool | None = None
    cs_func: Callable[[bytes], int] | None = None

    DEFAULT_BIGENDIAN = True

    def __post_init__(self):
        """
        GOAL
        reinit+validate default
        """
        self.init__validate()
        self.init__default_validate(self.default_decoded)

    def init__validate(self) -> None | NoReturn:
        # 1=NAME
        if self.name.startswith("_"):
            raise Exception(f"{self.name=} cant use in namedtuple!")

        # 2=FMT
        if not self.fmt:
            raise Exception(f"{self.fmt=} blank!")

        counter_found = re.search(r'\d+\D', self.fmt)
        if counter_found and not self.fmt.endswith("s"):
            raise Exception(f"{self.fmt=} counter only for S!")

        # 3=CS
        if self.cs_skip is None and self.cs_func is not None:
            self.cs_skip = True

        if not self.cs_skip and self.cs_func is not None:
            raise Exception(f"BOTH! {self.cs_skip=}/{self.cs_func=}")

    def init__default_validate(self, decoded: TYPING__VALUE_DECODED__DRAFT = None) -> None | NoReturn:
        if decoded is None:
            if self.fmt_with_byteorder.endswith('s'):
                decoded = b''    # in <s> fmt it would extended by \x00 in pack()!
            else:
                decoded = 0

        self.default_decoded = decoded

        # fmt + value in fmt!
        _encoding_default_is_ok__or_raise = bool(self.default_encoded)

    # ------------------------------------------------------------------------------------------------------------------
    @property
    def fmt_with_byteorder(self) -> str:
        # если префикса нет — подставляем глобальный (или всегда '>')
        if self.fmt[0] in '@=<>!':
            return self.fmt
        else:
            if self.DEFAULT_BIGENDIAN:
                return f'>{self.fmt}'
            else:
                return f'<{self.fmt}'

    @property
    def length(self) -> int:
        return struct.calcsize(self.fmt_with_byteorder)

    @property
    def default_encoded(self) -> bytes | NoReturn:
        return self.encode()

    @property
    def is_checksum(self) -> bool:
        return self.cs_func is not None

    # ------------------------------------------------------------------------------------------------------------------
    def encode(self, source: Any | None = None) -> bytes:
        source = source if source is not None else self.default_decoded
        return struct.pack(self.fmt_with_byteorder, source)

    def decode(self, source: bytes | None = None) -> int | float | bytes | NoReturn:
        if source is None:
            return self.default_decoded
        return struct.unpack(self.fmt_with_byteorder, source)[0]


# ======================================================================================================================
class ByteFieldBE(ByteField):
    DEFAULT_BIGENDIAN = True


class ByteFieldLE(ByteField):
    DEFAULT_BIGENDIAN = False


# ======================================================================================================================
