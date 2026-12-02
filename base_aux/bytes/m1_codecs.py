from typing import *
from abc import ABC, abstractmethod

from functools import wraps
import struct

from base_aux.base_values.m3_exceptions import *


# ======================================================================================================================
class Exc__BytesRepresented(Base_Exc):
    pass


class Exc__ParamsInit(Base_Exc):
    pass


class Exc__BytesLength(Base_Exc):
    pass


class Exc__DataValidate(Base_Exc):
    pass


# ======================================================================================================================
TYPING__BYTES_DRAFT = bytes | bytearray | list[int] | tuple[int, ...]


def is__raw_bytes(source: Any) -> bool:
    return isinstance(source, (bytes, bytearray))


def is__int_seq(source: Any) -> bool:
    return isinstance(source, (list, tuple)) and all(isinstance(i, int) and 0 <= i <= 255 for i in source)


def is__bytes_represented(source: Any) -> bool:
    return is__raw_bytes(source) or is__int_seq(source)


# def normalize_bytes(source: Any) -> bytes:
#     pass


# ======================================================================================================================
def decor__validate_or_raise__param__strict_decoder(func: Callable) -> Callable:
    """
    Для _decode: гарантирует, что raw — bytes-представление, иначе Raise!
    и передаёт в функцию уже нормализованный bytes.
    """
    @wraps(func)
    def wrapper(self, raw: Any, *args, **kwargs):
        if not is__bytes_represented(raw):
            raise Exc__BytesRepresented(f"{func.__name__}:is__bytes_represented=FALSE/{raw=}")
        raw_bytes: bytes = bytes(raw)
        return func(self, raw_bytes, *args, **kwargs)

    return wrapper


# ----------------------------------------------------------------------------------------------------------------------
def decor__validate_or_raise__param__strict_encoder(func: Callable) -> Callable:
    """
    Для _encode: гарантирует, что value НЕ является bytes-представлением
    Ничего не преобразует.
    """
    @wraps(func)
    def wrapper(self, value: Any, *args, **kwargs):
        self._validate_or_raise__encoder_param(value)
        return func(self, value, *args, **kwargs)

    return wrapper


# ======================================================================================================================
class Abc_BytesCodec(ABC):
    @abstractmethod
    @decor__validate_or_raise__param__strict_decoder
    def _decode_strict(self, raw: TYPING__BYTES_DRAFT) -> float | int | str | bool | NoReturn: ...

    @abstractmethod
    @decor__validate_or_raise__param__strict_encoder
    def _encode_strict(self, value: float | int | str | bool | Any) -> bytes | NoReturn: ...

    @abstractmethod
    def _validate_or_raise__inits(self) -> None | NoReturn: ...

    @abstractmethod
    def _validate_or_raise__encoder_param(self, value: Any) -> None | NoReturn: ...


# ----------------------------------------------------------------------------------------------------------------------
class Base_BytesCodec(Abc_BytesCodec):
    DEFAULT_LENGTH: int = 1
    length: int
    big_endian: bool = True
    multiplier: int | float = 1    # multiplier for raw_value to get expecting scaled value
    # TODO: move multiplyer into field??? or keep here?

    DEFAULT_BLANK_VALUE: Any = 0
    blank_value: Any

    _VALUE__IS_RAW_BYTES: bool = None

    def __init__(self, length: int = None, *, big_endian: bool = None, multiplier: int | float | None = None, blank_value: Any = None) -> None | NoReturn:
        # ----------------------------------
        if length is not None:
            self.length = length
        else:
            self.length = self.DEFAULT_LENGTH

        if not isinstance(self.length, int) or self.length < 1:
            raise Exc__ParamsInit(f"{self.length=}")

        # ----------------------------------
        if big_endian is not None:
            self.big_endian = big_endian

        # ----------------------------------
        if multiplier is not None:
            self.multiplier = multiplier
        if not isinstance(self.multiplier, (int, float)) or self.multiplier <= 0:
            raise Exc__ParamsInit(f"multiplier некорректен/{self.multiplier=}")

        # ----------------------------------
        if blank_value is not None:
            self.blank_value = blank_value
        else:
            self.blank_value = self.DEFAULT_BLANK_VALUE

        # ----------------------------------
        self._init_fix()
        self._validate_or_raise__inits()

    # USER -------------------------------------------------------------------------------------------------------------
    def decode_and_validate(self, source: TYPING__BYTES_DRAFT) -> float | int | str | bool | NoReturn:
        if is__bytes_represented(source):
            raw = bytes(source)
            self.validate_or_raise__raw_len(raw)
            return self._decode_strict(raw)
        else:
            raise Exc__BytesRepresented(f"is__bytes_represented=FALSE/{source=}")

    def encode_and_validate(self, source: Any) -> bytes | NoReturn:
        """
        GOAL
        enter point to apply value for encoding - placing in package!
        we need ability to use direct encoded bytes or decoded value without thinking!
        """
        if is__bytes_represented(source) and not self._VALUE__IS_RAW_BYTES:   # don't replace this logic!!! thing good before!
            raw = bytes(source)
        else:
            raw = self._encode_strict(source)
        self.validate_or_raise__raw_len(raw)
        return raw

    # ------------------------------------------------------------------------------------------------------------------
    @property
    def byteorder(self) -> Literal["little", "big"]:
        return "big" if self.big_endian else "little"

    # ------------------------------------------------------------------------------------------------------------------
    def validate_or_raise__raw_len(self, raw: TYPING__BYTES_DRAFT) -> None | NoReturn:
        """
        NOTE
        place it only in decode_and_validate!/cencode_ANY!!!
        """
        if len(raw) != self.length:
            raise Exc__BytesLength(f"ожидалось {self.length=} байт, получено {len(raw)=}/({raw.hex(':')})")

    # ------------------------------------------------------------------------------------------------------------------
    @property
    def is_multiplier_used(self) -> bool:
        if isinstance(self.multiplier, (int, float)) and self.multiplier > 0 and self.multiplier != 1:
            return True
        else:
            return False

    def _scale__from_raw(self, source: int | float | Any) -> int | float | Any:
        if not self.is_multiplier_used:
            return source

        return source * self.multiplier

    def _scale__to_raw(self, source: int | float | Any) -> int | float | Any:
        if not self.is_multiplier_used:
            return source

        return source / self.multiplier

    # NEW CLASS --------------------------------------------------------------------------------------------------------
    def _init_fix(self) -> None:
        pass

    def _validate_or_raise__inits(self) -> None | NoReturn:
        self._validate_or_raise__encoder_param(self.blank_value)

    def _validate_or_raise__encoder_param(self, value) -> None | NoReturn:
        if is__bytes_represented(value):
            raise Exc__DataValidate(f"is__bytes_represented TRUE! {value=}")

    # ------------------------------------------------------------------------------------------------------------------
    @decor__validate_or_raise__param__strict_decoder
    def _decode_strict(self, raw: TYPING__BYTES_DRAFT) -> float | int:
        value_int = int.from_bytes(raw, self.byteorder) if raw else 0
        return self._scale__from_raw(value_int)

    @decor__validate_or_raise__param__strict_encoder
    def _encode_strict(self, value: float | int) -> bytes | NoReturn:
        # SELECT LOGIC --------------------------------------------
        # value=5.1, multiplier=10 → _scaling__to_raw вернёт 51.00000000000001 (float),
        # и .to_bytes упадёт с AttributeError.
        # В закомментированной строке было int(...) — её и надо вернуть, но с округлением, а не int()
        # (иначе 5.19*100 = 518.9999… → 518, что неверно)

        # value_unscaled = self._scaling__to_raw(value)   # BAD!
        # value_unscaled = int(self._scaling__to_raw(value))    # NOT ENAUGH!!!
        value_unscaled = int(round(self._scale__to_raw(value)))   # BEST!
        # SELECT LOGIC --------------------------------------------
        try:
            raw = value_unscaled.to_bytes(self.length, self.byteorder)
        except Exception as exc:
            raise Exc__DataValidate(f"{exc!r}")
        return raw

    # todo: add it!
    # todo: add it!
    # todo: add it!
    def validate_source(self): pass
    def validate1_raw(self): pass
    def validate2_value(self): pass


# ======================================================================================================================
class BytesCodec_UInt(Base_BytesCodec):
    """
    зашифрованное целое число!
    его можно превратить в декодированное float через multiplier!
    """
    DEFAULT_BLANK_VALUE = 0

    def _validate_or_raise__encoder_param(self, value) -> None | NoReturn:
        if not isinstance(value, (int, float)):
            raise Exc__DataValidate(f"int! {value!r}")
        if value < 0:
            raise Exc__DataValidate(f"positive only! {value!r}")


# ======================================================================================================================
class BytesCodec_Raw(Base_BytesCodec):
    """
    «Без преобразований»
    значения являются bytes
    """
    DEFAULT_BLANK_VALUE = b'\x00'
    _VALUE__IS_RAW_BYTES = True

    def _init_fix(self) -> None:
        # NORMALIZE blank_value!
        if len(self.blank_value) != self.length:
            self.blank_value = self._fit_to_length(self.blank_value)

    def _fit_to_length(self, value: bytes) -> bytes:
        value = bytes(value)
        if len(value) != self.length:
            value_bytes__len_extended = value * self.length
            value_bytes__len_normolised = value_bytes__len_extended[:self.length]
            result = value_bytes__len_normolised
        else:
            result = value
        return result

    def _validate_or_raise__inits(self) -> None | NoReturn:
        if self.is_multiplier_used:
            raise Exc__ParamsInit(f"multiplier не поддерживается/{self.multiplier=}")
        if not self.big_endian:
            raise Exc__ParamsInit(f"only True!/{self.big_endian=}")

        self._validate_or_raise__encoder_param(self.blank_value)

    def _validate_or_raise__encoder_param(self, value) -> None | NoReturn:
        bytes_represented = is__bytes_represented(value)
        if not bytes_represented:
            raise Exc__DataValidate(f"True! {bytes_represented=}/{value!r}")
        # if len(value) != self.length: # no need here! use in encoder_check!
        #     raise Exc__DataValidate(f"{self.length=}/{value!r}")

    # ------------------------------------------------------------------------------------------------------------------
    @decor__validate_or_raise__param__strict_decoder
    def _decode_strict(self, raw: TYPING__BYTES_DRAFT) -> bytes:
        return bytes(raw)

    @decor__validate_or_raise__param__strict_encoder
    def _encode_strict(self, value: TYPING__BYTES_DRAFT) -> bytes | NoReturn:
        return bytes(value)


# ----------------------------------------------------------------------------------------------------------------------
class BytesCodec_RawFill(BytesCodec_Raw):
    """
    GOAL
    mainly fill field by one byte like 0 or 255!
    same as Clear or blank field.

    TRY not to use def_value and encoding_value larger then one byte!
    """
    @decor__validate_or_raise__param__strict_encoder
    def _encode_strict(self, value: TYPING__BYTES_DRAFT) -> bytes | NoReturn:
        return self._fit_to_length(value)


class BytesCodec_RawFill_00(BytesCodec_RawFill):
    DEFAULT_BLANK_VALUE = b'\x00'


class BytesCodec_RawFill_FF(BytesCodec_RawFill):
    DEFAULT_BLANK_VALUE = b'\xFF'


# ======================================================================================================================
class BytesCodec_Bool(Base_BytesCodec):
    """
    NOTE: length could be ANY!!! not always 1!!!
    """
    DEFAULT_BLANK_VALUE = False

    def _validate_or_raise__inits(self) -> None | NoReturn:
        # if self.length != 1: you can use any length!
        if self.is_multiplier_used:
            raise Exc__ParamsInit(f"multiplier не поддерживается/{self.multiplier=}")

        self._validate_or_raise__encoder_param(self.blank_value)

    # ------------------------------------------------------------------------------------------------------------------
    @decor__validate_or_raise__param__strict_decoder
    def _decode_strict(self, raw: TYPING__BYTES_DRAFT) -> bool:
        return super()._decode_strict(raw) != 0

    @decor__validate_or_raise__param__strict_encoder
    def _encode_strict(self, value: bool | int | Any) -> bytes | NoReturn:
        value_bool = bool(value)
        value_int = int(value_bool)
        return super()._encode_strict(value_int)


# ======================================================================================================================
class BytesCodec_Float_255F99(Base_BytesCodec):
    """
    NumFloat_255F99 — это не float в смысле IEEE 754, а fixed-point: int + frac/100, оба поля беззнаковые байты.
    То есть «unsigned» относится к составным частям, а не к самому числу.

    «Целая часть, дробная часть×100» — как float__split_integer_and_fraction.
    Работает при length=2 (hi=целое, lo=дробь×100), порядок задаётся big_endian.

    NOTE: one byte for each part and fractional part limited by two decimal positions!
        0 <= part_INT <= 255
        0 <= part_FRAC <= 99
    """
    DEFAULT_LENGTH = 2
    DEFAULT_BLANK_VALUE = 0.0
    length: int = 2

    # ------------------------------------------------------------------------------------------------------------------
    def _validate_or_raise__inits(self) -> None | NoReturn:
        if self.length != self.DEFAULT_LENGTH:
            raise Exc__ParamsInit(f"поддерживает только length=2/{self.length=}")

        if self.is_multiplier_used:
            raise Exc__ParamsInit(f"multiplier не поддерживается/{self.multiplier=}")

        self._validate_or_raise__encoder_param(self.blank_value)

    def _validate_or_raise__encoder_param(self, value) -> None | NoReturn:
        if not isinstance(value, (int, float)):
            raise Exc__DataValidate(f"int/float! {value!r}")
        if value < 0:
            raise Exc__DataValidate(f"positive only! {value!r}")
        if round(float(value), 2) > 255.99:
            raise Exc__DataValidate(f"<255.99! {value!r}")

    # ------------------------------------------------------------------------------------------------------------------
    @decor__validate_or_raise__param__strict_decoder
    def _decode_strict(self, raw: TYPING__BYTES_DRAFT) -> float | NoReturn:
        self.validate_or_raise__raw_len(raw)   # very need here!!!

        part_int = raw[0] if self.big_endian else raw[1]
        part_frac = raw[1] if self.big_endian else raw[0]
        if part_frac > 99:
            raise Exc__DataValidate(f"некорректное значение part_frac<=99! {part_int!r}/{part_frac!r}")

        return part_int + part_frac / 100

    @decor__validate_or_raise__param__strict_encoder
    def _encode_strict(self, value: float | int) -> bytes | NoReturn:
        # 1=at FIRST ROUND!!!
        value = round(float(value), 2)

        # 2=split
        part_int = int(value)
        part_frac = int((value - part_int) * 100)

        if not (0 <= part_int <= 255 and 0 <= part_frac <= 99):
            raise Exc__DataValidate(f"не влезает в 2 байта {value!r}")

        raw = bytes([part_int, part_frac]) if self.big_endian else bytes([part_frac, part_int])
        return raw


# ----------------------------------------------------------------------------------------------------------------------
class BytesCodec_AsciiPrintable(Base_BytesCodec):
    """
    NO TABS!
    NO NEW LINES!!!
    ONLY DATA IN PCKG FIELD!!!
    """
    DEFAULT_BLANK_VALUE = ""
    ljust: bool = True
    blank_byte: bytes = b"\x00"

    def __init__(self, *args, ljust: bool | Any = None, blank_byte: TYPING__BYTES_DRAFT = None, **kwargs) -> None | NoReturn:
        if ljust is not None:
            self.ljust = bool(ljust)
        if blank_byte is not None:
            self.blank_byte = bytes(blank_byte)

        super().__init__(*args, **kwargs)

    # ------------------------------------------------------------------------------------------------------------------
    def _validate_or_raise__inits(self) -> None | NoReturn:
        if self.is_multiplier_used:
            raise Exc__ParamsInit(f"{self.multiplier=}")
        if not isinstance(self.ljust, bool):
            raise Exc__ParamsInit(f"{self.ljust=}")
        if not isinstance(self.blank_byte, bytes) or len(self.blank_byte) != 1:
            raise Exc__ParamsInit(f"{self.blank_byte=}")
        self._validate_or_raise__encoder_param(self.blank_value)

    def _validate_or_raise__encoder_param(self, value) -> None | NoReturn:
        if not isinstance(value, str):
            raise Exc__DataValidate(f"str!/{value=}")

    # ------------------------------------------------------------------------------------------------------------------
    @decor__validate_or_raise__param__strict_decoder
    def _decode_strict(self, raw: TYPING__BYTES_DRAFT) -> str:
        raw = bytes(raw).strip(self.blank_byte)
        if not self._check__printable_ascii(raw):
            raise Exc__DataValidate(f"ожидаем только печатные символы/{raw!r}")
        return raw.decode(errors='replace')

    @decor__validate_or_raise__param__strict_encoder
    def _encode_strict(self, value: str) -> bytes | NoReturn:
        result_direct: bytes = value.encode(errors='replace')
        if self.ljust:
            result = result_direct.ljust(self.length, self.blank_byte)
        else:
            result = result_direct.rjust(self.length, self.blank_byte)
        return result

    def _check__printable_ascii(self, raw: TYPING__BYTES_DRAFT) -> bool:
        """
        isprintable() считает печатным неразрывный пробел \xa0, а диапазон 0x20–0x7E — нет).

        обычно «печатные ASCII»: от пробела (0x20) до тильды (0x7E). Сюда входят цифры, латиница (строчная/заглавная), знаки препинания и спецсимволы (! " # $ % & ' ( ) * + , - . / : ; < = > ? @ [ \ ] ^ _ { | } ~`)
        """
        # var-1=---------------
        # return s.isprintable() and s.isascii()    для строки

        # var-2=---------------
        # try:
        #     s = raw.decode('ascii')
        # except UnicodeDecodeError:
        #     return False
        # return s.isprintable()

        # var-3=---------------
        return all(0x20 <= i <= 0x7E for i in raw)


# ======================================================================================================================
class BytesCodec_SInt(Base_BytesCodec):
    """
    знаковое целое (two's complement / дополнительный код).
    в отличие от UInt допускает отрицательные значения.
    диапазон для length=N: [-2^(8N-1), 2^(8N-1)-1]

    len	бит мин	            макс	        hex (min / max)
    1	8	-128	        127	            0x80 / 0x7F
    2	16	-32_768	        32_767	        0x8000 / 0x7FFF
    3	24	-8_388_608	    8_388_607	    0x800000 / 0xFFFFFF→0x7FFFFF
    4	32	-2_147_483_648	2_147_483_647	0x80000000 / 0x7FFFFFFF

    NOTE: multiplier поддерживается — scaling работает как у Base_BytesCodec.
    """
    DEFAULT_BLANK_VALUE = 0

    def _validate_or_raise__encoder_param(self, value) -> None | NoReturn:
        if not isinstance(value, (int, float)):
            raise Exc__DataValidate(f"int/float! {value!r}")
        # if isinstance(value, float) and not value.is_integer():
        #     # вообще-то scaling применяется в _encode_strict, здесь только диапазон
        #     pass
        # проверка диапазона — после scaling в _encode_strict, тут только грубая проверка типа
        # (диапазон зависит от length, см. _encode_strict)

    # ------------------------------------------------------------------------------------------------------------------
    @decor__validate_or_raise__param__strict_decoder
    def _decode_strict(self, raw: TYPING__BYTES_DRAFT) -> float | int:
        value_int = int.from_bytes(raw, self.byteorder, signed=True) if raw else 0
        return self._scale__from_raw(value_int)

    @decor__validate_or_raise__param__strict_encoder
    def _encode_strict(self, value: float | int) -> bytes | NoReturn:
        value_unscaled = int(round(self._scale__to_raw(value)))
        try:
            raw = value_unscaled.to_bytes(self.length, self.byteorder, signed=True)
        except Exception as exc:
            raise Exc__DataValidate(f"{exc!r}")
        return raw


# ======================================================================================================================
class _BytesCodec_Float_IEEE754(Base_BytesCodec):
    """
    DONT USE DIRECT!!! use only derivatives - without lengthe1!

    IEEE 754 binary16/32/64 — "настоящий" float.
    length=2 -> binary16 (half),   length=4 -> binary32 (single),   length=8 -> binary64 (double).

    NOTE: multiplier не поддерживается (float уже сам по себе масштабируемый).
    NOTE: big_endian поддерживается (network order / little order).
    """
    DEFAULT_LENGTH = 2
    DEFAULT_BLANK_VALUE = 0.0
    _FMT__BY_LENGTH = {2: "e", 4: "f", 8: "d"}    # struct: e=half, f=single, d=double

    def _validate_or_raise__inits(self) -> None | NoReturn:
        if self.length != self.DEFAULT_LENGTH:
            raise Exc__ParamsInit(f"только {self.DEFAULT_LENGTH=}/{self.length=}")
        if self.length not in self._FMT__BY_LENGTH:
            raise Exc__ParamsInit(f"length 2/4/8!{self.length=}")
        if self.is_multiplier_used:
            raise Exc__ParamsInit(f"multiplier не поддерживается/{self.multiplier=}")

        self._validate_or_raise__encoder_param(self.blank_value)

    def _validate_or_raise__encoder_param(self, value) -> None | NoReturn:
        if not isinstance(value, (int, float)):
            raise Exc__DataValidate(f"int/float! {value!r}")

    # ------------------------------------------------------------------------------------------------------------------
    @property
    def _struct_prefix(self) -> str:
        # big-endian -> ">" , little -> "<"
        return ">" if self.big_endian else "<"

    @property
    def _struct_fmt(self) -> str:
        return self._struct_prefix + self._FMT__BY_LENGTH[self.length]

    # ------------------------------------------------------------------------------------------------------------------
    @decor__validate_or_raise__param__strict_decoder
    def _decode_strict(self, raw: TYPING__BYTES_DRAFT) -> float:
        self.validate_or_raise__raw_len(raw)
        return struct.unpack(self._struct_fmt, bytes(raw))[0]

    @decor__validate_or_raise__param__strict_encoder
    def _encode_strict(self, value: float | int) -> bytes | NoReturn:
        try:
            raw = struct.pack(self._struct_fmt, float(value))
        except Exception as exc:
            raise Exc__DataValidate(f"{exc!r}")
        return raw


# ----------------------------------------------------------------------------------------------------------------------
class BytesCodec_Float16_IEEE754(_BytesCodec_Float_IEEE754):
    DEFAULT_LENGTH = 2


class BytesCodec_Float32_IEEE754(_BytesCodec_Float_IEEE754):
    DEFAULT_LENGTH = 4


class BytesCodec_Float64_IEEE754(_BytesCodec_Float_IEEE754):
    DEFAULT_LENGTH = 8


# ======================================================================================================================
