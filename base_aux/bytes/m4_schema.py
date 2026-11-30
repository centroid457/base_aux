from typing import *
import json

from base_aux.base_values.m3_exceptions import *

from base_aux.bytes.m1_codecs import *
from base_aux.bytes.m2_fieldspec import *
from base_aux.bytes.m3_pckg import *


# ======================================================================================================================
# FIXME: APPLY NEW STYLE!!!
PKG_SCHEMAS = dict(
    monitor={
            # name: (index, count, validator, be),
            "start_bytes": (0, 2, [0xFF, 0x55]),
            "msg_type": (2, 1, 0x01),
            "dev_type": (3, 1),
            "voltage": (4, 3),
            "current": (7, 3),
            "power": (10, 3),
            "power_counter": (13, 4),
            "price": (17, 3),
            "frequency": (20, 2),
            "pfactor": (22, 2),
            "temp": (24, 2),
            "h": (26, 2),
            "m": (28, 1),
            "s": (29, 1),
            "backlight": (30, 1),
            "unk1": (31, 1),
            "unk2": (32, 1),
            "unk3": (33, 1),
            "unk4": (34, 1),
            "crc": (35, 1),
        },
    cmd_request={
        "start_bytes": (0, 2, [0xB1, 0xB2]),
        "cmd": (2, 1),
        "value": (3, 2),
        "stop_bytes": (5, 1, [0xb6,]),
    },
    cmd_responce={
        "start_bytes": (0, 2, [0xCA, 0xCB]),
        "value": (2, 3),
        "stop_bytes": (35, 1, [0xCE, 0xCF]),
    }
)


# ======================================================================================================================
class BytePackageSchema:
    """
    GOAL
    Описание пакета. Создаётся без данных.
    Поля раскладываются по индексам, проверяется отсутствие пересечений и дыр.

    # дыры не допускаем: build_empty должен уметь собрать весь пакет
    """

    def __init__(self, name: str, fields: list[ByteFieldSpec]) -> None | NoReturn:
        self.name = name
        self.fields: list[ByteFieldSpec] = list(fields)

        self._validate_or_raise__layout()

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

    # ------------------------------------------------------------------------------------------------------------------
    def get_field(self, name: str) -> ByteFieldSpec | NoReturn:
        for field in self.fields:
            if field.name == name:
                return field

        raise IndexError(f"{name=} not in fields")

    def get_field__start(self) -> ByteFieldSpec | None:
        for field in self.fields:
            if isinstance(field.codec, BytesCodec_Start):
                return field

        print(f"BytesCodec_Start not in fields")

    def get_field__stop(self) -> ByteFieldSpec | None:
        for field in self.fields:
            if isinstance(field.codec, BytesCodec_Stop):
                return field

        print(f"BytesCodec_Stop not in fields")

    def get_field__crc(self) -> ByteFieldSpec | None:
        for field in self.fields:
            if isinstance(field.codec, BytesCodec_Crc):
                return field

        print(f"BytesCodec_Crc not in fields")
        # raise IndexError(f"BytesCodec_Crc not in fields")

    # ------------------------------------------------------------------------------------------------------------------
    @property
    def length(self) -> int:
        return sum((field.length for field in self.fields))

    def __len__(self) -> int:
        return self.length

    # ------------------------------------------------------------------------------------------------------------------
    def __iter__(self) -> Iterable[ByteFieldSpec]:
        yield from self.fields

    # ------------------------------------------------------------------------------------------------------------------
    def build(self, source: TYPING__BYTES_DRAFT) -> BytePackage:
        return BytePackage(self, source)

    def build_empty(self) -> BytePackage:
        return BytePackage(self, None)

    # ------------------------------------------------------------------------------------------------------------------
    def __repr__(self) -> str:
        return f"<BytePackageSchema name={self.name}, fields={len(self.fields)}, length={self.length}>"


# ======================================================================================================================
