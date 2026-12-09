import serial, time


# ======================================================================================================================
ser = serial.Serial("COM3", baudrate=9600, timeout=2)
EOL = "\r\n"

def send(cmd, wait=0.05):
    ser.write((cmd + EOL).encode())
    time.sleep(wait)

def query(cmd):
    ser.write((cmd + EOL).encode())
    time.sleep(0.05)
    return ser.readline().decode().strip()


# 1. Инициализация
send("*RST")
send("*CLS")
print(query("*IDN?"))

# 2. Режим стабилизации тока (CC), 2 А
send("SOUR:MODE CURR")
send("CURR:LIM 5.0")
send("CURR:LEV 2.0")
send("CURR:SLEW:POS 1.0")
send("CURR:SLEW:NEG 1.0")

# 3. Защита по току 4.5 А, задержка 10 мс
send("CURR:PROT:LEV 4.5")
send("CURR:PROT:DEL 0.01")
send("CURR:PROT:STAT ON")

# 4. Включить нагрузку
send("INP ON")
time.sleep(0.2)

# 5. Измерения
print("I =", query("MEAS:CURR?"), "A")
print("V =", query("MEAS:VOLT?"), "V")
print("P =", query("MEAS:POW?"),  "W")

# 6. Выключить
send("INP OFF")
print(query("SYST:ERR?"))


# ======================================================================================================================
# пример использования триггера
send("SOUR:MODE CURR")
send("CURR:LEV 1.0")          # базовый 1 А
send("CURR:LEV:TRIG 5.0")     # триггерный 5 А   (CURR_TRIG)
send("CURR:TLEV 0.001")       # держать 1 мс    (CURR_TLEV)
send("TRIG:SOUR IMM")         # источник — программный
send("TRIG:DEL 0")            # без задержки
send("INP ON")                # нагрузка на базовом 1 А
time.sleep(0.1)
send("TRIG:IMM")              # ВЫСТРЕЛ: 1 А → 5 А на 1 мс → 1 А


# ======================================================================================================================
