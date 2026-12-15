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


# =====================================================================================================================
TYPE__PARAM_VALUE = Union[str, bytes, int, float, ValueUnit, ValueVariants, Valid]
TYPE__PARAM_ACCORDANCE = tuple[TYPE__PARAM_VALUE, TYPE__PARAM_VALUE]
TYPE__PARAMS = dict[str, Union[TYPE__PARAM_VALUE, TYPE__PARAM_ACCORDANCE]]


# =====================================================================================================================
class Dev(SerialClient_FirstFree_AnswerValid):
    # ----------------------------
    REWRITEIF_READNOANSWER: int = 0
    # REWRITEIF_READFAILDECODE: int = 5
    REWRITEIF_NOVALID: int = 0

    LOG_ENABLE = True
    RAISE_CONNECT = False
    BAUDRATE = 115200
    EOL__SEND = b"\n"

    TIMEOUT__READ = 0.5     #0.3 is not enaugh on my new baseV0.2.0 dont know why!

    # ----------------------------
    NAME: str = "ATC"
    ADDR: int = 3
    FW: str = "0.2.0"
    MODEL: str = "1"

    @property
    def PREFIX(self) -> str:
        return f"{self.NAME}:" + f"{self.ADDR}:".zfill(3)

    def address__validate(self) -> bool:
        return self.write_read__last_validate("get NAME", self.NAME, prefix="*:")


# ---------------------------------------------------------------------------------------------------------------------
class Answer(NestGaCls_AnnotNamesAsValuesIc):
    UNKN: str
    OK: str
    ERR: str
    # UNSUP: str
    PASS: str
    FAIL: str


# =====================================================================================================================
class Schema:
    ANSWER: type[Answer] = Answer
    CMDS: TYPE__PARAMS = {
        # test later ------
        "GET": None,
        "SET": None,

        # test now ------
        "RST": ANSWER.OK,
        "HELP": Valid(validate_link=bool),
        ANSWER.UNKN: ANSWER.UNKN,
    }
    WR: TYPE__PARAMS = {
        # "DEBUG": ValueVariants("OFF", ["OFF", "ON", ]),     # DEPRECATED/WOUNT REALIZE
        "PWR": ValueVariants("OFF", ["OFF", "ON", ]),
        "REL": ValueVariants("OFF", ["OFF", "ON", ]),
        "VINMODE": ValueVariants("FIX", ["FIX", "ADJ", ]),
        "VINPIN": ValueVariants("OFF", ["OFF", 200, 210, 230, 240, ]),
        "VOUTPIN": ValueVariants("OFF", ["OFF", 150, 160, 220, 250, 260, ]),
    }
    RO: TYPE__PARAMS = {
        ANSWER.UNKN: ANSWER.UNKN,

        # STATIC -----------------------------------
        "NAME": Dev.NAME,
        "ADDR": Dev.ADDR,
        "FW": Version(Dev.FW),
        "MODEL": Dev.MODEL,

        # BITS ------------------------------------
        "VSNS1": ValueVariants(variants=[0, 1]),
        "VSNS2": ValueVariants(variants=[0, 1]),

        # UNITS ------------------------------------
        "VIN": ValueUnit(unit="V"),
        "VOUT": ValueUnit(unit="V"),
        "IOUT": ValueUnit(unit="A"),
        "TEMP0": ValueUnit(unit="C"),
        "TEMP1": ValueUnit(unit="C"),
        "TEMP2": ValueUnit(unit="C"),
        "TEMP3": ValueUnit(unit="C"),
    }
    WO: TYPE__PARAMS = {
    }


# =====================================================================================================================
class Test__UartSchema:
    SCHEMA = Schema
    Victim: type[SerialClient] = Dev
    victim: SerialClient

    @classmethod
    def setup_class(cls):
        pass
        cls.victim = cls.Victim()
        assert cls.victim.connect()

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
        assert self.victim.write_read__last(f"get ADDR", prefix="*:") == self.victim.ADDR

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
            (Schema.ANSWER.UNKN, Schema.ANSWER.UNKN),
            (f"get {Schema.ANSWER.UNKN}", Schema.ANSWER.UNKN),
            (f"set {Schema.ANSWER.UNKN}=1", Schema.ANSWER.UNKN),
            (f"set VINPIN={Schema.ANSWER.UNKN}", Schema.ANSWER.UNKN),
        ]
    )
    def test__unknown(self, data, _EXPECTED):
        func_link = self.victim.write_read__last
        Lambda(func_link, data).check_expected__assert(_EXPECTED)

    # -----------------------------------------------------------------------------------------------------------------
    @pytest.mark.parametrize(
        argnames="name, _EXPECTED",
        argvalues=Schema.CMDS.items(),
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
        argvalues=Schema.RO.items(),
    )
    def test__RO(self, name, _EXPECTED):
        func_link = self.victim.write_read__last
        Lambda(func_link, f"get {name}").check_expected__assert(_EXPECTED)

    # -----------------------------------------------------------------------------------------------------------------
    @pytest.mark.parametrize(
        argnames="name, VALUE_SCHEMA",
        argvalues=Schema.WR.items(),
    )
    def test__WR(self, name, VALUE_SCHEMA):
        # TODO: seems you could simplify (comment out) at least half lines! it is really redundant! but at first time looked pretty ok

        assert self.victim.write_read__last(f"get {name}") in VALUE_SCHEMA

        for value in VALUE_SCHEMA:
            # double set
            assert self.victim.write_read__last(f"set {name}={value}", _timeout=3) == Schema.ANSWER.OK
            assert self.victim.write_read__last(f"set {name}={value}", _timeout=3) == Schema.ANSWER.OK

            # double get
            assert self.victim.write_read__last(f"get {name}") == value
            assert self.victim.write_read__last(f"get {name}") == value

            # wrong set
            assert self.victim.write_read__last(f"set {name}={Schema.ANSWER.UNKN}") == Schema.ANSWER.UNKN
            # check not dropped last
            assert self.victim.write_read__last(f"get {name}") == value

        # reset --------------------
        assert self.victim.write_read__last(f"RST") == Schema.ANSWER.OK

        # wait reset
        for i in range(3):
            if self.victim.write_read__last(f"get NAME"):
                break
            time.sleep(1)

        # check default -----------------
        assert self.victim.write_read__last(f"get {name}") in VALUE_SCHEMA


# =====================================================================================================================
def manual__try_connect_dev() -> None:
    """
    if tests did not work or stack on starting
    """
    Dev().connect()



def pytest_generate_tests(metafunc):
    pass
    # # вызывается один раз для каждой тестовой функции
    # funcarglist = metafunc.cls.params[metafunc.function.__name__]
    # argnames = sorted(funcarglist[0])
    # metafunc.parametrize(
    #     argnames, [[funcargs[name] for name in argnames] for funcargs in funcarglist]
    # )


class _TestClass:
    # карта, определяющая множество аргументов тестовой функции
    params = {
        "test_equals": [dict(a=1, b=2), dict(a=3, b=3)],
        "test_zerodivision": [dict(a=1, b=0)],
    }

    def test_equals(self, a, b):
        assert a == b

    def test_zerodivision(self, a, b):
        with pytest.raises(ZeroDivisionError):
            a / b





# =====================================================================================================================
if __name__ == "__main__":
    manual__try_connect_dev()
