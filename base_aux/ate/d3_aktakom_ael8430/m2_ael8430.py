import json

from base_aux.ate.d3_aktakom_ael8430.m1_protocol import ProtocolScpi_Ael83xx
from base_aux.ate.m1_devconn import DevConn_SerialText
from base_aux.aux_eq.m4_eq_valid3_derivatives import *
from base_aux.buses.d1_addresses.m1_addresses_serial import *


# ======================================================================================================================
class AktakomAel8340_SerialTextScpi(DevConn_SerialText):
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
        return response == ProtocolScpi_Ael83xx.ERR_RESPONCSE__SUCCESS

    def _validate_connection(self) -> bool:
        idn = self._query(ProtocolScpi_Ael83xx.IDN)
        if idn and self.IDN_EQ == idn:
            print(f"[{self._address}]_validate_connection OK [{idn=}]")
            self.idn = idn
            return True

        return False

    def get_ids(self) -> dict[str, str]:
        result = dict()
        result['IDN'] = self._query(ProtocolScpi_Ael83xx.IDN)
        result['VER_SCPI'] = self._query(ProtocolScpi_Ael83xx.VER_SCPI)
        # result['VER_HARD'] = self._query(ProtocolScpi_Ael83xx.VER_HARD)   # нет такого!!!
        return result

    # ==================================================================================================================
    # USER METHs

    def get_all_params(self) -> dict[str, str | int | float]:
        settings = {
            # IDN
            "SYST:VERS?": None,
            "*IDN?": None,

            # OCP
            "CURR:PROT:LEV {}": None,       # [0] порог защиты по току
            "CURR:PROT:DELay {}": None,     # [0] задержка срабатывания
            "CURR:PROT:STATe {}": None,  # [0] ON|OFF

            #
            "SOURCE:MODE {}": None,
            "SOURCE:FUNC {}": None,

            # ----------------------------------------------------------------------------------------------------------
            # subsyst-1=CURR
            "CURR:LIM {}": None,
            "CURR:LEV {}": None,
            "CURR:LEV:TRIG {}": None,
            "CURR:TLEV {}": None,
            "CURR:SLEW:POS {}": None,
            "CURR:SLEW:NEG {}": None,

            # subsyst-2=VOLT
            "VOLT:LIM {}": None,
            "VOLT:LEV {}": None,
            "VOLT:LEV:TRIG {}": None,
            "VOLT:TLEV {}": None,
            "VOLT:SLEW:POS {}": None,
            "VOLT:SLEW:NEG {}": None,

            # subsyst-3=RES
            "RES:LIM {}": None,
            "RES:LEV {}": None,
            "RES:LEV:TRIG {}": None,
            "RES:TLEV {}": None,
            "RES:SLEW:POS {}": None,
            "RES:SLEW:NEG {}": None,

            # subsyst-4=POW
            "POW:LIM {}": None,
            "POW:LEV {}": None,
            "POW:LEV:TRIG {}": None,
            "POW:TLEV {}": None,
            "POW:SLEW:POS {}": None,
            "POW:SLEW:NEG {}": None,

            # ----------------------------------------------------------------------------------------------------------
            # trig-1=TRIG
            "TRIGger:SOURce {}": None,
            "TRIGger:DELay {}": None,
            "TRIGger:FUNCtion {}": None,
            "INITiate:CONTinuous {}": None,

            # trig-2=TRANS
            "TRANS:STATe {}": None,
            "TRANS:SOURCE_MODE {}": None,
            "TRANS:LTIME {}": None,
            "TRANS:HTIME {}": None,
            "TRANS:RTIM {}": None,
            "TRANS:FTIM {}": None,
        }
        for cmd in settings:
            value = self._query(cmd.replace(" {}", "?"))
            settings[cmd] = value

        print(json.dumps(settings, indent=2))

    # ------------------------------------------------------------------------------------------------------------------
    def reset_defaults(self) -> bool:
        return self._write_w_validation(ProtocolScpi_Ael83xx.RST)

    def beep(self) -> bool:
        return self._write_w_validation(ProtocolScpi_Ael83xx.BEEP)

    def selftest(self) -> bool:
        # FIXME: - кажется этого нет! хотя команда отрабатывает без ошибки!
        return self._query__bool(ProtocolScpi_Ael83xx.SELFTEST)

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
        return self._query__float(ProtocolScpi_Ael83xx.MEAS_CURR)

    def measure_v(self) -> float | None:
        return self._query__float(ProtocolScpi_Ael83xx.MEAS_VOLT)

    def measure_r(self) -> float | None:
        return self._query__float(ProtocolScpi_Ael83xx.MEAS_RES)

    def measure_p(self) -> float | None:
        return self._query__float(ProtocolScpi_Ael83xx.MEAS_POW)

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
            if not self._write_w_validation(ProtocolScpi_Ael83xx.TRIG_CALL_IMM): return False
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
