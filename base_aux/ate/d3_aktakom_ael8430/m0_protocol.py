# ======================================================================================================================
class ProtocolScpi_Ael83xx:
    # ЗНАЧЕНЕИЯ ON/OFF - можно заменить на 0/1!!!!

    # ID ------------------------
    VER_SCPI = "SYST:VERS?"  # версия SCPI   =1999.0 =прибор следует стандарту SCPI 1999.0.
    VER_HARD = "HARD:VERS?"  #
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
    RST = "*RST"    # to defaults!

    # ============================================================
    # LOCK
    LOCAL = "SYST:LOC"  # вернуться в локальный режим
    REMOTE = "SYST:REM"  # перейти в удалённый режим
    RWLOCK = "SYST:RWL"  # блокировка местного управления

    # ============================================================
    # DEBUG ---------------------
    ERR = "SYST:ERR?"  # следующая ошибка из очереди
    # -113,"Undefined header"
    # +0,"No error"
    BEEP = "syst:BEEPER?"   # TODO: есть ли он???
    SELFTEST = "*TST?"      # selftest --> 0=good n>0=fail

    # ============================================================
    # PROTECTOR=OCP только! нет других OVP/OPP
    OCP_LEV = "CURR:PROT:LEV {}"  # порог защиты по току
    OCP_DELAY = "CURR:PROT:DELay {}"  # задержка срабатывания
    OCP_STATE = "CURR:PROT:STATe {}"    # ON|OFF

    OCP_CLR = "INP:PROT:CLE"  # снять сработавшую защиту

    # ============================================================
    # WORK ----------------------
    # ON OFF
    INP_STATE = "INP {}"  # ON|OFF=или INP:STAT
    INP_STATE_Q = "INP?"  # прочитать состояние

    # MEAS
    MEAS_CURR = "MEAS:CURR?"  # измеренный ток, А
    MEAS_VOLT = "MEAS:VOLT?"  # измеренное напряжение, В
    MEAS_RES = "MEAS:RES?"  # измеренное сопротивление, Ом
    MEAS_POW = "MEAS:POW?"  # измеренная мощность, Вт

    # ============================================================
    # MODES

    # 0=MODE ----------------------
    MODE_VARIANTS = ['CCL', 'CCH', 'CVL', 'CVH', 'CRL', 'CRH', 'CP']
    MODE = "MODE {}"  # [CCL/CCH +CVL/CVH +CRL/CRH +CP]
    FUNC = "FUNC {}"  # функция источника [STATic/TRANSIENT/LIST]

    # 1=CURR ----------------------
    CURR_LIM       = "CURR:LIM {}"           # ЕДИНЫЙ верхний предел тока
    # CURR:LIM — это единый предохранитель для всех источников задания.
    # Максимально допустимый ток, выше которого прибор не пустит ни уставку, ни динамику, ни триггер
    # защита от опечаток кода

    CURR_LEV       = "CURR:LEV {}"           # установить ток, А
    CURR_LEV_Q     = "CURR:LEV?"              # прочитать уставку

    CURR_SLEW_POS  = "CURR:SLEW:POS {}"    # скорость нарастания
    CURR_SLEW_NEG  = "CURR:SLEW:NEG {}"    # скорость спада

    # 2=VOLT ----------------------
    VOLT_LIM = "VOLT:LIM {}"

    VOLT_LEV = "VOLT:LEV {}"
    VOLT_LEV_Q = "VOLT:LEV?"

    VOLT_START = "VOLT:STAR {}"  # стартовое напряжение

    VOLT_SLEW_POS = "VOLT:SLEW:POS {}"   # скорость нарастания
    VOLT_SLEW_NEG = "VOLT:SLEW:NEG {}"   # скорость спада

    VOLT_PLUS_ST = "VOLT:PLUS:STAT {}"  #=ON|OFF доп. источник +?
    VOLT_PLUS_LIM = "VOLT:PLUS:LIM {}"

    # 3=POW ----------------------
    POW_LIM        = "POW:LIM {}"

    POW_LEV        = "POW:LEV {}"
    POW_LEV_Q      = "POW:LEV?"

    POW_SLEW_POS   = "POW:SLEW:POS {}"
    POW_SLEW_NEG   = "POW:SLEW:NEG {}"

    # 4=RES ----------------------
    # тоже есть

    # ============================================================
    # TRIGGER

    # MDOE=применится только то настроенному РЕЖИМУ!!!

    # --- базовые уставки --- работа вне окна триггера
    # CURR_LEV  = "CURR:LEV {}"
    # VOLT_LEV  = "VOLT:LEV {}"
    # RES_LEV   = "RES:LEV {}"
    # POW_LEV   = "POW:LEV {}"

    # --- триггерные уставки (независимые регистры!) ---
    CURR_TRIG = "CURR:LEV:TRIG {}"
    VOLT_TRIG = "VOLT:LEV:TRIG {}"
    RES_TRIG  = "RES:LEV:TRIG {}"
    POW_TRIG  = "POW:LEV:TRIG {}"

    # --- время удержания триггерного уровня ---
    # время работы в ОКНЕ триггера (transient) Trigger LEVel / Time at LEVel
    CURR_TLEV = "CURR:TLEV {}"
    VOLT_TLEV = "VOLT:TLEV {}"
    RES_TLEV  = "RES:TLEV {}"
    POW_TLEV  = "POW:TLEV {}"

    # ============================================================
    # TRIGGER SUBSYSTEM

    # --- источник триггера -------------------------------------------------
    # ON
    # IMMediate | BUS | EXTernal
    #   IMM  — программный (TRIGger:IMMediate)
    #   BUS  — по шине (*TRG / Group Execute Trigger)
    #   EXT  — внешний сигнал на входе Trigger
    TRIG_SOUR = "TRIGger:SOURce {}" # [IMMediate|BUS|EXTernal]
    TRIG_SOUR_Q = "TRIGger:SOURce?"

    # --- задержка триггера -------------------------------------------------
    # время от прихода триггера до применения триггерного уровня, секунды
    TRIG_DEL = "TRIGger:DELay {}"
    TRIG_DEL_Q = "TRIGger:DELay?"
    TRIG_DEL_MIN = "TRIGger:DELay? MIN"
    TRIG_DEL_MAX = "TRIGger:DELay? MAX"

    # --- немедленный (программный) триггер ---------------------------------
    # без параметра: просто «выстрелить» сейчас
    TRIG_IMM = "TRIGger:IMMediate"

    # --- групповой триггер (IEEE 488.1 GET) --------------------------------
    # общая команда, длинной формы нет — всегда "*TRG"
    TRIG_GRP = "*TRG"

    # --- функция триггера (если поддерживается прошивкой) ------------------
    TRIG_FUNC = "TRIGger:FUNCtion"
    TRIG_FUNC_Q = "TRIGger:FUNCtion?"

    # --- инициация ---------------------------------------------------------
    # CONTinuous ON  — после отработки сразу ждать следующий триггер
    # CONTinuous OFF — после одного триггера вернуться в idle
    INIT_CONT = "INITiate:CONTinuous {}"    # [ON|OFF]
    INIT_CONT_Q = "INITiate:CONTinuous?"

    # IMMediate — перевести прибор в состояние «ожидание триггера» (один раз) - в чем отличие от обычного??
    INIT_IMM = "INITiate:IMMediate"

    # ============================================================
    # Examples
    # динамические испытания ------------------------------------
    LIST_STATE = "LIST:STAT {ON|OFF}"
    LIST_NUM = "LIST:NUM {n}"
    LIST_MEMO = "LIST:MEMO"
    LIST_STEPS = "LIST:STEPS {n}"
    LIST_STEP_EDIT = "LIST:STEP:EDIT {idx},{I},{t}"     # параметры шага
    LIST_COUNT = "LIST:COUNT {n}"                       # число циклов
    LIST_CHAIN = "LIST:CHAIN"
    LIST_CLEAR = "LIST:CLE"
    LIST_SAVE = "LIST:SAVE"

    # Переходные процессы (Transient) ---------------------------
    TRANS_MODE = "TRANS:MODE"  # CONT | PULS | LIST
    TRANS_LTIME = "TRANS:LTIME {s}"     # время низкого уровня
    TRANS_HTIME = "TRANS:HTIME {s}"     # время высокого уровня
    TRANS_RTIME = "TRANS:RTIM {s}"      # время нарастания
    TRANS_FTIME = "TRANS:FTIM {s}"      # время спада


# ======================================================================================================================
