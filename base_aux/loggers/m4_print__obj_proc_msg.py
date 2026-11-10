from typing import *


# =====================================================================================================================
class Print_ObjProcessMsg:
    """
    GOAL
    attempt create specialised standardised print function
    """
    _obj: Any
    name: str
    process: str

    def __init__(self, obj: Any | str | None = None, process: str | None = None):
        self._obj = obj
        if isinstance(obj, str):
            self.name = obj
        elif obj is None:
            self.name = ''
        else:
            self.name = obj.__class__.__name__
        self.process = process

    def print_pm(self, process: str | None = None, msg: str | None = None):
        name_part = self.name if self.name else ''

        process = process or self.process
        if process:
            process_part = f".{process}()"
        else:
            process_part = ''
        msg_part = msg if msg is not None else ''

        print(f'[{name_part}{process_part}]{msg_part}')

    def print_m(self, msg: str | None = None):
        self.print_pm(None, msg)


# ======================================================================================================================
if __name__ == "__main__":
    class VictimExample:
        pass

    victim = Print_ObjProcessMsg('hello', 'conn')
    victim.print_pm()   # [hello.conn()]

    victim = Print_ObjProcessMsg(None, 'conn')
    victim.print_pm()

    victim = Print_ObjProcessMsg(process='conn')
    victim.print_m("start") # [.conn()]start
    victim.print_m("finish")

    victim = Print_ObjProcessMsg(VictimExample())
    victim.print_m("start") # [VictimExample]start
    victim.print_m("finish")


# ======================================================================================================================
