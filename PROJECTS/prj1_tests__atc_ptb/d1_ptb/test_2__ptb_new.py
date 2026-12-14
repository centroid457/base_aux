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
    name: str
    access: Access
    variants: list[str | int | float | Any] | None = None
    eq_validator: Base_EqValid | Version | Any | None = None
    default: Any = None
    unsup: bool = False

    def __post_init__(self):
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


@dataclass
class Cmd:
    # работает либо напрямую либо с параметрами!
    validator_params: dict[str, Param] | None = None
    validator_direct: Base_EqValid | None = None


# ======================================================================================================================
class SchemaBase:
    """
    Чистое описание протокола. БЕЗ живого Device — только класс и данные.
    Рантайм-состояние (подключение, autodetect ADDR) живёт в тесте (victim).
    """
    # PARAMS_RW: dict[str, Param]
    # PARAMS_TEST: dict[str, Any]

    DEVICE_CLS: type
    ANSWER: type[Answer]
    CMDS: dict[str, Any]


class Schema(SchemaBase):
    ANSWER = Answer

    # ------------------------------------------------ параметры
    PARAMS_RW: list[Param] = {
        # ---------------- ИДЕНТИФИКАЦИЯ ----------------
        Param("NAME", Access.RO, eq_validator=EqValid_EQ_StrIc("PTB")),
        Param("ADDR", Access.RO, variants=[f"{i:02d}" for i in range(1, 17)]),
        Param("FW", Access.RO, eq_validator=Version("v0.01")),
        Param("MODEL", Access.RO, eq_validator=Version("1")),

        # ---------------- БП ----------------
        Param("PSADDR", Access.RW, variants=["00", "01", "10", "11"], default="00"),
        Param("PSFW", Access.RO),
        Param("PSCR", Access.RW, variants=[0, 1, 2], default=0),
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
        Param("TEMP1", Access.RO, eq_validator=EqValid_Regexp(r"\d+[.,]?\d*C")),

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
    }

    # ------------------------------------------------ сценарии TEST
    PARAMS_TEST: list[Param] = {
        Param("GND", Access.RO, eq_validator=EqValid_Startswith(Answer.FAIL, Answer.ERR)),
        Param("SC12M", Access.RO, eq_validator=EqValid_Startswith(Answer.FAIL, Answer.ERR)),
        Param("SC12S", Access.RO, eq_validator=EqValid_Startswith(Answer.FAIL, Answer.ERR)),
        Param("LD12S", Access.RO, eq_validator=EqValid_Startswith(Answer.FAIL, Answer.ERR)),
    }

    # ------------------------------------------------ команды
    CMDS: dict[str, Any] = {
        "RST": Answer.OK,
        "HELP": Valid(validate_link=bool),
        "UNKN": Answer.UNKN,
        "TEST": Answer.UNKN,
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
        return f"{self.NAME}:" + f"{self.ADDR:02d}"

    def address__validate(self) -> bool:
        result = self.write_read__last_validate("get NAME", self.NAME, prefix="*:")
        if result:
            self.ADDR = NumParsedSingleInt(self.write_read__last("get ADDR", prefix="*:")).resolve()
        return result


# ======================================================================================================================
class Device(DeviceBase):
    NAME: str = "PTB"
    FW: str = "v0.01"
    MODEL: str = "1"


# ======================================================================================================================
class Test__RwSchema:
    SCHEMA: type[SchemaBase] = Schema
    victim: DeviceBase

    @classmethod
    def setup_class(cls):
        cls.victim = cls.SCHEMA.DEVICE_CLS()
        cls.victim.connect()

    @classmethod
    def teardown_class(cls):
        if getattr(cls, "victim", None):
            cls.victim.disconnect()

    # ------------------------------------------------------------------------------------------------------------------
    def test__check_connected(self):
        assert self.victim.connect()

    def test__broadcast(self):
        assert self.victim.write_read__last("get NAME", prefix="*:") == self.victim.NAME
        assert self.victim.write_read__last("get ADDR", prefix="*:") == self.victim.ADDR

    # ------------------------------------------------------------------------------------------------------------------
    @pytest.mark.parametrize(
        argnames="data, _EXPECTED",
        argvalues=[
            (Schema.ANSWER.UNKN, Schema.ANSWER.UNKN),
            (f"get {Schema.ANSWER.UNKN}", Schema.ANSWER.UNKN),
            (f"set {Schema.ANSWER.UNKN}=1", Schema.ANSWER.UNKN),
            (f"set VINPIN={Schema.ANSWER.UNKN}", Schema.ANSWER.UNKN),
        ],
    )
    def test__unknown(self, data, _EXPECTED):
        func_link = self.victim.write_read__last
        Lambda(func_link, data).check_expected__assert(_EXPECTED)

    # ------------------------------------------------------------------------------------------------------------------
    @pytest.mark.parametrize(
        argnames="name, _EXPECTED",
        argvalues=Schema.CMDS.items(),
    )
    def test__CMDS(self, name, _EXPECTED):
        if name == "TEST":
            return  # сценарии — отдельным тестом
        func_link = self.victim.write_read__last
        Lambda(func_link, name).check_expected__assert(_EXPECTED)
        if name == "RST":
            time.sleep(5)

    # ------------------------------------------------------------------------------------------------------------------
    # RO / RW — читаемость
    @pytest.mark.parametrize(
        argnames="name,param",
        argvalues=[(n, p) for n, p in Schema.PARAMS_RW.items()
                   if p.access in (Access.RO, Access.RW) and not p.unsup],
    )
    def test__readable(self, name, param):
        got = self.victim.write_read__last(f"get {name}")
        assert param.validate(got), f"{name}: got={got!r} не прошёл валидатор"

    # WO / RW — записываемость (только перечислимые)
    @pytest.mark.parametrize(
        argnames="name,param",
        argvalues=[(n, p) for n, p in Schema.PARAMS_RW.items()
                   if p.access in (Access.WO, Access.RW) and p.is_iterable and not p.unsup],
    )
    def test__writable(self, name, param):
        for value in param.iter_values():
            assert self.victim.write_read__last(f"set {name}={value}", _timeout=3) == Schema.ANSWER.OK

            if param.access == Access.RW:
                assert self.victim.write_read__last(f"get {name}") == value
            else:  # WO — чтение запрещено
                assert self.victim.write_read__last(f"get {name}") == Schema.ANSWER.ERR

    # RO — запись запрещена
    @pytest.mark.parametrize(
        argnames="name,param",
        argvalues=[(n, p) for n, p in Schema.PARAMS_RW.items()
                   if p.access == Access.RO and p.is_iterable and not p.unsup],
    )
    def test__ro_write_denied(self, name, param):
        value = next(iter(param.iter_values()))
        assert self.victim.write_read__last(f"set {name}={value}") == Schema.ANSWER.ERR

    # WO — чтение запрещено
    @pytest.mark.parametrize(
        argnames="name,param",
        argvalues=[(n, p) for n, p in Schema.PARAMS_RW.items()
                   if p.access == Access.WO and not p.unsup],
    )
    def test__wo_read_denied(self, name, param):
        assert self.victim.write_read__last(f"get {name}") == Schema.ANSWER.ERR

    # ------------------------------------------------------------------------------------------------------------------
    # RST -> defaults для RW с заданным default
    @pytest.mark.parametrize(
        argnames="name,param",
        argvalues=[(n, p) for n, p in Schema.PARAMS_RW.items()
                   if p.access == Access.RW and p.default is not None and not p.unsup],
    )
    def test__rst_default(self, name, param):
        assert self.victim.write_read__last("RST") == Schema.ANSWER.OK

        # дождаться поднятия
        for _ in range(5):
            if self.victim.write_read__last("get NAME"):
                break
            time.sleep(1)

        got = self.victim.write_read__last(f"get {name}")
        assert self.victim.write_read__last(f"get {name}") == param.default, \
            f"{name}: после RST ожидали {param.default!r}, получили {got!r}"

    # ------------------------------------------------------------------------------------------------------------------
    @pytest.mark.parametrize(
        argnames="name, _EXPECTED",
        argvalues=Schema.PARAMS_TEST.items(),
    )
    def test__SCENARIOS(self, name, _EXPECTED):
        func_link = self.victim.write_read__last
        Lambda(func_link, f"test {name}").check_expected__assert(_EXPECTED)


# ======================================================================================================================
def manual__try_connect_dev() -> None:
    dev = Device()
    dev.connect()
    dev.write_read__last("test")


# ======================================================================================================================
if __name__ == "__main__":
    manual__try_connect_dev()


# ======================================================================================================================
