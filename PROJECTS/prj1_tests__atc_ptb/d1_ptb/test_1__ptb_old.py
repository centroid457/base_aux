from typing import *
import pytest
import time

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


# =====================================================================================================================
TYPE__PARAM_VALUE = Union[str, bytes, int, float, ValueUnit, ValueVariants, Valid]
TYPE__PARAM_ACCORDANCE = tuple[TYPE__PARAM_VALUE, TYPE__PARAM_VALUE]
TYPE__PARAMS = dict[str, Union[TYPE__PARAM_VALUE, TYPE__PARAM_ACCORDANCE, Base_EqValid]]


# ---------------------------------------------------------------------------------------------------------------------
class Answer(NestGaCls_AnnotNamesAsValuesIc):
    UNKN: str
    OK: str
    ERR: str
    # UNSUP: str
    PASS: str
    FAIL: str


# ---------------------------------------------------------------------------------------------------------------------
class DeviceBase(SerialClient_FirstFree_AnswerValid):
    # ----------------------------
    REWRITEIF_READNOANSWER: int = 0
    # REWRITEIF_READFAILDECODE: int = 5
    REWRITEIF_NOVALID: int = 0

    LOG_ENABLE = True
    RAISE_CONNECT = False
    BAUDRATE = 115200
    EOL__SEND = b"\n"

    TIMEOUT__READ = 0.5

    # ----------------------------
    NAME: str
    FW: str
    MODEL: str

    ADDR: int   # PTB ADDR = autodetect

    @property
    def PREFIX(self) -> str:
        return f"{self.NAME}:" + f"{self.ADDR}:".zfill(3)

    def address__validate(self) -> bool:
        result = self.write_read__last_validate("get NAME", self.NAME, prefix="*:")
        if result:
            self.ADDR = NumParsedSingleInt(self.write_read__last("get ADDR", prefix="*:")).resolve()
        return result


# ---------------------------------------------------------------------------------------------------------------------
class SchemaBase:
    DEVICE: type[DeviceBase]
    ANSWER: type[Answer]
    CMDS: TYPE__PARAMS
    WR: TYPE__PARAMS
    RO: TYPE__PARAMS
    WO: TYPE__PARAMS
    SCENARIOS: TYPE__PARAMS


# =====================================================================================================================
pass    # -------------------------------------------------------------------------------------------------------------
pass    # -------------------------------------------------------------------------------------------------------------
pass    # -------------------------------------------------------------------------------------------------------------
pass    # -------------------------------------------------------------------------------------------------------------
pass    # -------------------------------------------------------------------------------------------------------------
pass    # -------------------------------------------------------------------------------------------------------------
pass    # -------------------------------------------------------------------------------------------------------------
pass    # -------------------------------------------------------------------------------------------------------------


class Device(DeviceBase):
    NAME: str = "PTB"
    FW: str = "v0.01"
    MODEL: str = "1"


# ---------------------------------------------------------------------------------------------------------------------
class Schema(SchemaBase):
    DEVICE: Device
    ANSWER: type[Answer] = Answer

    def __init__(self):
        self.DEVICE = Device()
        self.DEVICE.connect()

    @property
    def CMDS(self) -> TYPE__PARAMS:
        return {
            # test later ------
            "GET": None,
            "SET": None,

            # test now ------
            "RST": self.ANSWER.OK,
            "HELP": Valid(validate_link=bool),
            self.ANSWER.UNKN: self.ANSWER.UNKN,

            # scenario ------
            "TEST": self.ANSWER.UNKN,  #
        }

    @property
    def WR(self) -> TYPE__PARAMS:
        return {
            "PSADDR": ValueVariants("00", ["00", "01", "10", "11"]),
            "PSCR": ValueVariants(0, [0, 1, 2]),

            "DBGLED1": ValueVariants("OFF", ["OFF", "ON", "BLINK"]),
            "DBGLED2": ValueVariants("OFF", ["OFF", "ON", "BLINK"]),
            "LED1": ValueVariants("OFF", ["OFF", "ON", "BLINK"]),
            "LED2": ValueVariants("OFF", ["OFF", "ON", "BLINK"]),
            "LED3": ValueVariants("OFF", ["OFF", "ON", "BLINK"]),
            "LED4": ValueVariants("OFF", ["OFF", "ON", "BLINK"]),

            "PSON": ValueVariants("OFF", ["OFF", "ON", ]),
            "HV": ValueVariants("OFF", ["OFF", "ON", ]),
            "EXT12": ValueVariants("OFF", ["OFF", "ON", ]),
            "EXTBUS": ValueVariants("OFF", ["OFF", "ON", ]),
            "LOAD": ValueVariants(0, [0, 100, 300, 400, 800, "BUS"]),
        }

    @property
    def RO(self) -> TYPE__PARAMS:
        return {
            self.ANSWER.UNKN:self.ANSWER.UNKN,

            # STATIC -----------------------------------
            "NAME": self.DEVICE.NAME,
            "ADDR": self.DEVICE.ADDR,
            "FW": Version(self.DEVICE.FW),
            "MODEL": self.DEVICE.MODEL,
            "PSFW": Version("v0.01"),   # fixme: ????

            # BITS -------------------------------------
            "PRSNT": EqValid_ContainStrIc(0, 1),
            "PWOK": EqValid_ContainStrIc(0, 1),
            "VINOK": EqValid_ContainStrIc(0, 1),
            "HV0": EqValid_ContainStrIc(0, 1),
            "HV1": EqValid_ContainStrIc(0, 1),

            # UNITS ------------------------------------
            "V12M": EqValid_Regexp(r"\d+[.,]?\d*V"),
            "V12S": EqValid_Regexp(r"\d+[.,]?\d*V"),
            "IIN": EqValid_Regexp(r"\d+[.,]?\d*A"),
            "IOUT": EqValid_Regexp(r"\d+[.,]?\d*A"),
            "TEMP1": EqValid_Regexp(r"\d+[.,]?\d*C"),
        }

    @property
    def WO(self) -> TYPE__PARAMS:
        return {
        }

    # ------------------------------------------------
    @property
    def SCENARIOS(self) -> TYPE__PARAMS:
        return {
            "GND": EqValid_Startswith(self.ANSWER.FAIL, self.ANSWER.ERR),
            "SC12M": EqValid_Startswith(self.ANSWER.FAIL, self.ANSWER.ERR),
            "SC12S": EqValid_Startswith(self.ANSWER.FAIL, self.ANSWER.ERR),
            "LD12S": EqValid_Startswith(self.ANSWER.FAIL, self.ANSWER.ERR),
        }


# =====================================================================================================================
pass    # -------------------------------------------------------------------------------------------------------------
pass    # -------------------------------------------------------------------------------------------------------------
pass    # -------------------------------------------------------------------------------------------------------------
pass    # -------------------------------------------------------------------------------------------------------------
pass    # -------------------------------------------------------------------------------------------------------------
pass    # -------------------------------------------------------------------------------------------------------------
pass    # -------------------------------------------------------------------------------------------------------------
pass    # -------------------------------------------------------------------------------------------------------------


class Test__UartSchema:
    SCHEMA: SchemaBase = Schema()
    victim: Device | SerialClient

    @classmethod
    def setup_class(cls):
        pass
        cls.victim = cls.SCHEMA.DEVICE
        # assert cls.victim.connect()

    @classmethod
    def teardown_class(cls):
        pass
        if cls.victim:
            cls.victim.disconnect()

    # def setup_method(self, method):
    #     pass
    #
    # def teardown_method(self, method):
    #     pass

    # -----------------------------------------------------------------------------------------------------------------
    def test__check_connected(self):
        """
        just show if device connected
        """
        assert self.victim.connect()

    def test__broadcast(self):
        assert self.victim.write_read__last(f"get NAME", prefix="*:") == self.victim.NAME
        assert self.victim.write_read__last(f"get ADDR", prefix="*:") == f"{self.victim.ADDR:02d}"

    # -----------------------------------------------------------------------------------------------------------------
    def test__eol_prewrite_blank(self):
        """
        REASON
        ------
        after sent blank line (eol only) device CANT answer any next cmd!!! even in terminal
        """
        assert self.victim.address__validate()  # True

        assert self.victim.write_eol()          # True
        assert self.victim.address__validate()  # FAIL

        assert self.victim.write_eol()
        assert self.victim.write_eol()
        assert self.victim.address__validate()

    @pytest.mark.parametrize(
        argnames="eol",
        argvalues=[b"\r", b"\n", b"\r\n"]
    )
    def test__eol_explore(self, eol):
        assert self.victim._write(eol)
        assert self.victim.address__validate()

        assert self.victim._write(eol)
        assert self.victim._write(eol)
        assert self.victim.address__validate()

    # -----------------------------------------------------------------------------------------------------------------
    @pytest.mark.parametrize(
        argnames="data, _EXPECTED",
        argvalues=[
            (SCHEMA.ANSWER.UNKN, SCHEMA.ANSWER.UNKN),
            (f"get {SCHEMA.ANSWER.UNKN}", SCHEMA.ANSWER.UNKN),
            (f"set {SCHEMA.ANSWER.UNKN}=1", SCHEMA.ANSWER.UNKN),
            (f"set VINPIN={SCHEMA.ANSWER.UNKN}", SCHEMA.ANSWER.UNKN),
        ]
    )
    def test__unknown(self, data, _EXPECTED):
        func_link = self.victim.write_read__last
        Lambda(func_link, data).check_expected__assert(_EXPECTED)

    # -----------------------------------------------------------------------------------------------------------------
    @pytest.mark.parametrize(
        argnames="name, _EXPECTED",
        argvalues=SCHEMA.CMDS.items(),
    )
    def test__CMDS(self, name, _EXPECTED):
        if _EXPECTED is None:
            return

        func_link = self.victim.write_read__last
        Lambda(func_link, name).check_expected__assert(_EXPECTED)

        if name == "RST":
            time.sleep(5)

    # -----------------------------------------------------------------------------------------------------------------
    @pytest.mark.parametrize(
        argnames="name, _EXPECTED",
        argvalues=SCHEMA.RO.items(),
    )
    def test__RO(self, name, _EXPECTED):
        func_link = self.victim.write_read__last
        Lambda(func_link, f"get {name}").check_expected__assert(_EXPECTED)

    # -----------------------------------------------------------------------------------------------------------------
    @pytest.mark.parametrize(
        argnames="name, VALUE_SCHEMA",
        argvalues=SCHEMA.WR.items(),
    )
    def test__WR(self, name, VALUE_SCHEMA):
        # TODO: seems you could simplify (comment out) at least half lines! it is really redundant! but at first time looked pretty ok

        assert self.victim.write_read__last(f"get {name}") in VALUE_SCHEMA

        for value in VALUE_SCHEMA:
            # double set
            assert self.victim.write_read__last(f"set {name}={value}", _timeout=3) == self.SCHEMA.ANSWER.OK
            assert self.victim.write_read__last(f"set {name}={value}", _timeout=3) == self.SCHEMA.ANSWER.OK

            # double get
            assert self.victim.write_read__last(f"get {name}") == value
            assert self.victim.write_read__last(f"get {name}") == value

            # wrong set-1=VALUE
            assert self.victim.write_read__last(f"set {name}={self.SCHEMA.ANSWER.UNKN}") == self.SCHEMA.ANSWER.UNKN
            # wrong set-2=SYNTAX
            assert self.victim.write_read__last(f"set {name} {value}") == self.SCHEMA.ANSWER.UNKN

            # check not dropped last
            assert self.victim.write_read__last(f"get {name}") == value

        # reset --------------------
        assert self.victim.write_read__last(f"RST") == self.SCHEMA.ANSWER.OK

        # wait reset
        for i in range(3):
            if self.victim.write_read__last(f"get NAME"):
                break
            time.sleep(1)

        # check default -----------------
        assert self.victim.write_read__last(f"get {name}") in VALUE_SCHEMA

    # -----------------------------------------------------------------------------------------------------------------
    @pytest.mark.parametrize(
        argnames="name, _EXPECTED",
        argvalues=SCHEMA.SCENARIOS.items(),
    )
    def test__SCENARIOS(self, name, _EXPECTED):
        func_link = self.victim.write_read__last
        Lambda(func_link, f"test {name}").check_expected__assert(_EXPECTED)


# =====================================================================================================================
def manual__try_connect_dev() -> None:
    """
    if tests did not work or stack on starting
    """
    dev = Device()
    dev.connect()
    dev.write_read__last("test")


# =====================================================================================================================
if __name__ == "__main__":
    manual__try_connect_dev()


# =====================================================================================================================
