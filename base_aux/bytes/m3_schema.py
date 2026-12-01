from typing import *
import json

from base_aux.base_values.m3_exceptions import *

from base_aux.bytes.m1_codecs import *
from base_aux.bytes.m2_fieldspec import *


# ======================================================================================================================
def crc__atorch_dl24(payload: bytes) -> int:
    return (sum(payload) ^ 0x44) & 0xFF


# ======================================================================================================================
class BytePackageSchema:
    """
    GOAL
    Описание пакета. Создаётся без данных.
    Поля раскладываются по индексам, проверяется отсутствие пересечений и дыр.

    # дыры не допускаем: build_empty должен уметь собрать весь пакет
    """
    crc_func: Callable[[bytes], int] = None

    def __init__(
            self,
            name: str,
            fields: list[Base_ByteFieldSpec],
            crc_func: Callable[[TYPING__BYTES_DRAFT], int] = None
    ) -> None | NoReturn:
        self.name = name
        self.fields: list[Base_ByteFieldSpec] = list(fields)

        if crc_func is not None:
            self.crc_func = crc_func

        self._validate_or_raise__layout()

    # ------------------------------------------------------------------------------------------------------------------
    def __str__(self) -> str:
        return f"{self.__class__.__name__}(name={self.name},fields={len(self.fields)},length={self.length})"

    def __repr__(self) -> str:
        return str(self)

    # ------------------------------------------------------------------------------------------------------------------
    def _validate_or_raise__layout(self) -> None | NoReturn:
        cursor: int = 0
        names = set()
        for field in self.fields:
            name = field.name
            if name in names:
                raise Exc__ParamsInit(f"validate new {name=} already in {names}")
            names.add(name)

            if field.index != cursor:
                raise Exc__ParamsInit(f"validate {cursor=}!={field.index=} /{field=}")
            else:
                cursor = field._index__next_field

        # TODO: add check start+payload+crc+stop order

    # ------------------------------------------------------------------------------------------------------------------
    def get_payload__range(self) -> tuple[int, int]:
        start = 0
        finish = self.length

        for field in self.fields:
            if field.IS_RAWSTART:
                start = field._index__next_field
            if field.IS_RAWSTOP or field.IS_CRC:
                finish = field.index
                break

        # FINAL ---------------------
        return (start, finish)

    # ------------------------------------------------------------------------------------------------------------------
    def get_field(self, name: str) -> Base_ByteFieldSpec | None:
        for field in self.fields:
            if field.name == name:
                return field

        print(f"{name=} not in fields")

    def get_field__start(self) -> Base_ByteFieldSpec | None:
        for field in self.fields:
            if field.IS_RAWSTART:
                return field

        print(f"BytesCodec_RawStart not in fields")

    def get_field__stop(self) -> Base_ByteFieldSpec | None:
        for field in self.fields:
            if field.IS_RAWSTOP:
                return field

        print(f"BytesCodec_RawStop not in fields")

    def get_field__crc(self) -> Base_ByteFieldSpec | None:
        for field in self.fields:
            if field.IS_CRC:
                return field

        print(f"BytesCodec_Crc not in fields")

    # ------------------------------------------------------------------------------------------------------------------
    @property
    def length(self) -> int:
        return sum((field.length for field in self.fields))

    def __len__(self) -> int:
        return self.length

    # ------------------------------------------------------------------------------------------------------------------
    def __iter__(self) -> Iterable[Base_ByteFieldSpec]:
        yield from self.fields

    # ------------------------------------------------------------------------------------------------------------------
    def build_empty(self) -> bytes:
        """Сборка пакета из default-значений полей fields (или пустых значений кодеков)."""
        # 0=BLANK FULL
        buf = bytearray(self.length)

        # 1=BLANK with DEF values
        for field in self:
            # 1=def value ------------------
            def_value = None
            if field.default is not None:
                def_value = field.default
            elif field.codec.blank_value is not None:
                def_value = field.codec.blank_value

            # 2=raw value ------------------
            raw = field.encode(def_value)
            buf[field.index: field._index__next_field] = raw

        # 2=CRC
        crc_value = self.crc_calc(buf)
        field_crc = self.get_field__crc()
        if crc_value and field_crc:
            crc_bytes = field_crc.encode(crc_value)
            buf[field_crc.index: field_crc._index__next_field] = crc_bytes

        return bytes(buf)

    def crc_calc(self, pckg: TYPING__BYTES_DRAFT) -> int:
        result = 0
        if self.crc_func:
            result = self.crc_func(self.get_payload(pckg))
        return result

    def get_payload(self, pckg: TYPING__BYTES_DRAFT) -> bytes:
        payload_range = self.get_payload__range()
        return bytes(pckg)[payload_range[0]: payload_range[1]]


# ======================================================================================================================
PKG_SCHEMAS__EXAMPLES: list[BytePackageSchema] = [
    BytePackageSchema("monitor", [
        ByteFieldSpec_RawStart("rawstart", 0, BytesCodec_BytesRaw(2), [0xFF, 0x55]),

        ByteFieldSpec_Payload("msg_type", 2, BytesCodec_NumInt(), 1),
        ByteFieldSpec_Payload("dev_type", 3, BytesCodec_NumInt()),

        ByteFieldSpec_Payload("voltage", 4, BytesCodec_NumInt(3)),
        ByteFieldSpec_Payload("current", 7, BytesCodec_NumInt(3)),
        ByteFieldSpec_Payload("power", 10, BytesCodec_NumInt(3)),
        ByteFieldSpec_Payload("power_counter", 13, BytesCodec_NumInt(4)),
        ByteFieldSpec_Payload("price", 17, BytesCodec_NumInt(3)),

        ByteFieldSpec_Payload("frequency", 20, BytesCodec_NumInt(2)),
        ByteFieldSpec_Payload("pfactor", 22, BytesCodec_NumInt(2)),
        ByteFieldSpec_Payload("temp", 24, BytesCodec_NumInt(2)),

        ByteFieldSpec_Payload("h", 26, BytesCodec_NumInt(2)),
        ByteFieldSpec_Payload("m", 28, BytesCodec_NumInt()),
        ByteFieldSpec_Payload("s", 29, BytesCodec_NumInt()),

        ByteFieldSpec_Payload("backlight", 30, BytesCodec_Bool()),

        ByteFieldSpec_Payload("unk1", 31, BytesCodec_NumInt()),
        ByteFieldSpec_Payload("unk2", 32, BytesCodec_NumInt()),
        ByteFieldSpec_Payload("unk3", 33, BytesCodec_NumInt()),
        ByteFieldSpec_Payload("unk4", 34, BytesCodec_NumInt()),

        ByteFieldSpec_Crc("crc", 35, BytesCodec_NumInt()),
    ], crc_func=crc__atorch_dl24),
    BytePackageSchema("cmd_request", [
        ByteFieldSpec_RawStart("rawstart", 0, BytesCodec_BytesRaw(2), [0xB1, 0xB2]),
        ByteFieldSpec_Payload("cmd", 2, BytesCodec_NumInt()),
        ByteFieldSpec_Payload("value", 3, BytesCodec_NumInt(2)),
        ByteFieldSpec_RawStop("rawstop", 5, BytesCodec_BytesRaw(), [0xb6,]),
    ]),
    BytePackageSchema("cmd_responce", [
        ByteFieldSpec_RawStart("rawstart", 0, BytesCodec_BytesRaw(2), [0xCA, 0xCB]),
        ByteFieldSpec_Payload("value", 2, BytesCodec_NumInt(3)),
        ByteFieldSpec_RawStop("rawstop", 5, BytesCodec_BytesRaw(2), [0xCE, 0xCF]),
    ]),
]


# ======================================================================================================================
