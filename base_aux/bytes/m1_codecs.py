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
    def _encode(self, value: float | int) -> bytes | NoReturn: ...

    @abstractmethod
    def _validate_inits_or_raise(self) -> None | NoReturn: ...


# ----------------------------------------------------------------------------------------------------------------------
class Base_CodecBytes(Abc_CodecBytes):
    count: int
    big_endian: bool = True
    scale: int | float | None = None    # devider for raw_value to get expecting scaled value

    def __init__(self, *, count: int, big_endian: bool = True, scale: int | float | None = None) -> None | NoReturn:
        self.count = count
        self.big_endian = big_endian
        self.scale = scale
        if self.scale is not None and self.scale <= 0:
            raise ValueError(f"{self.__class__.__name__}: scale некорректен /{self.scale=}")

        self._validate_inits_or_raise()

    # ------------------------------------------------------------------------------------------------------------------
    @property
    def byteorder(self) -> Literal["little", "big"]:
        return "big" if self.big_endian else "little"

    def encode_any(self, value: Any) -> bytes | NoReturn:
        """
        общий шорткат: сырые байты / list[int] — как есть, иначе _encode()
        """
        if is__raw_bytes(value):
            raw = bytes(value)
        elif is__int_seq(value):
            raw = bytes(value)
        else:
            raw = self._encode(value)
        self._check__encoded_count(raw)
        return raw

    # ------------------------------------------------------------------------------------------------------------------
    def _check__encoded_count(self, raw: bytes) -> None | NoReturn:
        if len(raw) != self.count:
            raise ValueError(f"{self.__class__.__name__}: ожидалось {self.count=} байт, получено {len(raw)} ({raw.hex(':')})")

    # ------------------------------------------------------------------------------------------------------------------
    @property
    def scale_is_used(self) -> bool:
        if self.scale and self.scale != 1:
            return True
        else:
            return False

    def _scaling__to_raw(self, source: int | float | Any) -> int | float | Any:
        if not self.scale_is_used:
            return source

        return source * self.scale

    def _scaling__from_raw(self, source: int | float | Any) -> int | float | Any:
        if not self.scale_is_used:
            return source

        return source / self.scale

    # ------------------------------------------------------------------------------------------------------------------
    def _validate_inits_or_raise(self) -> None | NoReturn: pass

    def decode(self, raw: bytes) -> float | int:
        value_raw = int.from_bytes(raw, self.byteorder) if raw else 0
        return self._scaling__from_raw(value_raw)

    def _encode(self, value: float | int) -> bytes | NoReturn:
        # SELECT LOGIC --------------------------------------------
        # value=5.1, scale=10 → _scaling__to_raw вернёт 51.00000000000001 (float),
        # и .to_bytes упадёт с AttributeError.
        # В закомментированной строке было int(...) — её и надо вернуть, но с округлением, а не int()
        # (иначе 5.19*100 = 518.9999… → 518, что неверно)

        # value_unscaled = self._scaling__to_raw(value)   # BAD!
        # value_unscaled = int(self._scaling__to_raw(value))    # NOT ENAUGH!!!
        value_unscaled = int(round(self._scaling__to_raw(value)))   # BEST!
        # SELECT LOGIC --------------------------------------------

        raw = value_unscaled.to_bytes(self.count, self.byteorder)
        return raw


# ======================================================================================================================
class CodecBytes_NumRaw(Base_CodecBytes):
    """
    «Без преобразований»: decode → big-endian int (удобно для crc), _encode → int в байты.
    Сырые bytes/list[int] и так проходят через encode_any() без вызова _encode().

    scale - не используются!
    """
    def _validate_inits_or_raise(self) -> None | NoReturn:
        if self.scale_is_used:
            raise ValueError(f"{self.__class__.__name__}: scale не поддерживается/{self.scale=}")


# ----------------------------------------------------------------------------------------------------------------------
class CodecBytes_NumInt(Base_CodecBytes):
    """
    зашифрованное целое число!
    его можно превратить в декодированное float через scale!

    Целое с опциональным scale и byteorder. _encode = round(value*scale), decode = raw/scale.
    """
    pass


# ----------------------------------------------------------------------------------------------------------------------
class CodecBytes_NumInt1Frac1(Base_CodecBytes):
    """
    «Целая часть, дробная часть×100» — как float__split_integer_and_fraction.
    Работает при count=2 (hi=целое, lo=дробь×100), порядок задаётся big_endian.
    """
    def _validate_inits_or_raise(self) -> None | NoReturn:
        if self.count != 2:
            raise ValueError(f"{self.__class__.__name__}: поддерживает только count=2/{self.count=}")

        if self.scale_is_used:
            raise ValueError(f"{self.__class__.__name__}: scale не поддерживается/{self.scale=}")

    def decode(self, raw: bytes) -> float:
        part_int = raw[0] if self.big_endian else raw[1]
        part_frac = raw[1] if self.big_endian else raw[0]
        return part_int + part_frac / 100.0

    def _encode(self, value: float | int) -> bytes | NoReturn:
        part_int = int(value)
        part_frac = int(round((value - part_int) * 100))
        if not (0 <= part_int <= 255 and 0 <= part_frac <= 255):
            # raise ValueError(f"CodecBytes_IntFrac: {value!r} не влезает в 2 байта")
            raise ValueError(f"{self.__class__.__name__}: не влезает в 2 байта {value!r}")

        raw = bytes([part_int, part_frac]) if self.big_endian else bytes([part_frac, part_int])
        return raw


# ======================================================================================================================
