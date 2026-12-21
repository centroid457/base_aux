BAUDRATE = 115200


class ProtocolLatr:
    # load relay
    RELAY = "RELAY {}"  # [ON/OFF]

    VOUT = "VOUT={}"    # любое значение int

    RST = "RST"     # Restart MCU programmatically
    RESET2BL = "RESET2BL"   # НЕ РАБОТАЕТ! Restart MCU and stay in bootloader = ResetToBootloader

    HELP = "HELPANY"


"""
=====================================================
---- Sent utf8 encoded message: "help\r\n" ----
RELAY ON
Turn ON load relay

RELAY OFF
Turn OFF load relay

VOUT=
Set output voltage

RST
Restart MCU programmatically

RESET2BL
Restart MCU and stay in bootloader

=====================================================
---- Sent utf8 encoded message: "rst\r\n" ----   С ПИТАНИЕМ!!!

ATC_CH_v1_0 start

START I2C BUS TEST
I2C #1 Found device id 0x57
FINISH I2C BUS TEST

Vout range test
Vout_min=231 V
Vout_max=258 V

SET Vout default voltage 230V

---- Sent utf8 encoded message: "rst\r\n" ----  БЕЗ ПИТАНИЯ!!!!!

ATC_CH_v1_0 start

START I2C BUS TEST
I2C #1 Found device id 0x57
FINISH I2C BUS TEST

Vout range test
Vout_min=0 V
Vout_max=0 V

SET Vout default voltage 230V
=====================================================
---- Sent utf8 encoded message: "relay on\r\n" ----
---- Sent utf8 encoded message: "relay off\r\n" ----
---- Sent utf8 encoded message: "relay on\r\n" ----
---- Sent utf8 encoded message: "relay off\r\n" ----
---- Sent utf8 encoded message: "relay on\r\n" ----
---- Sent utf8 encoded message: "relay off\r\n" ----
---- Sent utf8 encoded message: "relay on\r\n" ----
---- Sent utf8 encoded message: "vout=180\r\n" ----
OK
---- Sent utf8 encoded message: "vout=100\r\n" ----
OK
---- Sent utf8 encoded message: "vout=50\r\n" ----
OK
---- Sent utf8 encoded message: "vout=200\r\n" ----
OK
---- Sent utf8 encoded message: "vout=250\r\n" ----
OK
---- Sent utf8 encoded message: "vout=280\r\n" ----
OK
---- Sent utf8 encoded message: "vout=400\r\n" ----
"""


# TODO: для разработчика протокола - ВСЕ ЭТО ВООБЩЕ НЕ ВАЖНО! можно без этого спокойно работать! просто принять за данное!!
#   1. добавить идентификацию! имя и версию!
#   2. добавить всегда возврат ОК! даже на reset!!!
#   3. добавить чтение записанных значений!
#   4. изменить значение RELAY ON/OFF на 1/0 и использовать присвоение RELAY=1
#   5. добавить HELP - сейчас работает на любую неверную или пустую команду
#   6. при отключенном основном питании -
