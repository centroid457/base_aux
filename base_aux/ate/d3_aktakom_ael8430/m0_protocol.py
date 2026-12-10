# ======================================================================================================================
class ProtocolScpi_Ael83xx:
    # ID ------------------------
    VER = "SYST:VERS?"  # версия SCPI   =1999.0 =прибор следует стандарту SCPI 1999.0.
    IDN = "*IDN?"  # <manufacturer>,<model>,<serial>,<firmware>     =Array,3754A,0,1.32-1.00-1.0
    # Стандарт SCPI (IEEE 488.2) требует, чтобы *IDN? возвращал четыре поля, разделённые запятыми:
    # [Производитель, Модель, Серийный номер, Версия ПО]
    # Array (Array Electronic). Именно эта компания является OEM-производителем для многих брендов, включая AKTAKOM
    # Модель: 3754A. Это странно, так как ваш прибор — AEL-8340. Возможно, это внутреннее обозначение платы или контроллера, а не коммерческое имя.
    # Серийный номер: 0. Многие производители (например, Yokogawa) всегда возвращают 0 в этом поле.
    # Версия ПО: 1.32-1.00-1.0. Это трёхчастная версия прошивки (основной процессор, коммуникационная плата и т.д.)

    # недокументировано
    _NAME = "SYST:NAME?"    # TODO: проверить!
    _CHAN = "CHAN:ID?"      # TODO: проверить!

    # CONTROL -------------------
    RST = "*RST"

    LOCAL = "SYST:LOC"  # вернуться в локальный режим
    REMOTE = "SYST:REM"  # перейти в удалённый режим
    RWLOCK = "SYST:RWL"  # блокировка местного управления

    # DEBUG ---------------------
    ERR = "SYST:ERR?"  # следующая ошибка из очереди
    # -113,"Undefined header"
    # +0,"No error"
    BEEP = "syst:BEEPER?"

    # WORK ----------------------
    # ON OFF
    INP_STATE = "INP {ON|OFF}"  # или INP:STAT
    INP_STATE_Q = "INP?"  # прочитать состояние

    # MODE
    MODE = "SOUR:MODE"  # CVOLT | CURR | RES | POW  (проверьте по мануалу)
    FUNC = "SOUR:FUNC"  # функция источника

    # PROTECTOR ----------------------
    CURR_PROT_LEV = "CURR:PROT:LEV {I}"  # порог защиты по току
    CURR_PROT_ST = "CURR:PROT:STAT {ON|OFF}"
    CURR_PROT_DEL = "CURR:PROT:DEL {s}"  # задержка срабатывания

    INP_PROT_CLR = "INP:PROT:CLE"  # снять сработавшую защиту

    # MEAS ----------------------
    MEAS_CURR = "MEAS:CURR?"  # измеренный ток, А
    MEAS_VOLT = "MEAS:VOLT?"  # измеренное напряжение, В
    MEAS_RES = "MEAS:RES?"  # измеренное сопротивление, Ом
    MEAS_POW = "MEAS:POW?"  # измеренная мощность, Вт

    # TRIG ------------------------------------------------------------
    # SETUP=применится только то отвечает РЕЖИМУ!!!

    # --- базовые уставки --- работа вне окна триггера
    # CURR_LEV  = "CURR:LEV {v}"
    # VOLT_LEV  = "VOLT:LEV {v}"
    # RES_LEV   = "RES:LEV {v}"
    # POW_LEV   = "POW:LEV {v}"

    # --- триггерные уставки (независимые регистры!) ---
    CURR_TRIG = "CURR:LEV:TRIG {v}"
    VOLT_TRIG = "VOLT:LEV:TRIG {v}"
    RES_TRIG  = "RES:LEV:TRIG {v}"
    POW_TRIG  = "POW:LEV:TRIG {v}"

    # --- время удержания триггерного уровня ---
    # время работы в ОКНЕ триггера (transient) Trigger LEVel / Time at LEVel
    CURR_TLEV = "CURR:TLEV {s}"
    VOLT_TLEV = "VOLT:TLEV {s}"
    RES_TLEV  = "RES:TLEV {s}"
    POW_TLEV  = "POW:TLEV {s}"

    # --- сам триггер ---
    # ON
    TRIG_SOUR = "TRIG:SOUR {IMM|BUS|EXT}"
    TRIG_DEL  = "TRIG:DEL {t}"
    TRIG_IMM  = "TRIG:IMM"                  # IMM=программный запуск!
    TRIG_GRP  = "*TRG"
    INIT_CONT = "INIT:CONT {ON|OFF}"
    INIT_IMM  = "INIT:IMM"

    # SETUP ------------------------------------------------------------
    # вся работа идет по режиму!!!

    # 1=CURR ----------------------
    CURR_LIM       = "CURR:LIM {I}"           # ЕДИНЫЙ верхний предел тока
    # CURR:LIM — это единый предохранитель для всех источников задания.
    # Максимально допустимый ток, выше которого прибор не пустит ни уставку, ни динамику, ни триггер
    # защита от опечаток кода

    CURR_LEV       = "CURR:LEV {I}"           # установить ток, А
    CURR_LEV_Q     = "CURR:LEV?"              # прочитать уставку

    CURR_SLEW_POS  = "CURR:SLEW:POS {A/s}"    # скорость нарастания
    CURR_SLEW_NEG  = "CURR:SLEW:NEG {A/s}"    # скорость спада

    # 2=VOLT ----------------------
    VOLT_LIM = "VOLT:LIM {V}"

    VOLT_LEV = "VOLT:LEV {V}"
    VOLT_LEV_Q = "VOLT:LEV?"

    VOLT_START = "VOLT:STAR {V}"  # стартовое напряжение

    VOLT_SLEW_POS = "VOLT:SLEW:POS {V/s}"   # скорость нарастания
    VOLT_SLEW_NEG = "VOLT:SLEW:NEG {V/s}"   # скорость спада

    VOLT_PLUS_ST = "VOLT:PLUS:STAT {ON|OFF}"  # доп. источник +?
    VOLT_PLUS_LIM = "VOLT:PLUS:LIM {V}"

    # 3=POW ----------------------
    POW_LIM        = "POW:LIM {W}"

    POW_LEV        = "POW:LEV {W}"
    POW_LEV_Q      = "POW:LEV?"

    POW_SLEW_POS   = "POW:SLEW:POS"
    POW_SLEW_NEG   = "POW:SLEW:NEG"

    # 4=RES ----------------------
    # тоже есть

    # динамические испытания ------------------------------------
    LIST_STATE = "LIST:STAT {ON|OFF}"
    LIST_NUM = "LIST:NUM {n}"
    LIST_MEMO = "LIST:MEMO"
    LIST_STEPS = "LIST:STEPS {n}"
    LIST_STEP_EDIT = "LIST:STEP:EDIT {idx},{I},{t}"  # параметры шага
    LIST_COUNT = "LIST:COUNT {n}"  # число циклов
    LIST_CHAIN = "LIST:CHAIN"
    LIST_CLEAR = "LIST:CLE"
    LIST_SAVE = "LIST:SAVE"

    # Переходные процессы (Transient) ---------------------------
    TRANS_MODE = "TRANS:MODE"  # CONT | PULS | LIST
    TRANS_LTIME = "TRANS:LTIME {s}"  # время низкого уровня
    TRANS_HTIME = "TRANS:HTIME {s}"  # время высокого уровня
    TRANS_RTIME = "TRANS:RTIM {s}"  # время нарастания
    TRANS_FTIME = "TRANS:FTIM {s}"  # время спада


# ======================================================================================================================
