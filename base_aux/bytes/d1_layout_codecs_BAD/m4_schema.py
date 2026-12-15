"""
FIXME: DEPRECATE!!!
it creates before investigating STRUCT!!!
"""


from base_aux.bytes.d1_layout_codecs_BAD.m3_fieldspec import *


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
        for field in self.fields:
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

    def parse(self, raw: TYPING__BYTES_DRAFT, validate: bool = True, payload_only: bool = None) -> dict[str, Any] | NoReturn:
        """Обратный к build: bytes -> dict значений полей."""
        # TODO: move all pckg into Pckg???

        result = {}
        for field in self.fields:
            if payload_only and not field.is_payload:
                continue

            if validate: ...    # TODO: add
            result[field.name] = field.decode(raw)

        if validate: ...  # TODO: add
        return result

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

            # 3=дыры и ПЕРЕСЕЧЕНИЯ НЕ допустимы - должны быть явно покрыты Unknown-полями
            if field.index != cursor:
                raise Exc__ParamsInit(f"validate {cursor=}!={field.index=} /{field=}")
            else:
                cursor = field.index__next_field

            # 4= -------------------------------------
            # TODO: add check ORDER start+payload+cs+stop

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
        return start, finish

    def get_payload(self, pckg: TYPING__BYTES_DRAFT) -> bytes:
        payload_range = self.get_payload__range()
        return bytes(pckg)[payload_range[0]: payload_range[1]]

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

    @property
    def field_names(self) -> list[str]:
        return [field.name for field in self.fields]

    # ------------------------------------------------------------------------------------------------------------------
    def cs_calc(self, pckg: TYPING__BYTES_DRAFT) -> int:
        result = 0
        if self.cs_func:
            result = self.cs_func(self.get_payload(pckg))
        return result

    def cs_validate(self, pckg: TYPING__BYTES_DRAFT) -> bool:
        cs_field = self.get_field__cs()

        # 0=not need
        if not self.cs_func or not cs_field:
            return True

        # 1=validate
        cs_expected = cs_field.decode(pckg)
        cs_real = self.cs_func(self.get_payload(pckg))
        return cs_real == cs_expected


# ======================================================================================================================
