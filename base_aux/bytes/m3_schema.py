import pytest
from base_aux.bytes.m0_checksum import cs8__atorch_dl24

from base_aux.bytes.m2_fieldspec import *


# ======================================================================================================================
class BytePackageSchema:
    """
    GOAL
    Описание пакета. Создаётся без данных.
    Поля раскладываются по индексам, проверяется отсутствие пересечений и дыр.

    # дыры не допускаем: build_empty должен уметь собрать весь пакет
    """
    cs_func: Callable[[bytes], int] = None

    def __init__(
            self,
            name: str,
            fields: list[Base_ByteFieldSpec],
            cs_func: Callable[[TYPING__BYTES_DRAFT], int] = None
    ) -> None | NoReturn:
        self.name = name
        self.fields: list[Base_ByteFieldSpec] = list(fields)

        if cs_func is not None:
            self.cs_func = cs_func

        self._validate_or_raise__layout()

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

    # ------------------------------------------------------------------------------------------------------------------
    def __str__(self) -> str:
        return f"{self.__class__.__name__}(name={self.name},fields={len(self.fields)},length={self.length})"

    def __repr__(self) -> str:
        return str(self)

    # ------------------------------------------------------------------------------------------------------------------
    def _validate_or_raise__layout(self) -> None | NoReturn:
        cursor: int = 0
        names = set()
        # spans = []
        for field in self.fields:
            # 1=NAMES duplicate ---------------------------------------------
            if field.name in names:
                raise Exc__ParamsInit(f"duplicate field name {field.name!r}")
            names.add(field.name)

            # 2=пересечения недопустимы -------------------------------------
            # spans.append((field.index, field._index__next_field, field.name))
            # spans.sort()
            # for (s1, e1, n1), (s2, e2, n2) in zip(spans, spans[1:]):
            #     if s2 < e1:
            #         raise Exc__ParamsInit(f"fields {n1!r} and {n2!r} overlap: {e1} > {s2}")

            # 3=дыры пока НЕ допустимы - должны быть явно покрыты Unknown-полями
            if field.index != cursor:
                raise Exc__ParamsInit(f"validate {cursor=}!={field.index=} /{field=}")
            else:
                cursor = field._index__next_field

            # 4= -------------------------------------
            # TODO: add check start+payload+cs+stop order

    # ------------------------------------------------------------------------------------------------------------------
    def get_payload__range(self) -> tuple[int, int]:
        start = 0
        finish = self.length

        for field in self.fields:
            if field.IS_RAWSTART:
                start = field._index__next_field
            if field.IS_RAWSTOP or field.IS_CHECKSUM:
                finish = field.index
                break

        # FINAL ---------------------
        return (start, finish)

    # ------------------------------------------------------------------------------------------------------------------
    def get_field(self, name: str) -> Base_ByteFieldSpec | None:
        for field in self.fields:
            if field.name == name:
                return field

        # print(f"{name=} not in fields")

    def get_field__start(self) -> Base_ByteFieldSpec | None:
        for field in self.fields:
            if field.IS_RAWSTART:
                return field

        # print(f"BytesCodec_RawStart not in fields")

    def get_field__stop(self) -> Base_ByteFieldSpec | None:
        for field in self.fields:
            if field.IS_RAWSTOP:
                return field

        # print(f"BytesCodec_RawStop not in fields")

    def get_field__crc(self) -> Base_ByteFieldSpec | None:
        for field in self.fields:
            if field.IS_CHECKSUM:
                return field

        # print(f"BytesCodec_Crc not in fields")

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
    def crc_calc(self, pckg: TYPING__BYTES_DRAFT) -> int:
        result = 0
        if self.cs_func:
            result = self.cs_func(self.get_payload(pckg))
        return result

    def get_payload(self, pckg: TYPING__BYTES_DRAFT) -> bytes:
        payload_range = self.get_payload__range()
        return bytes(pckg)[payload_range[0]: payload_range[1]]


# ======================================================================================================================
class SchemaExamples:
    MONITOR = BytePackageSchema("monitor", cs_func=cs8__atorch_dl24, fields=[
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

        ByteFieldSpec_Payload("time_h", 26, BytesCodec_NumInt(2)),
        ByteFieldSpec_Payload("time_m", 28, BytesCodec_NumInt()),
        ByteFieldSpec_Payload("time_s", 29, BytesCodec_NumInt()),

        ByteFieldSpec_Payload("backlight", 30, BytesCodec_Bool()),
        ByteFieldSpec_Payload("unk", 31, BytesCodec_BytesRaw(4)),

        ByteFieldSpec_CS("checksum", 35, BytesCodec_NumInt()),
    ])
    CMD_REQUEST = BytePackageSchema("cmd_request", [
        ByteFieldSpec_RawStart("rawstart", 0, BytesCodec_BytesRaw(2), [0xB1, 0xB2]),

        ByteFieldSpec_Payload("cmd", 2, BytesCodec_NumInt()),
        ByteFieldSpec_Payload("value", 3, BytesCodec_NumInt(2)),

        ByteFieldSpec_RawStop("rawstop", 5, BytesCodec_BytesRaw(), [0xb6,]),
    ])
    CMD_RESPONCE = BytePackageSchema("cmd_responce", [
        ByteFieldSpec_RawStart("rawstart", 0, BytesCodec_BytesRaw(2), [0xCA, 0xCB]),

        ByteFieldSpec_Payload("value", 2, BytesCodec_NumInt(3)),

        ByteFieldSpec_RawStop("rawstop", 5, BytesCodec_BytesRaw(2), [0xCE, 0xCF]),
    ])


# ----------------------------------------------------------------------------------------------------------------------
def test_1__schema__build_empty():
    victim = SchemaExamples.MONITOR
    print(victim.build_empty())
    assert victim.build_empty() == b'\xff\x55\x01\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x45'

    victim = SchemaExamples.CMD_REQUEST
    print(victim.build_empty())
    assert victim.build_empty() == b'\xb1\xb2\x00\x00\x00\xb6'

    victim = SchemaExamples.CMD_RESPONCE
    print(victim.build_empty())
    assert victim.build_empty() == b'\xca\xcb\x00\x00\x00\xce\xcf'


# ======================================================================================================================
