from typing import *
import json

from base_aux.base_values.m3_exceptions import *

from base_aux.bytes.m1_codecs import *
from base_aux.bytes.m2_fieldspec import *
from base_aux.bytes.m3_pckg import *


# ======================================================================================================================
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
class ByteSchema:
    """
    Описание пакета. Создаётся без данных.
    Поля раскладываются по индексам, проверяется отсутствие пересечений и дыр.
    """

    def __init__(self, name: str, fields: list[ByteFieldSpec]) -> None | NoReturn:
        self.name = name
        self.fields: list[ByteFieldSpec] = list(fields)
        self._validate_or_raise__layout()

    # ------------------------------------------------------------------------------------------------------------------
    def _validate_or_raise__layout(self) -> None | NoReturn:
        spans = sorted((f.index, f._index__next_field, f.name) for f in self.fields)
        for (s1, e1, n1), (s2, e2, n2) in zip(spans, spans[1:]):
            if s2 < e1:
                raise Exc__ParamsInit(f"schema {self.name!r}: поля {n1!r} и {n2!r} пересекаются")
        if spans and spans[0][0] != 0:
            raise Exc__ParamsInit(f"schema {self.name!r}: первое поле должно начинаться с 0")
        # дыры не допускаем: build_empty должен уметь собрать весь пакет
        cursor = 0
        for s, e, n in spans:
            if s != cursor:
                raise Exc__ParamsInit(f"schema {self.name!r}: дыра перед полем {n!r} ({cursor}..{s})")
            cursor = e

    # ------------------------------------------------------------------------------------------------------------------
    def get_field(self, name: str) -> ByteFieldSpec | NoReturn:
        for field in self.fields:
            if field.name == name:
                return field

        raise IndexError(f"{name=} not in fields")

    # ------------------------------------------------------------------------------------------------------------------
    @property
    def length(self) -> int:
        return sum((f.length for f in self.fields))

    # ------------------------------------------------------------------------------------------------------------------
    def match_head(self, head: TYPING__BYTES_DRAFT) -> bool:
        """
        Проверка только «головы» потока — до чтения всего пакета.
        Использует валидатор первого поля (если задан).
        """
        if not is__bytes_represented(head):
            return False
        raw = bytes(head)
        first = self.fields[0]
        if len(raw) < first.length:
            return False
        return first.validate(raw[: first.length])

    # ------------------------------------------------------------------------------------------------------------------
    def build(self, source: TYPING__BYTES_DRAFT) -> "BytePackage":
        return BytePackage(self, source)

    def build_empty(self) -> "BytePackage":
        return BytePackage(self, None)

    # ------------------------------------------------------------------------------------------------------------------
    def __repr__(self) -> str:
        return f"<ByteSchema {self.name!r} fields={len(self.fields)} length={self.length}>"


# ======================================================================================================================
