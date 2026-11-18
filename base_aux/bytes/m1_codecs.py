from typing import *
from abc import ABC, abstractmethod


# ======================================================================================================================
def is__raw_bytes(source: Any) -> bool:
    return isinstance(source, (bytes, bytearray))


def is__int_seq(source: Any) -> bool:
    return isinstance(source, (list, tuple)) and all(isinstance(i, int) and 0 <= i <= 255 for i in source)


# def normalize_bytes(source: Any) -> bytes:
#     pass


# ======================================================================================================================
class Abc_CodecBytes(ABC):
    @abstractmethod
    def decode(self, raw: bytes) -> float | int | str: ...

    @abstractmethod
    def encode(self, value: float | int) -> bytes | NoReturn: ...


# ----------------------------------------------------------------------------------------------------------------------
class Base_CodecBytes(Abc_CodecBytes):
    count: int
    big_endian: bool = True
    scale: int | float | None = None    # devider for raw_value to get expecting scaled value

    @property
    def byteorder(self) -> Literal["little", "big"]:
        return "big" if self.big_endian else "little"

    def encode_any(self, value: Any) -> bytes | NoReturn:
        """
        общий шорткат: сырые байты / list[int] — как есть, иначе encode()
        """
        if is__raw_bytes(value):
            raw = bytes(value)
        elif is__int_seq(value):
            raw = bytes(value)
        else:
            raw = self.encode(value)
        return raw

    def _check__encoded_count(self, raw: bytes) -> None | NoReturn:
        # TODO: DONT FORGET APPLY IT IN ANY ENCODE!!!
        if len(raw) != self.count:
            raise ValueError(f"{self.__class__.__name__}: ожидалось {self.count=} байт, получено {len(raw)} ({raw.hex(':')})")

    def _scaling__to_raw(self, source: int | float | Any) -> int | float | Any:
        if not self.scale or self.scale == 1:
            return source

        return source * self.scale

    def _scaling__from_raw(self, source: int | float | Any) -> int | float | Any:
        if not self.scale or self.scale == 1:
            return source

        return source / self.scale


# ======================================================================================================================
class Base_CodecBytes_Num(Base_CodecBytes):
    def __init__(self, count: int, big_endian: bool = True, scale: int | float | None = None):
        self.count = count
        self.big_endian = big_endian

        self.scale = scale


# ----------------------------------------------------------------------------------------------------------------------
class Base_CodecBytes_Str(Base_CodecBytes):
    def __init__(self, count: int, big_endian: bool = True):
        self.count = count
        self.big_endian: bool = big_endian


# ======================================================================================================================
class CodecBytes_NumRaw(Base_CodecBytes_Num):
    """
    «Без преобразований»: decode → big-endian int (удобно для crc), encode → int в байты.
    Сырые bytes/list[int] и так проходят через encode_any() без вызова encode().

    scale - не используются!
    """
    def decode(self, raw: bytes) -> int:
        return int.from_bytes(raw, self.byteorder) if raw else 0

    def encode(self, value: float | int) -> bytes | NoReturn:
        return int(value).to_bytes(self.count, self.byteorder)


# ----------------------------------------------------------------------------------------------------------------------
class CodecBytes_NumInt(Base_CodecBytes_Num):
    """
    зашифрованное целое число!
    его можно превратить в декодированное float через scale!

    Целое с опциональным scale и byteorder. encode = round(value*scale), decode = raw/scale.
    """
    def decode(self, raw: bytes) -> float | int:
        value_raw = int.from_bytes(raw, self.byteorder) if raw else 0
        return self._scaling__from_raw(value_raw)

    def encode(self, value: float | int) -> bytes | NoReturn:
        # value_unscaled = int(self._scaling__to_raw(value))
        value_unscaled = self._scaling__to_raw(value)

        raw = value_unscaled.to_bytes(self.count, self.byteorder)
        self._check__encoded_count(raw)
        return raw


# ----------------------------------------------------------------------------------------------------------------------
class CodecBytes_NumInt1Frac1(Base_CodecBytes_Num):
    """
    «Целая часть, дробная часть×100» — как float__split_integer_and_fraction.
    Работает при count=2 (hi=целое, lo=дробь×100), порядок задаётся big_endian.
    """
    def decode(self, raw: bytes) -> float:
        part_int = raw[0] if self.big_endian else raw[1]
        part_frac = raw[1] if self.big_endian else raw[0]
        return part_int + part_frac / 100.0

    def encode(self, value: float | int) -> bytes | NoReturn:
        part_int = int(value)
        part_frac = int(round((value - part_int) * 100))
        if not (0 <= part_int <= 255 and 0 <= part_frac <= 255):
            # raise ValueError(f"CodecBytes_IntFrac: {value!r} не влезает в 2 байта")
            raise ValueError(f"{self.__class__.__name__}: не влезает в 2 байта {value!r}")
        return bytes([part_int, part_frac]) if self.big_endian else bytes([part_frac, part_int])


# ======================================================================================================================
