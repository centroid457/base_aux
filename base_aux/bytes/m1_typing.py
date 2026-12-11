from typing import *
from typing import Any

# ======================================================================================================================
TYPING__BYTE_FIELD_VALIDATOR = Callable[[tuple[bytes, Any]], bool | NoReturn]
TYPING__BYTES_DRAFT = bytes | bytearray | list[int] | tuple[int, ...]


# ======================================================================================================================
def is__raw_bytes(source: Any) -> bool:
    return isinstance(source, (bytes, bytearray))


def is__int_seq(source: Any) -> bool:
    return isinstance(source, (list, tuple)) and all(isinstance(i, int) and 0 <= i <= 255 for i in source)


def is__bytes_represented(source: Any) -> bool:
    return is__raw_bytes(source) or is__int_seq(source)


# def normalize_bytes(source: Any) -> bytes:
#     pass


# ======================================================================================================================
