from typing import *
from base_aux.aux_eq.m2_eq_aux import Base_EqValid
from base_aux.base_nest_dunders.m1_init1_source import NestInit_Source


# ======================================================================================================================
class TreeItem:
    settings: dict
    wr_validators: list[tuple[str | Any, Base_EqValid | str | Any]]

    result: str | Any | None = None

    def __init__(self, settings: dict = None, wr_validators: list = None):
        self.settings = settings or {}
        self.wr_validators = wr_validators

    def define_result(self, result: Any) -> None:
        self.result = result

    @property
    def detected(self) -> bool:
        return self.result is not None


# ======================================================================================================================
class Tree:
    pass


# ======================================================================================================================
class DictHashable(NestInit_Source):
    SOURCE: dict[Any, Any]

    def __repr__(self) -> str:
        return str(self)

    def __str__(self) -> str:
        result = f"{self.__class__.__name__}("
        for key, value in self.SOURCE.items():
            try:
                key = str(key)
            except Exception as exc:
                key = exc

            try:
                value = str(value)
            except Exception as exc:
                value = str(exc)

            result += f"{key}={value},"

        if result.endswith(","):
            result = result[:-1]

        result += ")"
        return result

    def __hash__(self) -> int:
        return hash(str(self))


addresses = {
    DictHashable(dict(baudrate=1200)): {
        'name': {
            "ATC": {
                "index": {
                    "1": None,
                    "2": None,
                    "3": None,
                },
            },
            "PTB": {
                "index": {
                    "1": None,
                    "2": None,
                    "3": None,
                    "4": None,
                    "5": None,
                    "6": None,
                    "7": None,
                    "8": None,
                },
            },
        }
    }
}


# ======================================================================================================================
if __name__ == "__main__":
    print(f"{addresses=}")


# ======================================================================================================================
