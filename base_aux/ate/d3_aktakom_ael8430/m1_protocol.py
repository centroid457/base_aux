# ======================================================================================================================
class ProtocolScpi_Ael83xx:
    # ЗНАЧЕНЕИЯ ON/OFF - можно заменить на 0/1!!!!
    # ЧТЕНИЕ ЗНАЧЕНИЙ
    # TRIG_DEL_Q = "TRIGger:DELay?"
    # TRIG_DEL_MIN = "TRIGger:DELay? MIN"
    # TRIG_DEL_MAX = "TRIGger:DELay? MAX"

    # ID ------------------------
    VER_SCPI = "SYST:VERS?"  # версия SCPI   =1999.0 =прибор следует стандарту SCPI 1999.0.
    # VER_HARD = "HARD:VERS?"  # нет такого!!!
    IDN = "*IDN?"  # <manufacturer>,<model>,<serial>,<firmware>     =Array,3754A,0,1.32-1.00-1.0
    # Стандарт SCPI (IEEE 488.2) требует, чтобы *IDN? возвращал четыре поля, разделённые запятыми:
    # [Производитель, Модель, Серийный номер, Версия ПО]
    # Array (Array Electronic)
    # Именно эта компания является OEM-производителем для многих брендов, включая AKTAKOM
    # при включении устройства на экране первые пара секунд отображается именно это название с логотипом!!! поэтому обмана никакаого нет!
    # Модель: 3754A.
    # Это странно, так как ваш прибор — AEL-8340. Возможно, это внутреннее обозначение платы или контроллера, а не коммерческое имя.
    # Серийный номер: 0. Многие производители (например, Yokogawa) всегда возвращают 0 в этом поле.
    # Версия ПО: 1.32-1.00-1.0. Это трёхчастная версия прошивки (основной процессор, коммуникационная плата и т.д.)

    # недокументировано
    # _NAME = "SYST:NAME?"    # нет такого!!!
    # _CHAN = "CHAN:ID?"      # нет такого!!!

    # CONTROL -------------------
    RST = "*RST"    # to defaults! непонятно что сбрасывает! MODE остается! INP ON остается!

    # ============================================================
    # LOCK
    # главная причина всего этого - не переключить управление а заблокировать локальное!!!
    # без явных действий все работает везде!!!
    LOCAL = "SYST:LOC"  # вернуться в локальный режим
    REMOTE = "SYST:REM"  # перейти в удалённый режим
    RWLOCK = "SYST:RWL"  # блокировка местного управления

    # ============================================================
    # DEBUG ---------------------
    ERR = "SYST:ERR?"  # следующая ошибка из очереди
    # -113,"Undefined header"
    # +0,"No error"
    # когда есть ошибка в очереди - на экране горит надпись красная ERROR
    # и как только очередь пустеет - она пропадает!!!
    ERR_RESPONCSE__SUCCESS = '+0,"No error"'
    BEEP = "syst:BEEPER?"
    SELFTEST = "*TST?"      # кажется вообще полный игнор!!! selftest --> 0=good n>0=fail сколько ждать то??? никакой индикации!!

    # ============================================================
    # PROTECTOR=OCP только! нет других OVP/OPP
    OCP_LEV = "CURR:PROT:LEV {}"  # [0] порог защиты по току
    OCP_DELAY = "CURR:PROT:DELay {}"  # [0] задержка срабатывания
    OCP_STATE = "CURR:PROT:STATe {}"    # [0] ON|OFF

    OCP_CLR = "INP:PROT:CLE"  # снять сработавшую защиту
    OCP_RST = "*OPC"    # снять бит

    # ============================================================
    # WORK ----------------------
    # ON OFF
    STATE_ONOFF = "INP {}"          # ON|OFF=или INP:STAT - никаких звуков!!!
    ABORT_TRIG_TRANS = "ABORt"      # сброс триггера и transient. НЕ ОТКЛЮЧАЕТ НАГРУЗКУ!!!

    # MEAS
    MEAS_CURR = "MEAS:CURR?"  # измеренный ток, А
    MEAS_VOLT = "MEAS:VOLT?"  # измеренное напряжение, В
    MEAS_RES = "MEAS:RES?"  # измеренное сопротивление, Ом
    MEAS_POW = "MEAS:POW?"  # измеренная мощность, Вт
    """
отключение нагрузки - не отключает измерители!
измеритель напряжения остается на источнике а не на нагрузке!!!
input off+power0
----------------------------------------------------------------------------------------------------

[COM3]_write TRY ['MEAS:CURR?\r\n'==4D:45:41:53:3A:43:55:52:52:3F:0D:0A]
[COM3]_write OK result=12
[COM3]_read TRY
[COM3]_read bytes[b'+1.65939300E-03\r\n']
[COM3]_read str[+1.65939300E-03]
dev.measure_a()=0.001659393

[COM3]_write TRY ['MEAS:VOLT?\r\n'==4D:45:41:53:3A:56:4F:4C:54:3F:0D:0A]
[COM3]_write OK result=12
[COM3]_read TRY
[COM3]_read bytes[b'+0.00000000E+00\r\n']
[COM3]_read str[+0.00000000E+00]
dev.measure_v()=0.0

[COM3]_write TRY ['MEAS:RES?\r\n'==4D:45:41:53:3A:52:45:53:3F:0D:0A]
[COM3]_write OK result=11
[COM3]_read TRY
[COM3]_read bytes[b'+0.00000000E+00\r\n']
[COM3]_read str[+0.00000000E+00]
dev.measure_r()=0.0

[COM3]_write TRY ['MEAS:POW?\r\n'==4D:45:41:53:3A:50:4F:57:3F:0D:0A]
[COM3]_write OK result=11
[COM3]_read TRY
[COM3]_read bytes[b'+0.00000000E+00\r\n']
[COM3]_read str[+0.00000000E+00]
dev.measure_p()=0.0
----------------------------------------------------------------------------------------------------
input off+power5v
----------------------------------------------------------------------------------------------------
[COM3]_write TRY ['MEAS:CURR?\r\n'==4D:45:41:53:3A:43:55:52:52:3F:0D:0A]
[COM3]_write OK result=12
[COM3]_read TRY
[COM3]_read bytes[b'+1.42979600E-03\r\n']
[COM3]_read str[+1.42979600E-03]
dev.measure_a()=0.001429796

[COM3]_write TRY ['MEAS:VOLT?\r\n'==4D:45:41:53:3A:56:4F:4C:54:3F:0D:0A]
[COM3]_write OK result=12
[COM3]_read TRY
[COM3]_read bytes[b'+5.04029600E+00\r\n']
[COM3]_read str[+5.04029600E+00]
dev.measure_v()=5.040296

[COM3]_write TRY ['MEAS:RES?\r\n'==4D:45:41:53:3A:52:45:53:3F:0D:0A]
[COM3]_write OK result=11
[COM3]_read TRY
[COM3]_read bytes[b'+3.52518600E+03\r\n']
[COM3]_read str[+3.52518600E+03]
dev.measure_r()=3525.186

[COM3]_write TRY ['MEAS:POW?\r\n'==4D:45:41:53:3A:50:4F:57:3F:0D:0A]
[COM3]_write OK result=11
[COM3]_read TRY
[COM3]_read bytes[b'+7.20659500E-03\r\n']
[COM3]_read str[+7.20659500E-03]
dev.measure_p()=0.007206595
----------------------------------------------------------------------------------------------------
    """

    # ============================================================
    # MODES

    # 0=MODE ----------------------
    SOURCE_MODE = "SOURCE:MODE {}"
    VARIANTS__MODE = [
        'CCL', 'CCH',   # CCL def!
        'CVL', 'CVH',
        'CRL', 'CRH',
        'CP',
    ]
    SOURCE_FUNC = "SOURCE:FUNC {}"
    VARIANTS__FUNC = [
        'STATic',
        'TRANsient',
        'LIST',
    ]

    MODE_LIM = "{}:LIM {}"
    MODE_LEV = "{}:LEV {}"              # значение старта - для всех Trig/Trans
    MODE_LEV_TRIG = "{}:LEV:TRIG {}"    # СТУПЕНЬКА
    MODE_TLEV_TRANS = "{}:TLEV {}"      # ИМПУЛЬСЫ И ЦЕПОЧКИ
    MODE_SLEQ_P = "{}:SLEW:POS {}"      # скорость нарастания и спада
    MODE_SLEQ_N = "{}:SLEW:NEG {}"

    # 1=CURR ----------------------
    _CURR_LIM       = "CURR:LIM {}"           # ЕДИНЫЙ верхний предел тока
    # CURR:LIM — это единый предохранитель для всех источников задания.
    # Максимально допустимый ток, выше которого прибор не пустит ни уставку, ни динамику, ни триггер
    # защита от опечаток кода

    # 2=VOLT ---------------------- расширенный
    VOLT_START = "VOLT:STARt {}"     # стартовое напряжение когда нагрузка считает что устройство есть!
    VOLT_PLUS_ST = "VOLT:PLUS:STAT {}"      #=ON|OFF доп. источник +?
    VOLT_PLUS_LIM = "VOLT:PLUS:LIM {}"

    # ============================================================
    # TRIGGER

    TRIG_CALL = "*TRG"  # УНИВЕРСАЛЬНЫЙ!(IEEE 488.1 GET) для TRIG и TRANS!!!

    TRIG_CALL_IMM = "TRIGger:IMMediate"     # просто «выстрелить» сейчас

    # --- источник триггера -------------------------------------------------
    # ON
    # IMMediate | BUS | EXTernal
    #   IMM  — программный (TRIGger:IMMediate)
    #   BUS  — по шине (*TRG / Group Execute Trigger)
    #   EXT  — внешний сигнал на входе Trigger
    TRIG_SOUR = "TRIGger:SOURce {}" # [BUS|EXTernal|HOLD(IMMediate)]
    TRIG_DEL = "TRIGger:DELay {}"       # время от прихода триггера до применения триггерного уровня, секунды
    TRIG_FUNC = "TRIGger:FUNCtion {}"   # TODO: find - функция триггера (если поддерживается прошивкой)

    # --- инициация ---------------------------------------------------------
    # IMMediate — перевести прибор в состояние «ожидание триггера»
    # требование - обязательно перед подачей сигнала!!!
    TRIG_INIT_IMM = "INITiate:IMMediate"
    TRIG_INIT_CONT = "INITiate:CONTinuous {}"    # [ON|OFF] # ????
    # CONTinuous ON  — после отработки сразу ждать следующий триггер
    # CONTinuous OFF — после одного триггера вернуться в idle

    # ============================================================
    # trig-2=TRANsient=Переходные процессы  ---------------------------
    TRANS_ONOFF = "TRANS {}"  # TODO: проверить!!!

    TRANS_STATE = "TRANS:STATe {}"  # есть в дереве!!!
    TRANS_MODE = "TRANS:SOURCE_MODE {}"
    TRANS_MODE__VARIANTS = [    # ПРОВЕРЕН!!!
        'CONT',     # непрерывный
        'PULSe',    # одиночный
        'TOGGle',   # каждый новый триггер - отработка нового фронта
    ]

    TRANS_LTIME = "TRANS:LTIME {}"     # время низкого уровня   [0-10s]
    TRANS_HTIME = "TRANS:HTIME {}"     # время высокого уровня

    TRANS_RTIME = "TRANS:RTIM {}"      # время нарастания   [10us-10s]
    TRANS_FTIME = "TRANS:FTIM {}"      # время спада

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


# ======================================================================================================================
