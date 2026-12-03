import pytest
from base_aux.base_lambdas.m1_lambda import *

from base_aux.bytes.m0_checksum import sum8__xor44__atorch_dl24
from base_aux.bytes.m2_fieldspec import *


# ======================================================================================================================
class BytePackageLayout:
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
    def build(self, **kwargs: Any) -> bytes | NoReturn:
        """Сборка пакета из default-значений полей fields (или пустых значений кодеков)."""
        # 0=BLANK FULL
        result = bytearray(self.length)

        if not set(kwargs).issubset(set(self.field_names)):
            raise Exc__WrongUsage(f"field_names {kwargs} out of layout {self.field_names}")

        # 1=insert values
        for field in self:
            # 1=value ------------------
            if field.name in kwargs:
                value = kwargs.pop(field.name)
            else:
                value = field.default

            # 2=raw value ------------------
            raw = field.encode(value)
            result[field.index: field.index__next_field] = raw

        # 2=CS make manually
        cs_value = self.cs_calc(result)
        cs_field = self.get_field__cs()
        if cs_field:
            cs_bytes = cs_field.encode(cs_value)
            result[cs_field.index: cs_field.index__next_field] = cs_bytes

        return bytes(result)

    # ------------------------------------------------------------------------------------------------------------------
    @property
    def field_names(self) -> list[str]:
        return [field.name for field in self]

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
                cursor = field.index__next_field

            # 4= -------------------------------------
            # TODO: add check start+payload+cs+stop order

    # ------------------------------------------------------------------------------------------------------------------
    def get_payload__range(self) -> tuple[int, int]:
        start = 0
        finish = self.length

        for field in self.fields:
            if field.IS_RAWSTART:
                start = field.index__next_field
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

    def get_field__cs(self) -> Base_ByteFieldSpec | None:
        for field in self.fields:
            if field.IS_CHECKSUM:
                return field

        # print(f"BytesCodec_CS not in fields")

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
    def cs_calc(self, pckg: TYPING__BYTES_DRAFT) -> int:
        result = 0
        if self.cs_func:
            result = self.cs_func(self.get_payload(pckg))
        return result

    def get_payload(self, pckg: TYPING__BYTES_DRAFT) -> bytes:
        payload_range = self.get_payload__range()
        return bytes(pckg)[payload_range[0]: payload_range[1]]


# ======================================================================================================================
class LayoutExamples:
    MONITOR = BytePackageLayout("monitor", cs_func=sum8__xor44__atorch_dl24, fields=[
        ByteFieldSpec_RawStart("rawstart", 0, BytesCodec_Raw(2), [0xFF, 0x55]),

        ByteFieldSpec_Payload("msg_type", 2, BytesCodec_UInt(), 1),
        ByteFieldSpec_Payload("dev_type", 3, BytesCodec_UInt()),

        ByteFieldSpec_Payload("voltage", 4, BytesCodec_UInt(3)),
        ByteFieldSpec_Payload("current", 7, BytesCodec_UInt(3)),
        ByteFieldSpec_Payload("power", 10, BytesCodec_UInt(3)),
        ByteFieldSpec_Payload("power_counter", 13, BytesCodec_UInt(4)),
        ByteFieldSpec_Payload("price", 17, BytesCodec_UInt(3)),

        ByteFieldSpec_Payload("frequency", 20, BytesCodec_UInt(2)),
        ByteFieldSpec_Payload("pfactor", 22, BytesCodec_UInt(2)),
        ByteFieldSpec_Payload("temp", 24, BytesCodec_UInt(2)),

        ByteFieldSpec_Payload("time_h", 26, BytesCodec_UInt(2)),
        ByteFieldSpec_Payload("time_m", 28, BytesCodec_UInt()),
        ByteFieldSpec_Payload("time_s", 29, BytesCodec_UInt()),

        ByteFieldSpec_Payload("backlight", 30, BytesCodec_Bool()),
        ByteFieldSpec_Payload("unk", 31, BytesCodec_Raw(4)),

        ByteFieldSpec_CS("checksum", 35, BytesCodec_UInt()),
    ])
    CMD_REQUEST = BytePackageLayout("cmd_request", [
        ByteFieldSpec_RawStart("rawstart", 0, BytesCodec_Raw(2), [0xB1, 0xB2]),

        ByteFieldSpec_Payload("cmd", 2, BytesCodec_UInt()),
        ByteFieldSpec_Payload("value", 3, BytesCodec_UInt(2)),

        ByteFieldSpec_RawStop("rawstop", 5, BytesCodec_Raw(), [0xb6, ]),
    ])
    CMD_RESPONCE = BytePackageLayout("cmd_responce", [
        ByteFieldSpec_RawStart("rawstart", 0, BytesCodec_Raw(2), [0xCA, 0xCB]),

        ByteFieldSpec_Payload("value", 2, BytesCodec_UInt(3)),

        ByteFieldSpec_RawStop("rawstop", 5, BytesCodec_Raw(2), [0xCE, 0xCF]),
    ])


# ----------------------------------------------------------------------------------------------------------------------
class Test1__Layout:
    @pytest.mark.parametrize(
        argnames="layout, source, _EXPECTED",
        argvalues=[
            (LayoutExamples.MONITOR, dict(), b'\xff\x55\x01\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x45'),

            (LayoutExamples.CMD_REQUEST, dict(), b'\xb1\xb2\x00\x00\x00\xb6'),
            (LayoutExamples.CMD_REQUEST, dict(cmd=1), b'\xb1\xb2\x01\x00\x00\xb6'),
            (LayoutExamples.CMD_REQUEST, dict(value=255), b'\xb1\xb2\x00\x00\xFF\xb6'),
            (LayoutExamples.CMD_REQUEST, dict(cmd=255, value=255), b'\xb1\xb2\xFF\x00\xFF\xb6'),
            (LayoutExamples.CMD_REQUEST, dict(WRONG=255), Exc__WrongUsage),

            (LayoutExamples.CMD_RESPONCE, dict(), b'\xca\xcb\x00\x00\x00\xce\xcf'),
        ],
    )
    def test_1__build(self, layout, source, _EXPECTED):
        Lambda(layout.build, **source).check_expected__assert(_EXPECTED)


# ======================================================================================================================
