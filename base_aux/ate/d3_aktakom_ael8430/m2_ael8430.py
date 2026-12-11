from base_aux.ate.d3_aktakom_ael8430.m1_protocol import ProtocolScpi_Ael83xx
from base_aux.ate.m1_devconn import DevConn_Serial
from base_aux.aux_eq.m4_eq_valid3_derivatives import *
from base_aux.buses.d1_addresses.m1_addresses_serial import *


# ======================================================================================================================
class AktakomAel8340_ScpiSerial(DevConn_Serial):
    IDN_EQ = EqValid_ContainStrIc("Array,3754A")
    EOL = b"\r\n"
    BAUDRATE = 9600

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._mode_subsystem = "CURR"

    # ------------------------------------------------------------------------------------------------------------------
    def _check__last_cmd__success(self) -> bool | None:
        if not self._write(ProtocolScpi_Ael83xx.ERR):
            return

        response = self._read()
        return response == '+0,"No error"'

    def _validate_connection(self) -> bool:
        idn = self._query(ProtocolScpi_Ael83xx.IDN)
        if idn and self.IDN_EQ == idn:
            print(f"[{self._address}]_validate_connection OK [{idn=}]")
            self.idn = idn
            return True

        return False

    # ==================================================================================================================
    # USER METHs
    def get_ids(self) -> dict[str, str]:
        result = dict()
        result['IDN'] = self._query(ProtocolScpi_Ael83xx.IDN)
        result['VER_SCPI'] = self._query(ProtocolScpi_Ael83xx.VER_SCPI)
        result['VER_HARD'] = self._query(ProtocolScpi_Ael83xx.VER_HARD)
        return result

    # ------------------------------------------------------------------------------------------------------------------
    def reset_defaults(self) -> bool:
        return self._write_w_validation(ProtocolScpi_Ael83xx.RST)

    def beep(self) -> bool:
        return self._write_w_validation(ProtocolScpi_Ael83xx.BEEP)

    def selftest(self) -> bool:
        result = self._query(ProtocolScpi_Ael83xx.SELFTEST, func_result=int)
        return result == 0

    # ------------------------------------------------------------------------------------------------------------------
    def control_lock(self, local: bool = None, remote: bool = None, rwlock: bool = None) -> bool:
        if local is not None:
            if not self._write_w_validation(ProtocolScpi_Ael83xx.LOCAL): return False

        if remote:
            if not self._write_w_validation(ProtocolScpi_Ael83xx.REMOTE): return False

        if rwlock:
            if not self._write_w_validation(ProtocolScpi_Ael83xx.RWLOCK): return False

        # final ------
        return True

    # ------------------------------------------------------------------------------------------------------------------
    def control_ocp(self, lev: float = None, delay: float = None, state: bool = None, clear: bool = None) -> bool:
        if lev is not None:
            if not self._write_w_validation(ProtocolScpi_Ael83xx.OCP_LEV.format(lev)): return False

        if delay is not None:
            if not self._write_w_validation(ProtocolScpi_Ael83xx.OCP_DELAY.format(delay)): return False

        if state is not None:
            if not self._write_w_validation(ProtocolScpi_Ael83xx.OCP_STATE.format(state)): return False

        if clear:
            if not self._write_w_validation(ProtocolScpi_Ael83xx.OCP_CLR): return False

        # final ------
        return True

    # ------------------------------------------------------------------------------------------------------------------
    def control_onoff(self, state: bool | int) -> bool:
        return self._write_w_validation(ProtocolScpi_Ael83xx.STATE_ONOFF.format(1 if state else 0))

    def control_abort(self) -> bool:
        return self._write_w_validation(ProtocolScpi_Ael83xx.ABORT_TRIG_TRANS)

    # ------------------------------------------------------------------------------------------------------------------
    def measure_a(self) -> float | None:
        return self._query_float(ProtocolScpi_Ael83xx.MEAS_CURR)

    def measure_v(self) -> float | None:
        return self._query_float(ProtocolScpi_Ael83xx.MEAS_VOLT)

    def measure_r(self) -> float | None:
        return self._query_float(ProtocolScpi_Ael83xx.MEAS_RES)

    def measure_p(self) -> float | None:
        return self._query_float(ProtocolScpi_Ael83xx.MEAS_POW)

    # ------------------------------------------------------------------------------------------------------------------
    def control_subsystem(
            self,
            mode: str = None,
            func: str = None,

            lim: float = None,
            lev: float = None,
            slewp: float = None,
            slewn: float = None,

            trig_lev: float = None,
            trans_tlev: float = None,
    ) -> bool | NoReturn:
        # MODE ---------------------------------------------
        if mode is not None:
            mode = mode.upper()
            if mode.startswith("CC"):
                mode_subsystem = 'CURR'
            elif mode.startswith("CV"):
                mode_subsystem = 'VOLT'
            elif mode.startswith("CR"):
                mode_subsystem = 'RES'
            elif mode.startswith("CP"):
                mode_subsystem = 'POW'

            self._mode_subsystem = mode_subsystem

            if mode not in ProtocolScpi_Ael83xx.VARIANTS__MODE:
                raise Exception(f"{mode=}! {ProtocolScpi_Ael83xx.VARIANTS__MODE}")

            if not self._write_w_validation(ProtocolScpi_Ael83xx.SOURCE_MODE.format(mode)): return False

        # ---------------------------------------------
        if func is not None:
            if func not in ProtocolScpi_Ael83xx.VARIANTS__FUNC:
                raise Exception(f"{func=}! {ProtocolScpi_Ael83xx.VARIANTS__FUNC}")
            if not self._write_w_validation(ProtocolScpi_Ael83xx.SOURCE_FUNC.format(func)): return False

        # values ---------------------------------------------
        if lim is not None:
            if not self._write_w_validation(ProtocolScpi_Ael83xx.MODE_LIM.format(self._mode_subsystem, lim)): return False
        if lev is not None:
            if not self._write_w_validation(ProtocolScpi_Ael83xx.MODE_LEV.format(self._mode_subsystem, lim)): return False

        if slewp is not None:
            if not self._write_w_validation(ProtocolScpi_Ael83xx.MODE_SLEQ_P.format(self._mode_subsystem, slewp)): return False
        if slewn is not None:
            if not self._write_w_validation(ProtocolScpi_Ael83xx.MODE_SLEQ_N.format(self._mode_subsystem, slewn)): return False

        if trig_lev is not None:
            if not self._write_w_validation(ProtocolScpi_Ael83xx.MODE_LEV_TRIG.format(self._mode_subsystem, trig_lev)): return False
        if trans_tlev is not None:
            if not self._write_w_validation(ProtocolScpi_Ael83xx.MODE_TLEV_TRANS.format(self._mode_subsystem, trans_tlev)): return False

        # final ------
        return True

    # ------------------------------------------------------------------------------------------------------------------
    def control_trig(
            self,
            source: str = None,
            delay: float = None,
            init: bool = True,
            call: bool = None,
            abort: bool = None,
    ) -> bool | NoReturn:
        if source is not None:
            if not self._write_w_validation(ProtocolScpi_Ael83xx.TRIG_SOUR.format(source)): return False

        if delay is not None:
            if not self._write_w_validation(ProtocolScpi_Ael83xx.TRIG_DEL.format(delay)): return False

        if init:
            if not self._write_w_validation(ProtocolScpi_Ael83xx.TRIG_INIT_IMM): return False

        if call:
            if not self._write_w_validation(ProtocolScpi_Ael83xx.TRIG_CALL): return False
        if abort:
            if not self._write_w_validation(ProtocolScpi_Ael83xx.ABORT_TRIG_TRANS): return False

        # final ------
        return True

    # ------------------------------------------------------------------------------------------------------------------
    def control_trans(
            self,
            mode: str = None,

            ltime: float = None,
            htime: float = None,

            rtime: float = None,
            ftime: float = None,

            abort: bool = None,
    ) -> bool | NoReturn:
        if mode is not None:
            if mode not in ProtocolScpi_Ael83xx.TRANS_MODE__VARIANTS:
                raise Exception(f"{mode=}! {ProtocolScpi_Ael83xx.TRANS_MODE__VARIANTS}")

            if not self._write_w_validation(ProtocolScpi_Ael83xx.TRANS_MODE.format(mode)): return False

        if ltime is not None:
            if not self._write_w_validation(ProtocolScpi_Ael83xx.TRANS_LTIME.format(ltime)): return False
        if htime is not None:
            if not self._write_w_validation(ProtocolScpi_Ael83xx.TRANS_HTIME.format(htime)): return False

        if rtime is not None:
            if not self._write_w_validation(ProtocolScpi_Ael83xx.TRANS_RTIME.format(rtime)): return False
        if ftime is not None:
            if not self._write_w_validation(ProtocolScpi_Ael83xx.TRANS_FTIME.format(ftime)): return False

        if abort is not None:
            if not self._write_w_validation(ProtocolScpi_Ael83xx.ABORT_TRIG_TRANS): return False

        # final ------
        return True


# ======================================================================================================================
class Test1:
    def test1__get_detected__first(self):
        dev = AktakomAel8340_ScpiSerial._get_detected__first()
        assert dev is not None

    def test2__values(self):
        dev = AktakomAel8340_ScpiSerial._get_detected__first()
        assert dev is not None
        dev.measure_a()
        dev.measure_v()
        dev.measure_r()
        dev.measure_p()


# ======================================================================================================================
class Test0_Examples:
    def test1__show_common(self):
        with AktakomAel8340_ScpiSerial("COM3") as dev:
            # 1. Инициализация
            dev._write_w_validation("*RST")
            dev._write_w_validation("*CLS")
            print(dev._query("*IDN?"))

            # 2. Режим стабилизации тока (CC), 2 А
            dev._write_w_validation("SOUR:SOURCE_MODE CURR")
            dev._write_w_validation("CURR:LIM 5.0")
            dev._write_w_validation("CURR:LEV 2.0")
            dev._write_w_validation("CURR:SLEW:POS 1.0")
            dev._write_w_validation("CURR:SLEW:NEG 1.0")

            # 3. Защита по току 4.5 А, задержка 10 мс
            dev._write_w_validation("CURR:PROT:LEV 4.5")
            dev._write_w_validation("CURR:PROT:DEL 0.01")
            dev._write_w_validation("CURR:PROT:STAT ON")

            # 4. Включить нагрузку
            dev._write_w_validation("INP ON")
            time.sleep(0.2)

            # 5. Измерения
            print("I =", dev._query("MEAS:CURR?"), "A")
            print("V =", dev._query("MEAS:VOLT?"), "V")
            print("P =", dev._query("MEAS:POW?"), "W")

            # 6. Выключить
            dev._write_w_validation("INP OFF")
            print(dev._query("SYST:ERR?"))

    # ==================================================================================================================
    def test2__show_trigger(self):
        with AktakomAel8340_ScpiSerial("COM3") as dev:
            # пример использования триггера
            dev._write_w_validation("SOUR:SOURCE_MODE CURR")
            dev._write_w_validation("CURR:LEV 1.0")          # базовый 1 А
            dev._write_w_validation("CURR:LEV:TRIG 5.0")     # триггерный 5 А   (CURR_TRIG)
            dev._write_w_validation("TRIG:SOUR IMM")         # источник — программный
            dev._write_w_validation("TRIG:DEL 0")            # без задержки
            dev._write_w_validation("INP ON")                # нагрузка на базовом 1 А
            time.sleep(0.1)
            dev._write_w_validation("INIT")                  # инициализация перез запуском
            dev._write_w_validation("TRIG:IMM")              # ВЫСТРЕЛ: 1 А → 5 А
            time.sleep(0.1)
            dev._write_w_validation("ABORT")                  # инициализация перез запуском

            """
ABORT
This command only affects the trigger fuction. It clears all pending trigger settings, all pending trigger operation in
transient or sequence test. It causes the trigger system return to the idel status. It also resets the WTG Bit of the
Operation Condition Register.
Command Syntax: ABORt

Example: 
    SOURCE_MODE CCH        Set the electronic load to enter into CCH mode;
    CURR:TRIG 4     Set the trigger current value to 4A;
    INIT            Perform a trigger initialization;
    CURR:TRIG?      Query the trigger current level;
        4.000E+0 The returned value is 4A;
    TRIG            Send a trigger signal to conduct a trigger operation;
                    The immediate current level is 4A;
    CURR:TRIG 6     Set the trigger current level to 6A;
    INIT            Perform a trigger initialization;
    ABOR            Abort all peding trigger settings and return the trigger system to the idle status;
    CURR:TRIG?      Query the trigger current level;
        4.000E+0 The returned value is still 4A
    TRIG            Send a trigger signal to conduct a trigger operation;
        The trigger current value cannot be trigger and is needed to be reset
            """


# ======================================================================================================================
