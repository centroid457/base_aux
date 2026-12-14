from typing import *
import pytest
import time
from dataclasses import dataclass
from enum import Enum

from base_aux.base_lambdas.m1_lambda import *
from base_aux.versions.m2_version import Version
from base_aux.valid.m1_valid_base import *
from base_aux.base_values.m5_value_valid2_variants import *
from base_aux.base_values.m5_value_valid3_unit import *
from base_aux.buses.m1_serial1_client import *
from base_aux.buses.m1_serial2_client_derivatives import *
from base_aux.aux_eq.m4_eq_valid3_derivatives import *
from base_aux.aux_eq.m3_eq_other2_validators import *
from base_aux.numbers.m2_num_single_parsed import *
from base_aux.aux_attr.m2_annot3_gacls_keys_as_values import NestGaCls_AnnotNamesAsValuesIc


# ======================================================================================================================
class Answer(NestGaCls_AnnotNamesAsValuesIc):
    UNKN: str
    OK: str
    ERR: str
    PASS: str
    FAIL: str


class Access(Enum):
    RO = "RO"   # read-only
    WO = "WO"   # write-only
    RW = "RW"   # read-write


# ======================================================================================================================
@dataclass
class Param:
    name: str | None = None     # None is for no params
    access: Access = None
    variants: list[str | int | float | Any] | None = None
    eq_validator: Base_EqValid | Version | Any | None = None
    default: Any = None
    unsup: bool = False

    def __post_init__(self):
        # 0=ACCESS
        if self.access is None:
            raise Exception(f"need! {self.access=}")

        # 1=first VARIANTS!
        if self.variants is not None:
            if not isinstance(self.variants, (tuple, list)):
                raise Exception(f"type! {self.variants=}")

            if self.eq_validator is None:
                self.eq_validator = EqValid_EQ_StrIc(*self.variants)

        # 2=VALIDATOR!
        if self.eq_validator is None:
            pass

    def validate(self, other: Any) -> bool:
        if self.eq_validator is None:
            return True

        return self.eq_validator == other


# ======================================================================================================================
class Base_CmdSchema:
    """
    Чистое описание протокола. БЕЗ живого Device — только класс и данные.
    Рантайм-состояние (подключение, autodetect ADDR) живёт в тесте (victim).
    """
    # PARAMS_RW: dict[str, Param]
    # PARAMS_TEST: dict[str, Any]

    ANSWER: type[Answer]
    CMDS: dict[str, Any]


class SchemaPtb(Base_CmdSchema):
    ANSWER = Answer

    # ------------------------------------------------ параметры
    PARAMS_RW: list[Param] = [
        # Param(None, Access.RO, eq_validator=EqValid_EQ_StrIc(Answer.FAIL, Answer.ERR)),

        # ---------------- ИДЕНТИФИКАЦИЯ ----------------
        Param("NAME", Access.RO, eq_validator=EqValid_EQ_StrIc("PTB")),
        Param("ADDR", Access.RO, variants=[f"{i:02d}" for i in range(1, 17)]),
        Param("FW", Access.RO, eq_validator=Version("v0.01")),
        Param("MODEL", Access.RO, eq_validator=Version("1")),

        # ---------------- БП ----------------
        Param("PSADDR", Access.RW, variants=["00", "01", "10", "11"], default="00"),
        Param("PSFW", Access.RO),
        Param("PSCR", Access.RW, variants=[0, 1, 2], default=0, unsup=True),
        Param("PSSN", Access.RO),
        Param("PSMODEL", Access.RO),

        # ---------------- СВЕТОДИОДЫ ----------------
        Param("DBGLED1", Access.RW, variants=["OFF", "ON", "BLINK"], default="OFF"),
        Param("DBGLED2", Access.RW, variants=["OFF", "ON", "BLINK"], default="OFF"),
        Param("LED1", Access.RW, variants=["OFF", "ON", "BLINK"], default="OFF"),
        Param("LED2", Access.RW, variants=["OFF", "ON", "BLINK"], default="OFF"),
        Param("LED3", Access.RW, variants=["OFF", "ON", "BLINK"], default="OFF"),
        Param("LED4", Access.RW, variants=["OFF", "ON", "BLINK"], default="OFF"),

        # ---------------- ИЗМЕРИТЕЛИ ----------------
        Param("V12M", Access.RO, eq_validator=EqValid_Regexp(r"\d+[.,]?\d*V")),
        Param("V12S", Access.RO, eq_validator=EqValid_Regexp(r"\d+[.,]?\d*V")),
        Param("IIN", Access.RO, eq_validator=EqValid_Regexp(r"\d+[.,]?\d*A"), unsup=True),
        Param("IOUT", Access.RO, eq_validator=EqValid_Regexp(r"\d+[.,]?\d*A")),
        Param("TEMP1", Access.RO, eq_validator=EqValid_Regexp(r"\d+[.,]?\d*C"), unsup=True),

        # ---------------- РЕЛЕ / ПЕРЕКЛЮЧАТЕЛИ ----------------
        Param("PSON", Access.RW, variants=["OFF", "ON"], default="OFF"),
        Param("HV", Access.RW, variants=["OFF", "ON"], default="OFF"),
        Param("EXT12", Access.RW, variants=["OFF", "ON"], default="OFF"),
        Param("EXTBUS", Access.RW, variants=["OFF", "ON"], default="OFF"),
        Param("LOAD", Access.RW, variants=[0, 100, 300, 400, 800, "BUS"], default=0),

        # ---------------- ДАТЧИКИ ----------------
        Param("PRSNT", Access.RO, variants=[0, 1]),
        Param("VINOK", Access.RO, variants=[0, 1], unsup=True),
        Param("PWOK", Access.RO, variants=[0, 1]),
        Param("HV0", Access.RO, variants=[0, 1]),
        Param("HV1", Access.RO, variants=[0, 1]),

        # ---------------- WO ----------------
        Param("VINPIN", Access.WO, variants=["ADJ", "FIX"], default="ADJ"),
    ]

    # ------------------------------------------------ сценарии TEST
    PARAMS_TEST: list[Param] = [
        # Param(None, Access.RO, eq_validator=EqValid_EQ_StrIc(Answer.FAIL, Answer.ERR)),

        Param("GND", Access.RO, eq_validator=EqValid_Startswith(Answer.FAIL, Answer.ERR)),
        Param("SC12M", Access.RO, eq_validator=EqValid_Startswith(Answer.FAIL, Answer.ERR)),
        Param("SC12S", Access.RO, eq_validator=EqValid_Startswith(Answer.FAIL, Answer.ERR)),
        Param("LD12S", Access.RO, eq_validator=EqValid_Startswith(Answer.FAIL, Answer.ERR)),
    ]

    # ------------------------------------------------ команды
    CMDS: dict[str, Any] = {
        "RST": Answer.OK,
        "HELP": Valid(validate_link=bool),
        "UNKN": Answer.UNKN,
        "TEST": Answer.UNKN,

        "SET": Answer.UNKN,
        "GET": Answer.UNKN,
    }


# ======================================================================================================================
class DeviceBase(SerialClient_FirstFree_AnswerValid):
    REWRITEIF_READNOANSWER: int = 0
    REWRITEIF_NOVALID: int = 0

    LOG_ENABLE = True
    RAISE_CONNECT = False
    BAUDRATE = 115200
    EOL__SEND = b"\n"

    TIMEOUT__READ = 0.5

    NAME: str
    FW: str
    MODEL: str
    ADDR: int  # PTB ADDR = autodetect

    @property
    def PREFIX(self) -> str:
        return f"{self.NAME}:" + f"{self.ADDR:02d}:"

    def address__validate(self) -> bool:
        result = self.write_read__last_validate("get NAME", self.NAME, prefix="*:")
        if result:
            self.ADDR = NumParsedSingleInt(self.write_read__last("get ADDR", prefix="*:")).resolve()
        return result


# ======================================================================================================================
class DevicePtb(DeviceBase):
    NAME: str = "PTB"
    FW: str = "v0.01"
    MODEL: str = "1"


# ======================================================================================================================
# ======================================================================================================================
# ======================================================================================================================
# ======================================================================================================================
class Test__RwSchema:
    SCHEMA: type[Base_CmdSchema] = SchemaPtb
    victim: DeviceBase

    @classmethod
    def setup_class(cls):
        cls.victim = DevicePtb()
        cls.victim.connect()
        assert cls.victim.address__validate(), "ADDR autodetect failed — device not responding to broadcast"

    @classmethod
    def teardown_class(cls):
        if getattr(cls, "victim", None):
            cls.victim.disconnect()

    # ------------------------------------------------------------------------------------------------------------------
    def test__manual__try_connect_dev(self) -> None:
        self.victim.write_read__last("test")

    # ------------------------------------------------------------------------------------------------------------------
    def test__check_connected(self):
        assert self.victim.connect()

    def test__broadcast(self):
        assert self.victim.write_read__last("get NAME", prefix="*:") == self.victim.NAME
        assert self.victim.write_read__last("get ADDR", prefix="*:") == f"{self.victim.ADDR:02d}"

    # ------------------------------------------------------------------------------------------------------------------
    @pytest.mark.parametrize(
        argnames="data, _EXPECTED",
        argvalues=[
            (SchemaPtb.ANSWER.UNKN, SchemaPtb.ANSWER.UNKN),
            (f"get {SchemaPtb.ANSWER.UNKN}", SchemaPtb.ANSWER.UNKN),
            (f"set {SchemaPtb.ANSWER.UNKN}=1", SchemaPtb.ANSWER.UNKN),
            (f"set VINPIN={SchemaPtb.ANSWER.UNKN}", SchemaPtb.ANSWER.UNKN),
        ],
    )
    def test__unknown(self, data, _EXPECTED):
        func_link = self.victim.write_read__last
        Lambda(func_link, data).check_expected__assert(_EXPECTED)

    # ------------------------------------------------------------------------------------------------------------------
    @pytest.mark.parametrize(
        argnames="name, _EXPECTED",
        argvalues=SchemaPtb.CMDS.items(),
    )
    def test__CMDS(self, name, _EXPECTED):
        func_link = self.victim.write_read__last
        Lambda(func_link, name).check_expected__assert(_EXPECTED)
        if name == "RST":
            time.sleep(5)

    # ------------------------------------------------------------------------------------------------------------------
    # RO / RW — читаемость
    @pytest.mark.parametrize(
        argnames="param",
        argvalues=[p for p in SchemaPtb.PARAMS_RW
                   if p.access in (Access.RO, Access.RW) and not p.unsup],
    )
    def test__readable(self, param):
        got = self.victim.write_read__last(f"get {param.name}")
        assert param.validate(got), f"{param.name}: got={got!r} не прошёл валидатор"

    # WO / RW — записываемость (только там, где есть variants)
    @pytest.mark.parametrize(
        argnames="param",
        argvalues=[p for p in SchemaPtb.PARAMS_RW
                   if p.access in (Access.WO, Access.RW) and p.variants is not None and not p.unsup],
    )
    def test__writable(self, param):
        for value in param.variants:
            assert self.victim.write_read__last(f"set {param.name}={value}", _timeout=3) == SchemaPtb.ANSWER.OK

            got = self.victim.write_read__last(f"get {param.name}")
            if param.access == Access.RW:
                assert got == value, f"{param.name}: set={value!r}, get={got!r}"
            else:  # WO — чтение запрещено
                assert got == SchemaPtb.ANSWER.ERR, f"{param.name}: WO read must be ERR, got={got!r}"

    # RO — запись запрещена
    @pytest.mark.parametrize(
        argnames="param",
        argvalues=[p for p in SchemaPtb.PARAMS_RW
                   if p.access == Access.RO and p.variants is not None and not p.unsup],
    )
    def test__ro_write_denied(self, param):
        value = next(iter(param.variants))
        assert self.victim.write_read__last(f"set {param.name}={value}") == SchemaPtb.ANSWER.ERR

    # WO — чтение запрещено
    @pytest.mark.parametrize(
        argnames="param",
        argvalues=[p for p in SchemaPtb.PARAMS_RW
                   if p.access == Access.WO and not p.unsup],
    )
    def test__wo_read_denied(self, param):
        assert self.victim.write_read__last(f"get {param.name}") == SchemaPtb.ANSWER.ERR

    # ------------------------------------------------------------------------------------------------------------------
    # RST -> defaults для RW с заданным default
    @pytest.mark.parametrize(
        argnames="param",
        argvalues=[p for p in SchemaPtb.PARAMS_RW
                   if p.access == Access.RW and p.default is not None and not p.unsup],
    )
    def test__rst_default(self, param):
        assert self.victim.write_read__last("RST") == SchemaPtb.ANSWER.OK

        # дождаться поднятия — с явным assert, а не молчаливым break
        up = False
        for _ in range(5):
            if self.victim.write_read__last("get NAME"):
                up = True
                break
            time.sleep(1)
        assert up, "устройство не поднялось после RST"

        got = self.victim.write_read__last(f"get {param.name}")
        assert got == param.default, \
            f"{param.name}: после RST ожидали {param.default!r}, получили {got!r}"

    # ------------------------------------------------------------------------------------------------------------------
    @pytest.mark.parametrize(
        argnames="param",
        argvalues=SchemaPtb.PARAMS_TEST,
    )
    def test__SCENARIOS(self, param):
        func_link = self.victim.write_read__last
        Lambda(func_link, f"test {param.name}").check_expected__assert(param.eq_validator)


# ======================================================================================================================
