import time
import struct

from base_aux.ate.m1_devconn import DevConn_SerialText
from base_aux.ate.d5_dds6619.m1_protocol import *


# ======================================================================================================================
class Dds6619_SerialModbus(DevConn_SerialText):
    """
    DDS6619-039 по RS485, Modbus-RTU.
    """
    NAME: str = "DDS6619"
    ADDR: int = 1

    EOL = b""              # Modbus RTU — бинарный, без EOL
    BAUDRATE = 9600

    POST_WRITE_DELAY: float = 0.05
    TIMEOUT_CONNECT: float = 0.5
    TIMEOUT_WRITE: float = 0.5

    def __init__(self, *args, addr: int = None, **kwargs):
        if addr is not None:
            self.ADDR = addr
        super().__init__(*args, **kwargs)

    # ------------------------------------------------------------------------------------------------------------------
    # НИЗКИЙ УРОВЕНЬ — переопределяем строковые _write/_read из DevConn_SerialText под бинарный Modbus
    # ------------------------------------------------------------------------------------------------------------------
    def _write(self, data: bytes | str, _post_delay: float | None = None) -> int:
        if isinstance(data, str):
            data = data.encode()

        if not data:
            return 0

        _post_delay = _post_delay or self.POST_WRITE_DELAY

        try:
            self._conn.reset_input_buffer()
            print(f"[{self._address}]_write TRY [{data.hex(':').upper()}]")
            result = self._conn.write(data)
            self._conn.flush()
            print(f"[{self._address}]_write OK {result=}")
            time.sleep(_post_delay)
            return result
        except Exception as exc:
            print(f"[{self._address}]_write FAIL {exc!r}")
            return 0

    def _read(self, rtimeout: float = None) -> bytes | None:
        print(f"[{self._address}]_read TRY")

        old_timeout = None
        if rtimeout is not None:
            old_timeout = self._conn.timeout
            self._conn.timeout = rtimeout

        try:
            result = self._conn.read(64)
            print(f"[{self._address}]_read [{result.hex(':').upper() if result else '<empty>'}]")
            return result or None
        except Exception as exc:
            print(f"[{self._address}]_read FAIL {exc!r}")
            return None
        finally:
            if old_timeout is not None:
                self._conn.timeout = old_timeout

    # ------------------------------------------------------------------------------------------------------------------
    def _query(self, data: bytes, _retry: int = 3, _retry_timeout: float = 0.2) -> bytes | None:
        for _ in range(_retry):
            if self._write(data):
                result = self._read()
                if result:
                    return result
            time.sleep(_retry_timeout)
        return None

    # ------------------------------------------------------------------------------------------------------------------
    def _validate_connection(self) -> bool:
        # читаем baud rate (0x0000, 0x03, count=2) — должно быть 9600.0
        frame = Layouts_Dds6619.request__read.build(
            addr=self.ADDR, cmd=0x03, reg=Regs_Dds6619.BAUD_RATE[0], count=2,
        )
        responce = self._query(frame)
        if not responce:
            print(f"[{self._address}]_validate_connection FAIL: no response")
            return False

        if len(responce) != 9 or responce[1] != 0x03:
            print(f"[{self._address}]_validate_connection FAIL: bad len/cmd [{responce.hex(':')}]")
            return False

        parsed = Layouts_Dds6619.response__read_float.parse__to_dict(responce)
        baud = parsed['value']
        if abs(baud - 9600.0) > 0.01:
            print(f"[{self._address}]_validate_connection FAIL: baud={baud}")
            return False

        print(f"[{self._address}]_validate_connection OK (baud={baud})")
        return True

    def get_ids(self) -> dict[str, str]:
        result = dict()
        result['BAUD_RATE']    = str(self._query_reg__float(0x0000))
        result['CHECK_BIT']    = str(self._query_reg__float(0x0002))
        result['DEV_ADDRESS']  = str(self._query_reg__float(0x0008))
        return result

    # ==================================================================================================================
    # БАЗОВЫЕ ЧТЕНИЯ
    # ==================================================================================================================
    def _query_reg(self, cmd: int, reg: int, count: int) -> bytes | None:
        frame = Layouts_Dds6619.request__read.build(
            addr=self.ADDR, cmd=cmd, reg=reg, count=count,
        )
        return self._query(frame)

    # ------------------------------------------------------------------------------------------------------------------
    def _query_reg__int(self, reg: int, scale: float = 1.0, cmd: int = 0x04) -> float | None:
        responce = self._query_reg(cmd, reg, 1)
        if not responce or len(responce) != 7 or responce[1] != cmd:
            return None
        val = Layouts_Dds6619.response__read_int.parse__to_dict(responce)['value']
        return val * scale

    def _query_reg__long(self, reg: int, scale: float = 1.0, cmd: int = 0x04) -> float | None:
        responce = self._query_reg(cmd, reg, 2)
        if not responce or len(responce) != 9 or responce[1] != cmd:
            return None
        return Layouts_Dds6619.response__read_long.parse__to_dict(responce)['value'] * scale

    def _query_reg__float(self, reg: int, cmd: int = 0x03) -> float | None:
        responce = self._query_reg(cmd, reg, 2)
        if not responce or len(responce) != 9 or responce[1] != cmd:
            return None
        return Layouts_Dds6619.response__read_float.parse__to_dict(responce)['value']

    # ==================================================================================================================
    # USER METHs
    # ==================================================================================================================
    def get_meas(self) -> dict:
        result = dict()
        result['voltage_V'] = self._query_reg__int(Regs_Dds6619.VOLTAGE_dV[0], Regs_Dds6619.VOLTAGE_dV[1])
        result['current_A'] = self._query_reg__int(Regs_Dds6619.CURRENT_cA[0], Regs_Dds6619.CURRENT_cA[1])
        result['power_W'] = self._query_reg__int(Regs_Dds6619.POWER_W[0], Regs_Dds6619.POWER_W[1])
        result['power_factor'] = self._query_reg__int(Regs_Dds6619.POWER_FACTOR_m[0], Regs_Dds6619.POWER_FACTOR_m[1])
        result['frequency_Hz'] = self._query_reg__int(Regs_Dds6619.FREQUENCY_dHz[0], Regs_Dds6619.FREQUENCY_dHz[1])

        result['energy_total_kWh'] = self._query_reg__long(Regs_Dds6619.ENERGY_TOTAL_ckWh[0], Regs_Dds6619.ENERGY_TOTAL_ckWh[1])
        result['energy_pos_kWh'] = self._query_reg__long(Regs_Dds6619.ENERGY_POS_ckWh[0], Regs_Dds6619.ENERGY_POS_ckWh[1])
        result['energy_rev_kWh'] = self._query_reg__long(Regs_Dds6619.ENERGY_REV_cWh[0], Regs_Dds6619.ENERGY_REV_cWh[1])
        result['energy_react_kVarh'] = self._query_reg__long(Regs_Dds6619.ENERGY_REACTIVE_ckVarh[0], Regs_Dds6619.ENERGY_REACTIVE_ckVarh[1])

        for k, v in result.items():
            print(f"\t{k}: [{v}]")
        return result

    def get_setts(self) -> dict:
        result = dict()
        result['baud_rate']    = self._query_reg__float(Regs_Dds6619.BAUD_RATE[0])
        result['check_bit']    = self._query_reg__float(Regs_Dds6619.CHECK_BIT[0])
        result['mail_address'] = self._query_reg__float(Regs_Dds6619.DEV_ADDRESS[0])

        for k, v in result.items():
            print(f"\t{k}: [{v}]")
        return result


# ======================================================================================================================
