import os
import socket
from datetime import datetime
import pytest

from .settings_default import *
from .utils import *

from base_aux.clients.m2_manager_1__serial import ClientManager_Serial, ClientSerial
from base_aux.aux_eq.m4_eq_valid3_derivatives import *
from base_aux.loggers.m4_print__obj_proc_msg import PrintOPM

from base_aux.clients.m1_client_2__ssh import ClientSsh
from base_aux.loggers.m3_with_print_waiting import WithPrintWaiting

import ping3
ping3.EXCEPTIONS = True


# ======================================================================================================================
# 1=HOOKS
# ----------------------------------------------------------------------------------------------------------------------
def pytest_addoption(parser):
    parser.addoption(
        '--pre_skip',
        action="store_false" if PRE_SKIP else "store_true",
        help="не делать подготовку блока (проверка и установка утилит+загрузка скриптов, это долго идет)",
    )

    parser.addoption(
        '--rssh',
        action="store",
        nargs="?",
        default=ADDRESS if TRANSPORT == "rssh" else None,
    )
    parser.addoption(
        '--ssh',
        action="store",
        nargs="?",
        default=ADDRESS if TRANSPORT == "ssh" else None,   # если атрибут не указан, то используется это значение
    )


def pytest_configure(config):
    # Если пользователь не указал --html, ставим свой путь
    htmlpath = config.option.htmlpath
    if not htmlpath:
        reports_dir = "-reports"
        os.makedirs(reports_dir, exist_ok=True)
        htmlpath = os.path.join(reports_dir, "_report_results.html")

    dir_name, file_name = os.path.split(htmlpath)
    print(dir_name, file_name)
    date_str = datetime.now().strftime('%Y.%m.%d_%H-%M-%S')

    mark_expr = config.getoption('markexpr', default='')
    safe_mark = mark_expr.replace(' ', '_').replace('(', '').replace(')', '')

    new_name = f"{date_str}_._._._waiting_._._._m[{safe_mark}].html"
    config.option.htmlpath = os.path.join(dir_name, new_name)


def pytest_collection_modifyitems(session, config, items):
    skip_marker = pytest.mark.skip(reason="--pre_skip ACCEPTED")
    for item in items:
        if item.get_closest_marker("PRE_SKIP__CHECK") :
            if config.getoption("--pre_skip") is True:
                item.add_marker(skip_marker)


def report_html__rename(config):    # ЗДЕСЬ CONFIG - просто как параметр функции!!!
    """
    GOAL
    just separate report renaming into function
    """
    # 1=HTML ----------------------------------------------------------------------------
    # Переименовывает HTML-отчёт, добавляя dev_id и текущую дату-время
    report_html__path = config.getoption('--html', default=None)
    if not report_html__path:
        print("HTML-отчёт не задан – переименование не требуется.")
        return

    # Даём время на завершение записи файла
    for _ in range(10):
        if os.path.isfile(report_html__path):
            break
        time.sleep(0.5)
    else:
        print(f"HTML-отчёт не появился: {report_html__path}")
        return

    # Получаем данные из stash
    TRANSPORT = config.stash.get("transport", None)
    DEVICE_ID = config.stash.get("device_id", None)
    if DEVICE_ID is None:
        print("DEVICE_ID не определён")

    mark_expr = config.getoption('markexpr', default='')
    safe_mark = mark_expr.replace(' ', '_').replace('(', '').replace(')', '')

    dir_name, file_name = os.path.split(report_html__path)
    print(dir_name, file_name)
    date_str = datetime.now().strftime('%Y.%m.%d_%H-%M-%S')

    new_name = f"{date_str}_{TRANSPORT}_{DEVICE_ID}_m[{safe_mark}].html"
    new_path = os.path.join(dir_name, new_name)

    try:
        os.rename(report_html__path, new_path)
        print(f"Отчёт переименован в: {new_path}")

        # Меняем заголовок
        title = f"{DEVICE_ID} – {date_str}"
        if safe_mark:
            title += f" (markers: {safe_mark})"
        patch_html__title(filepath=new_path, new_title=new_name)
    except OSError as exc:
        print(f"Ошибка переименования отчёта: {exc!r}")


@pytest.hookimpl(trylast=True)
def pytest_unconfigure(config):
    print(f"[pytest.STAGE.pytest_unconfigure]START")
    report_html__rename(config)
    print(f"[pytest.STAGE.pytest_unconfigure]FINISH")


# ======================================================================================================================
# 2=READ -------------------------------------------------
@pytest.fixture(scope="session")
def option__pre_skip(pytestconfig) -> bool:
    result = pytestconfig.getoption("--pre_skip")
    return result


@pytest.fixture(scope="session")
def option__iot_address(pytestconfig) -> str | None:
    """
    GOAL
    selected iot name (or ip - try not use ip!)
        harvest10   -preferred!!!
    """
    result = pytestconfig.getoption("--rssh", default=None)
    if not result:
        result = pytestconfig.getoption("--ssh", default=None)
    return result


# ======================================================================================================================
# TRANSPORT SELECTION
# ----------------------------------------------------------------------------------------------------------------------
# Флаг директа: имя хоста начинается с "harvest" — значит тесты запущены
# прямо на самом устройстве (локально), и Serial-прослойка не нужна.
# ======================================================================================================================
def _make_dev_1__direct() -> Harvest | None:
    """
    NOTE: DONT MESS WITH IT!!!
    1. need to prepare IOT (install pytest at least) even in case of internet off
    2. need to keep actual test version and conpare it always!

    on IOT host as on localhost
    """
    from base_aux.clients.m1_client_3__direct import ClientDirect   # NOTE: placed here cause not working on Windows!

    conn = ClientDirect(address=socket.gethostname(), _raise_if_occupied=False)
    if not conn.connect():
        print("не удалось запустить ClientDirect (pty+shell)")
        return

    device = Harvest(conn)
    device.get_hostname_and_occupy()
    return device


def _make_dev_2__serial() -> Harvest | None:
    """
    Найти первый свободный Serial-порт, к которому цепляется Harvest.
    Логика — вынесена из старого conftest, чтобы не дублировать.
    """
    found: list[Harvest] = []
    for conn in ClientManager_Serial().make__not_occupied(can_open=True, baudrate=115200):
        print(f"try {conn=}")
        with conn:

            dev_new = Harvest(conn)
            if dev_new.validate_conn():
                dev_id = dev_new.get_hostname_and_occupy()
                print(f"\n[HARVEST_FOUND]{conn}/{dev_id=}")
                found.append(Harvest(conn))

    if len(found) == 0:
        print("Устройств Harvest не обнаружено.")
        return
    if len(found) > 1:
        print("Устройств Harvest более чем 1!")
        return

    device = found[0]
    return device


def _make_dev_3__ssh(address: str) -> Harvest | None:
    """
    address = "harvest05" | "192.168.137.58"

    SSH — второй транспорт для тестирования НЕподготовленных устройств:
        - ничего не надо предварительно устанавливать на IoT (pytest гоняется
          на dev-машине, а к IoT идёт только SSH-сессия);
        - версия тестов всегда актуальная (не надо ничего «закидывать»);
        - не тратит ресурсы IoT на запуск pytest.

    Отличие от Serial: SSH даёт PTY, где sshd показывает login: prompt —
    точно такой же, как на Serial. Поэтому здесь нужен validate_conn()
    (ввод root / пароля), а не просто get_hostname_and_occupy().

    Отличие от Direct: Direct работает с localhost, где мы уже залогинены.
    """
    try:
        if ping3.ping(address, timeout=1):
            PrintOPM().print_pm("ping", f"SUCCESS {address=}")
        else:
            PrintOPM().print_pm("ping", f"FAIL {address=}")
            return

        conn = ClientSsh(
            address=address,
            username="root",
            password="1",
            _raise_if_occupied=False,
        )
    except Exception as exc:
        print(f"[SSH] {exc!r}")
        return

    with WithPrintWaiting(f"ssh.connect {address=}"):
        if not conn.connect():
            print(f"[SSH] не удалось подключиться {address=}")
            return

    device = Harvest(conn)
    if not device.validate_conn():
        print(f"[SSH] соединение не валидировано {address=}")
        return

    device.get_hostname_and_occupy()
    return device


def _make_dev_4__rssh(address: str) -> Harvest | None:
    vds_address: str = "45.90.218.212"
    vds_port: int = 22
    vds_username: str = "tunec"
    vds_password: str = "werSD#$-1"

    try:
        if ping3.ping(vds_address, timeout=1):
            PrintOPM().print_pm("ping", f"SUCCESS {vds_address=}")
        else:
            PrintOPM().print_pm("ping", f"FAIL {vds_address=}")
            return

        conn = ClientSsh(
            address=vds_address,  # MULTITON KEY ID
            port=vds_port,
            username=vds_username,
            password=vds_password,
            _raise_if_occupied=False,
        )
    except Exception as exc:
        print(f"[RSSH] {exc!r}")
        return

    print("-"*100)
    with WithPrintWaiting(f"rssh.connect vds {vds_address=}"):
        if not conn.connect():
            print(f"[RSSH]нет связи с сервисом VDS {vds_address=}")
            return

    # validate server - may be not used
    # result = self.write_read_text("hostname", timeout_start=2, timeout_continue=2)
    # if f"firstbyte" not in result:
    #     print(f"сервер VDS не валидирован - соединение не к тому сервису")
    #     return False

    try:
        address_number = address[-2:]
        int(address_number)     # just expect exception if wrong value -> exit
    except:
        print(f"[RSSH]неверный адрес {address=}")
        return

    with WithPrintWaiting(f"rssh.connect iot {address=}"):
        request = f"ssh root@localhost -p 220{address_number}"
        # FIXME: use always correct terminal STOP LINE PROMPT!!!!
        # FIXME: add STOP WORD!!!
        response = conn.write_read_text(request, timeout_start=60, timeout_continue=60, stop_line=EqValid_ContainStrIc("password", "Connection refused"))
        if 'password' not in response or "Connection refused" in response:
            print(f"нет связи с устройством {address=}")
            return

    response = conn.write_read_text('1', timeout_start=10, timeout_continue=2, stop_line=EqValid_ContainStrIc(address, "password"))
    if 'password' in response:
        print(f"[RSSH] IOT пароль не верен {address=}")
        return

    device = Harvest(conn)
    if not device.validate_conn():
        print(f"[RSSH] IOT соединение не валидировано {address=}")
        return

    device.get_hostname_and_occupy()
    return device


# ----------------------------------------------------------------------------------------------------------------------
@pytest.fixture(scope="session")
def transport(request, option__iot_address) -> str:
    if socket.gethostname().startswith("harvest"):
        result = "direct"
    else:
        if request.config.getoption("--rssh", default=None):
            result = "rssh"
        elif request.config.getoption("--ssh", default=None):
            result = "ssh"
        else:
            result = "serial"

    print(f"\n[HARVEST_TRANSPORT] selected [{result}]")
    request.config.stash["transport"] = result
    return result


# ======================================================================================================================
@pytest.fixture(scope="session", autouse=True)
def harvest(request, transport, option__iot_address, option__pre_skip) -> Harvest:
    """
    Возвращает авторизованный Harvest-клиент.

    Автоматически выбирает транспорт:
        - ClientDirect, если мы уже на устройстве (hostname ~ "harvest...");
        - ClientSsh, если задан --ssh <address>;
        - ClientSerial через ClientManager_Serial — иначе.

    WIFI
    Vest=cdeVFR90!
    """
    # 1=TRANSPORT------------------------------------------
    if transport == "direct":   # если local hostname - совпал!
        device = _make_dev_1__direct()
    elif transport == "ssh":    # если строго указан
        device = _make_dev_3__ssh(option__iot_address)
    elif transport == "rssh":  # если строго указан
        device = _make_dev_4__rssh(option__iot_address)
    else:   # в остальных случаях!
        device = _make_dev_2__serial()

    if device is None:
        pytest.exit("Устройство Harvest не обнаружено.")

    # 2=DEVICE------------------------------------------
    dev_id = device.hostname
    with device.conn:
        if not option__pre_skip:
            device.prepare__services(start=False)

        device.prepare__echo_off()
        device.prepare__stop__kernel_terminal_logs()
        request.config.stash["device_id"] = dev_id
        yield device
        if not option__pre_skip:
            device.prepare__services(start=True)


@pytest.fixture(scope="session")
def harvest_info(harvest, request) -> dict[str, Any]:
    info = harvest.get_info__system()
    request.config.stash["device_info"] = info
    print(json.dumps(info, indent=2, ensure_ascii=False))
    return info


# ======================================================================================================================
@pytest.fixture(scope="session")
def gsm_at__port(harvest) -> str | None:
    """Возвращает первый порт, ответивший OK на AT, или None.

            Для SIMcom 7682 требуется предварительная инициализация драйвера option.

            ищем само устройство - чип 7682
            ---- Sent utf8 encoded message: "lsusb\r\n" ----
    lsusb
    Bus 008 Device 002: ID 1a86:7523 QinHeng Electronics CH340 serial converter
    Bus 008 Device 001: ID 1d6b:0001 Linux Foundation 1.1 root hub
    Bus 005 Device 001: ID 1d6b:0002 Linux Foundation 2.0 root hub
    Bus 007 Device 001: ID 1d6b:0001 Linux Foundation 1.1 root hub
    Bus 004 Device 002: ID 1e0e:9011 Qualcomm / Option A76XX Series LTE Module
    Bus 004 Device 001: ID 1d6b:0002 Linux Foundation 2.0 root hub
    Bus 006 Device 001: ID 1d6b:0001 Linux Foundation 1.1 root hub
    Bus 003 Device 001: ID 1d6b:0002 Linux Foundation 2.0 root hub
    Bus 002 Device 001: ID 1d6b:0001 Linux Foundation 1.1 root hub
    Bus 001 Device 001: ID 1d6b:0002 Linux Foundation 2.0 root hub
    Bus 009 Device 001: ID 1d6b:0002 Linux Foundation 2.0 root hub
    root@harvest05:~#
    root@harvest05:~#

    ---- Sent utf8 encoded message: "lsusb | grep -i qualcomm || echo ERR\r\n" ----
    lsusb | grep -i qualcomm || echo ERR
    Bus 004 Device 011: ID 1e0e:9011 Qualcomm / Option A76XX Series LTE Module
    root@harvest05:~#

    ---- Sent utf8 encoded message: "dmesg | grep -i '1e0e\\|9011\\|option\\|qmi\\|wwan\\|ttyUSB'\r\n" ----
    dmesg | grep -i '1e0e\|9011\|option\|qmi\|wwan\|ttyUSB'
    [    1.967031] usbcore: registered new interface driver qmi_wwan
    [    2.253212] usbcore: registered new interface driver option
    [    3.700857] usb 4-1: New USB device found, idVendor=1e0e, idProduct=9011
    [    5.504550] cgroup: cgroup2: unknown option "memory_recursiveprot"
    [    6.557039] systemd[1]: /etc/systemd/system/rc-local.service:11: Support for option SysVStartPriority= has been removed and it is ignored
    [   11.818187] usb 8-1: ch341-uart converter now attached to ttyUSB0
    root@harvest05:~#


            ---- Sent utf8 encoded message: "ls /dev/ttyUSB2 || echo ERROR_MS\r\n" ----
            ls /dev/ttyUSB2 || echo ERROR_MS
            /dev/ttyUSB2
            root@harvest05:~#
            root@harvest05:~#
            ---- Sent utf8 encoded message: "ls /dev/ttyUSB2\r\n" ----
            ls /dev/ttyUSB2
            /dev/ttyUSB2
            root@harvest05:~#
            root@harvest05:~#
            ---- Sent utf8 encoded message: "ls /dev/ttyUSB222\r\n" ----
            ls /dev/ttyUSB222
            ls: cannot access '/dev/ttyUSB222': No such file or directory
            root@harvest05:~#
            root@harvest05:~#
            ---- Sent utf8 encoded message: "ls /dev/ttyUSB2222 || echo ERROR_MS\r\n" ----
            ls /dev/ttyUSB2222 || echo ERROR_MS
            ls: cannot access '/dev/ttyUSB2222': No such file or directory
            ERROR_MS
            root@harvest05:~#
            root@harvest05:~#


            ДАННЫЕ ВСЕ УСТРОЙСТВ
            ОТЛИЧИЯ ГРУППЫ
            Ключ	/dev/ttyUSB1	/dev/ttyUSB2	/dev/ttyUSB3
            DEVPATH	.../usb4/4-1/4-1:1.2/ttyUSB1...	.../usb4/4-1/4-1:1.4/ttyUSB2...	.../usb4/4-1/4-1:1.5/ttyUSB3...
            DEVNAME	/dev/ttyUSB1	/dev/ttyUSB2	/dev/ttyUSB3
            MINOR	1	2	3
            USEC_INITIALIZED	6102352040	6102359538	6102362425
            ID_USB_INTERFACE_NUM	02	04	05
            ID_PATH	...-usb-0:1:1.2	...-usb-0:1:1.4	...-usb-0:1:1.5
            ID_PATH_TAG	...-usb-0_1_1_2	...-usb-0_1_1_4	...-usb-0_1_1_5
            DEVLINKS	...-if02-port0 / ...1.2-port0	...-if04-port0 / ...1.4-port0	...-if05-port0 / ...1.5-port0

            {
              "/dev/ttyUSB0": {
                "DEVPATH": "/devices/platform/soc/1c1d400.usb/usb8/8-1/8-1:1.0/ttyUSB0/tty/ttyUSB0",
                "DEVNAME": "/dev/ttyUSB0",
                "MAJOR": "188",
                "MINOR": "0",
                "SUBSYSTEM": "tty",
                "USEC_INITIALIZED": "11918469",
                "ID_BUS": "usb",
                "ID_MODEL": "USB_Serial",
                "ID_MODEL_ENC": "USB\\x20Serial",
                "ID_MODEL_ID": "7523",
                "ID_SERIAL": "1a86_USB_Serial",
                "ID_VENDOR": "1a86",
                "ID_VENDOR_ENC": "1a86",
                "ID_VENDOR_ID": "1a86",
                "ID_REVISION": "0264",
                "ID_TYPE": "generic",
                "ID_USB_MODEL": "USB_Serial",
                "ID_USB_MODEL_ENC": "USB\\x20Serial",
                "ID_USB_MODEL_ID": "7523",
                "ID_USB_SERIAL": "1a86_USB_Serial",
                "ID_USB_VENDOR": "1a86",
                "ID_USB_VENDOR_ENC": "1a86",
                "ID_USB_VENDOR_ID": "1a86",
                "ID_USB_REVISION": "0264",
                "ID_USB_TYPE": "generic",
                "ID_USB_INTERFACES": ":ff0102:",
                "ID_USB_INTERFACE_NUM": "00",
                "ID_USB_DRIVER": "ch341",
                "ID_USB_CLASS_FROM_DATABASE": "Vendor Specific Class",
                "ID_VENDOR_FROM_DATABASE": "QinHeng Electronics",
                "ID_MODEL_FROM_DATABASE": "CH340 serial converter",
                "ID_PATH": "platform-1c1d400.usb-usb-0:1:1.0",
                "ID_PATH_TAG": "platform-1c1d400_usb-usb-0_1_1_0",
                "ID_MM_CANDIDATE": "1",
                "DEVLINKS": "/dev/serial/by-path/platform-1c1d400.usb-usb-0:1:1.0-port0 /dev/serial/by-id/usb-1a86_USB_Serial-if00-port0",
                "TAGS": ":systemd:",
                "CURRENT_TAGS": ":systemd:"
              },
             "/dev/ttyUSB1": {
                "DEVPATH": "/devices/platform/soc/1c1c000.usb/usb4/4-1/4-1:1.2/ttyUSB1/tty/ttyUSB1",
                "DEVNAME": "/dev/ttyUSB1",
                "MAJOR": "188",
                "MINOR": "1",
                "SUBSYSTEM": "tty",
                "USEC_INITIALIZED": "6102352040",
                "ID_BUS": "usb",
                "ID_MODEL": "A76XX_Series_LTE_Module",
                "ID_MODEL_ENC": "A76XX\\x20Series\\x20LTE\\x20Module",
                "ID_MODEL_ID": "9011",
                "ID_SERIAL": "SIMCom_Wireless_Solution_A76XX_Series_LTE_Module_200806006809080000",
                "ID_SERIAL_SHORT": "200806006809080000",
                "ID_VENDOR": "SIMCom_Wireless_Solution",
                "ID_VENDOR_ENC": "SIMCom\\x20Wireless\\x20Solution",
                "ID_VENDOR_ID": "1e0e",
                "ID_REVISION": "0100",
                "ID_TYPE": "generic",
                "ID_USB_MODEL": "A76XX_Series_LTE_Module",
                "ID_USB_MODEL_ENC": "A76XX\\x20Series\\x20LTE\\x20Module",
                "ID_USB_MODEL_ID": "9011",
                "ID_USB_SERIAL": "SIMCom_Wireless_Solution_A76XX_Series_LTE_Module_200806006809080000",
                "ID_USB_SERIAL_SHORT": "200806006809080000",
                "ID_USB_VENDOR": "SIMCom_Wireless_Solution",
                "ID_USB_VENDOR_ENC": "SIMCom\\x20Wireless\\x20Solution",
                "ID_USB_VENDOR_ID": "1e0e",
                "ID_USB_REVISION": "0100",
                "ID_USB_TYPE": "generic",
                "ID_USB_INTERFACES": ":e00103:0a0000:ff0000:",
                "ID_USB_INTERFACE_NUM": "02",
                "ID_USB_DRIVER": "option",
                "ID_USB_CLASS_FROM_DATABASE": "Miscellaneous Device",
                "ID_USB_PROTOCOL_FROM_DATABASE": "Interface Association",
                "ID_VENDOR_FROM_DATABASE": "Qualcomm / Option",
                "ID_PATH": "platform-1c1c000.usb-usb-0:1:1.2",
                "ID_PATH_TAG": "platform-1c1c000_usb-usb-0_1_1_2",
                "ID_MM_CANDIDATE": "1",
                "DEVLINKS": "/dev/serial/by-path/platform-1c1c000.usb-usb-0:1:1.2-port0 /dev/serial/by-id/usb-SIMCom_Wireless_Solution_A76XX_Series_LTE_Module_200806006809080000-if02-port0",
                "TAGS": ":systemd:",
                "CURRENT_TAGS": ":systemd:"
              },
              !!!!!НАШ КАНДИТАТ!!!
              "/dev/ttyUSB2": {
                "DEVPATH": "/devices/platform/soc/1c1c000.usb/usb4/4-1/4-1:1.4/ttyUSB2/tty/ttyUSB2",
                "DEVNAME": "/dev/ttyUSB2",
                "MAJOR": "188",
                "MINOR": "2",
                "SUBSYSTEM": "tty",
                "USEC_INITIALIZED": "6102359538",
                "ID_BUS": "usb",
                "ID_MODEL": "A76XX_Series_LTE_Module",
                "ID_MODEL_ENC": "A76XX\\x20Series\\x20LTE\\x20Module",
                "ID_MODEL_ID": "9011",
                "ID_SERIAL": "SIMCom_Wireless_Solution_A76XX_Series_LTE_Module_200806006809080000",
                "ID_SERIAL_SHORT": "200806006809080000",
                "ID_VENDOR": "SIMCom_Wireless_Solution",
                "ID_VENDOR_ENC": "SIMCom\\x20Wireless\\x20Solution",
                "ID_VENDOR_ID": "1e0e",
                "ID_REVISION": "0100",
                "ID_TYPE": "generic",
                "ID_USB_MODEL": "A76XX_Series_LTE_Module",
                "ID_USB_MODEL_ENC": "A76XX\\x20Series\\x20LTE\\x20Module",
                "ID_USB_MODEL_ID": "9011",
                "ID_USB_SERIAL": "SIMCom_Wireless_Solution_A76XX_Series_LTE_Module_200806006809080000",
                "ID_USB_SERIAL_SHORT": "200806006809080000",
                "ID_USB_VENDOR": "SIMCom_Wireless_Solution",
                "ID_USB_VENDOR_ENC": "SIMCom\\x20Wireless\\x20Solution",
                "ID_USB_VENDOR_ID": "1e0e",
                "ID_USB_REVISION": "0100",
                "ID_USB_TYPE": "generic",
                "ID_USB_INTERFACES": ":e00103:0a0000:ff0000:",
                "ID_USB_INTERFACE_NUM": "04",
                "ID_USB_DRIVER": "option",
                "ID_USB_CLASS_FROM_DATABASE": "Miscellaneous Device",
                "ID_USB_PROTOCOL_FROM_DATABASE": "Interface Association",
                "ID_VENDOR_FROM_DATABASE": "Qualcomm / Option",
                "ID_PATH": "platform-1c1c000.usb-usb-0:1:1.4",
                "ID_PATH_TAG": "platform-1c1c000_usb-usb-0_1_1_4",
                "ID_MM_CANDIDATE": "1",
                "DEVLINKS": "/dev/serial/by-id/usb-SIMCom_Wireless_Solution_A76XX_Series_LTE_Module_200806006809080000-if04-port0 /dev/serial/by-path/platform-1c1c000.usb-usb-0:1:1.4-port0",
                "TAGS": ":systemd:",
                "CURRENT_TAGS": ":systemd:"
              },
              "/dev/ttyUSB3": {
                "DEVPATH": "/devices/platform/soc/1c1c000.usb/usb4/4-1/4-1:1.5/ttyUSB3/tty/ttyUSB3",
                "DEVNAME": "/dev/ttyUSB3",
                "MAJOR": "188",
                "MINOR": "3",
                "SUBSYSTEM": "tty",
                "USEC_INITIALIZED": "6102362425",
                "ID_BUS": "usb",
                "ID_MODEL": "A76XX_Series_LTE_Module",
                "ID_MODEL_ENC": "A76XX\\x20Series\\x20LTE\\x20Module",
                "ID_MODEL_ID": "9011",
                "ID_SERIAL": "SIMCom_Wireless_Solution_A76XX_Series_LTE_Module_200806006809080000",
                "ID_SERIAL_SHORT": "200806006809080000",
                "ID_VENDOR": "SIMCom_Wireless_Solution",
                "ID_VENDOR_ENC": "SIMCom\\x20Wireless\\x20Solution",
                "ID_VENDOR_ID": "1e0e",
                "ID_REVISION": "0100",
                "ID_TYPE": "generic",
                "ID_USB_MODEL": "A76XX_Series_LTE_Module",
                "ID_USB_MODEL_ENC": "A76XX\\x20Series\\x20LTE\\x20Module",
                "ID_USB_MODEL_ID": "9011",
                "ID_USB_SERIAL": "SIMCom_Wireless_Solution_A76XX_Series_LTE_Module_200806006809080000",
                "ID_USB_SERIAL_SHORT": "200806006809080000",
                "ID_USB_VENDOR": "SIMCom_Wireless_Solution",
                "ID_USB_VENDOR_ENC": "SIMCom\\x20Wireless\\x20Solution",
                "ID_USB_VENDOR_ID": "1e0e",
                "ID_USB_REVISION": "0100",
                "ID_USB_TYPE": "generic",
                "ID_USB_INTERFACES": ":e00103:0a0000:ff0000:",
                "ID_USB_INTERFACE_NUM": "05",
                "ID_USB_DRIVER": "option",
                "ID_USB_CLASS_FROM_DATABASE": "Miscellaneous Device",
                "ID_USB_PROTOCOL_FROM_DATABASE": "Interface Association",
                "ID_VENDOR_FROM_DATABASE": "Qualcomm / Option",
                "ID_PATH": "platform-1c1c000.usb-usb-0:1:1.5",
                "ID_PATH_TAG": "platform-1c1c000_usb-usb-0_1_1_5",
                "ID_MM_CANDIDATE": "1",
                "DEVLINKS": "/dev/serial/by-id/usb-SIMCom_Wireless_Solution_A76XX_Series_LTE_Module_200806006809080000-if05-port0 /dev/serial/by-path/platform-1c1c000.usb-usb-0:1:1.5-port0",
                "TAGS": ":systemd:",
                "CURRENT_TAGS": ":systemd:"
              }

            ПРЕЗАПУСК!!!
            ВЫВОДЫ
            Устройство	Ключ	Первичная группа	Новая группа
            /dev/ttyUSB0	USEC_INITIALIZED	11866470	12067303
            /dev/ttyUSB1	USEC_INITIALIZED	6102352040	544886628
            /dev/ttyUSB2	USEC_INITIALIZED	6102359538	544877723
            /dev/ttyUSB3	USEC_INITIALIZED	6102362425	544889337
            Вывод: Все идентификаторы устройств (ID_MODEL, ID_VENDOR, ID_SERIAL, DEVLINKS и т.д.) полностью совпадают.
            Это подтверждает, что после перезагрузки определились те же самые физические устройства,
            просто процесс инициализации занял другое время (USEC_INITIALIZED).
            Никаких перестановок или изменений в составе оборудования не произошло.
            {
              "/dev/ttyUSB0": {
                "DEVPATH": "/devices/platform/soc/1c1d400.usb/usb8/8-1/8-1:1.0/ttyUSB0/tty/ttyUSB0",
                "DEVNAME": "/dev/ttyUSB0",
                "MAJOR": "188",
                "MINOR": "0",
                "SUBSYSTEM": "tty",
                "USEC_INITIALIZED": "12067303",
                "ID_BUS": "usb",
                "ID_MODEL": "USB_Serial",
                "ID_MODEL_ENC": "USB\\x20Serial",
                "ID_MODEL_ID": "7523",
                "ID_SERIAL": "1a86_USB_Serial",
                "ID_VENDOR": "1a86",
                "ID_VENDOR_ENC": "1a86",
                "ID_VENDOR_ID": "1a86",
                "ID_REVISION": "0264",
                "ID_TYPE": "generic",
                "ID_USB_MODEL": "USB_Serial",
                "ID_USB_MODEL_ENC": "USB\\x20Serial",
                "ID_USB_MODEL_ID": "7523",
                "ID_USB_SERIAL": "1a86_USB_Serial",
                "ID_USB_VENDOR": "1a86",
                "ID_USB_VENDOR_ENC": "1a86",
                "ID_USB_VENDOR_ID": "1a86",
                "ID_USB_REVISION": "0264",
                "ID_USB_TYPE": "generic",
                "ID_USB_INTERFACES": ":ff0102:",
                "ID_USB_INTERFACE_NUM": "00",
                "ID_USB_DRIVER": "ch341",
                "ID_USB_CLASS_FROM_DATABASE": "Vendor Specific Class",
                "ID_VENDOR_FROM_DATABASE": "QinHeng Electronics",
                "ID_MODEL_FROM_DATABASE": "CH340 serial converter",
                "ID_PATH": "platform-1c1d400.usb-usb-0:1:1.0",
                "ID_PATH_TAG": "platform-1c1d400_usb-usb-0_1_1_0",
                "ID_MM_CANDIDATE": "1",
                "DEVLINKS": "/dev/serial/by-path/platform-1c1d400.usb-usb-0:1:1.0-port0 /dev/serial/by-id/usb-1a86_USB_Serial-if00-port0",
                "TAGS": ":systemd:",
                "CURRENT_TAGS": ":systemd:"
              },
              "/dev/ttyUSB1": {
                "DEVPATH": "/devices/platform/soc/1c1c000.usb/usb4/4-1/4-1:1.2/ttyUSB1/tty/ttyUSB1",
                "DEVNAME": "/dev/ttyUSB1",
                "MAJOR": "188",
                "MINOR": "1",
                "SUBSYSTEM": "tty",
                "USEC_INITIALIZED": "544886628",
                "ID_BUS": "usb",
                "ID_MODEL": "A76XX_Series_LTE_Module",
                "ID_MODEL_ENC": "A76XX\\x20Series\\x20LTE\\x20Module",
                "ID_MODEL_ID": "9011",
                "ID_SERIAL": "SIMCom_Wireless_Solution_A76XX_Series_LTE_Module_200806006809080000",
                "ID_SERIAL_SHORT": "200806006809080000",
                "ID_VENDOR": "SIMCom_Wireless_Solution",
                "ID_VENDOR_ENC": "SIMCom\\x20Wireless\\x20Solution",
                "ID_VENDOR_ID": "1e0e",
                "ID_REVISION": "0100",
                "ID_TYPE": "generic",
                "ID_USB_MODEL": "A76XX_Series_LTE_Module",
                "ID_USB_MODEL_ENC": "A76XX\\x20Series\\x20LTE\\x20Module",
                "ID_USB_MODEL_ID": "9011",
                "ID_USB_SERIAL": "SIMCom_Wireless_Solution_A76XX_Series_LTE_Module_200806006809080000",
                "ID_USB_SERIAL_SHORT": "200806006809080000",
                "ID_USB_VENDOR": "SIMCom_Wireless_Solution",
                "ID_USB_VENDOR_ENC": "SIMCom\\x20Wireless\\x20Solution",
                "ID_USB_VENDOR_ID": "1e0e",
                "ID_USB_REVISION": "0100",
                "ID_USB_TYPE": "generic",
                "ID_USB_INTERFACES": ":e00103:0a0000:ff0000:",
                "ID_USB_INTERFACE_NUM": "02",
                "ID_USB_DRIVER": "option",
                "ID_USB_CLASS_FROM_DATABASE": "Miscellaneous Device",
                "ID_USB_PROTOCOL_FROM_DATABASE": "Interface Association",
                "ID_VENDOR_FROM_DATABASE": "Qualcomm / Option",
                "ID_PATH": "platform-1c1c000.usb-usb-0:1:1.2",
                "ID_PATH_TAG": "platform-1c1c000_usb-usb-0_1_1_2",
                "ID_MM_CANDIDATE": "1",
                "DEVLINKS": "/dev/serial/by-path/platform-1c1c000.usb-usb-0:1:1.2-port0 /dev/serial/by-id/usb-SIMCom_Wireless_Solution_A76XX_Series_LTE_Module_200806006809080000-if02-port0",
                "TAGS": ":systemd:",
                "CURRENT_TAGS": ":systemd:"
              },
              "/dev/ttyUSB2": {
                "DEVPATH": "/devices/platform/soc/1c1c000.usb/usb4/4-1/4-1:1.4/ttyUSB2/tty/ttyUSB2",
                "DEVNAME": "/dev/ttyUSB2",
                "MAJOR": "188",
                "MINOR": "2",
                "SUBSYSTEM": "tty",
                "USEC_INITIALIZED": "544877723",
                "ID_BUS": "usb",
                "ID_MODEL": "A76XX_Series_LTE_Module",
                "ID_MODEL_ENC": "A76XX\\x20Series\\x20LTE\\x20Module",
                "ID_MODEL_ID": "9011",
                "ID_SERIAL": "SIMCom_Wireless_Solution_A76XX_Series_LTE_Module_200806006809080000",
                "ID_SERIAL_SHORT": "200806006809080000",
                "ID_VENDOR": "SIMCom_Wireless_Solution",
                "ID_VENDOR_ENC": "SIMCom\\x20Wireless\\x20Solution",
                "ID_VENDOR_ID": "1e0e",
                "ID_REVISION": "0100",
                "ID_TYPE": "generic",
                "ID_USB_MODEL": "A76XX_Series_LTE_Module",
                "ID_USB_MODEL_ENC": "A76XX\\x20Series\\x20LTE\\x20Module",
                "ID_USB_MODEL_ID": "9011",
                "ID_USB_SERIAL": "SIMCom_Wireless_Solution_A76XX_Series_LTE_Module_200806006809080000",
                "ID_USB_SERIAL_SHORT": "200806006809080000",
                "ID_USB_VENDOR": "SIMCom_Wireless_Solution",
                "ID_USB_VENDOR_ENC": "SIMCom\\x20Wireless\\x20Solution",
                "ID_USB_VENDOR_ID": "1e0e",
                "ID_USB_REVISION": "0100",
                "ID_USB_TYPE": "generic",
                "ID_USB_INTERFACES": ":e00103:0a0000:ff0000:",
                "ID_USB_INTERFACE_NUM": "04",
                "ID_USB_DRIVER": "option",
                "ID_USB_CLASS_FROM_DATABASE": "Miscellaneous Device",
                "ID_USB_PROTOCOL_FROM_DATABASE": "Interface Association",
                "ID_VENDOR_FROM_DATABASE": "Qualcomm / Option",
                "ID_PATH": "platform-1c1c000.usb-usb-0:1:1.4",
                "ID_PATH_TAG": "platform-1c1c000_usb-usb-0_1_1_4",
                "ID_MM_CANDIDATE": "1",
                "DEVLINKS": "/dev/serial/by-id/usb-SIMCom_Wireless_Solution_A76XX_Series_LTE_Module_200806006809080000-if04-port0 /dev/serial/by-path/platform-1c1c000.usb-usb-0:1:1.4-port0",
                "TAGS": ":systemd:",
                "CURRENT_TAGS": ":systemd:"
              },
              "/dev/ttyUSB3": {
                "DEVPATH": "/devices/platform/soc/1c1c000.usb/usb4/4-1/4-1:1.5/ttyUSB3/tty/ttyUSB3",
                "DEVNAME": "/dev/ttyUSB3",
                "MAJOR": "188",
                "MINOR": "3",
                "SUBSYSTEM": "tty",
                "USEC_INITIALIZED": "544889337",
                "ID_BUS": "usb",
                "ID_MODEL": "A76XX_Series_LTE_Module",
                "ID_MODEL_ENC": "A76XX\\x20Series\\x20LTE\\x20Module",
                "ID_MODEL_ID": "9011",
                "ID_SERIAL": "SIMCom_Wireless_Solution_A76XX_Series_LTE_Module_200806006809080000",
                "ID_SERIAL_SHORT": "200806006809080000",
                "ID_VENDOR": "SIMCom_Wireless_Solution",
                "ID_VENDOR_ENC": "SIMCom\\x20Wireless\\x20Solution",
                "ID_VENDOR_ID": "1e0e",
                "ID_REVISION": "0100",
                "ID_TYPE": "generic",
                "ID_USB_MODEL": "A76XX_Series_LTE_Module",
                "ID_USB_MODEL_ENC": "A76XX\\x20Series\\x20LTE\\x20Module",
                "ID_USB_MODEL_ID": "9011",
                "ID_USB_SERIAL": "SIMCom_Wireless_Solution_A76XX_Series_LTE_Module_200806006809080000",
                "ID_USB_SERIAL_SHORT": "200806006809080000",
                "ID_USB_VENDOR": "SIMCom_Wireless_Solution",
                "ID_USB_VENDOR_ENC": "SIMCom\\x20Wireless\\x20Solution",
                "ID_USB_VENDOR_ID": "1e0e",
                "ID_USB_REVISION": "0100",
                "ID_USB_TYPE": "generic",
                "ID_USB_INTERFACES": ":e00103:0a0000:ff0000:",
                "ID_USB_INTERFACE_NUM": "05",
                "ID_USB_DRIVER": "option",
                "ID_USB_CLASS_FROM_DATABASE": "Miscellaneous Device",
                "ID_USB_PROTOCOL_FROM_DATABASE": "Interface Association",
                "ID_VENDOR_FROM_DATABASE": "Qualcomm / Option",
                "ID_PATH": "platform-1c1c000.usb-usb-0:1:1.5",
                "ID_PATH_TAG": "platform-1c1c000_usb-usb-0_1_1_5",
                "ID_MM_CANDIDATE": "1",
                "DEVLINKS": "/dev/serial/by-id/usb-SIMCom_Wireless_Solution_A76XX_Series_LTE_Module_200806006809080000-if05-port0 /dev/serial/by-path/platform-1c1c000.usb-usb-0:1:1.5-port0",
                "TAGS": ":systemd:",
                "CURRENT_TAGS": ":systemd:"
              }
            }
            }
            """
    # return "/dev/ttyUSB2"
    result: str | None = None
    # 1=------------------------------------------------------------
    assert harvest.cmd_timeout__check_executed_success(
        "lsusb | grep -i qualcomm"), "устройствоне обнружено [9011 Qualcomm]"

    # ------------------------------------------------------------
    # 2=Пробуем активировать драйвер (безопасно, даже если уже загружен)
    assert harvest.cmd_timeout__check_executed_success(
        "modprobe option"), "драйвер не установлен ID 1e0e:9011 Qualcomm / Option A76XX Series LTE Module"

    # 3=------------------------------------------------------------
    # можно запускать сколько угодно! ошибки не будет!
    """
    сама команда дает результат того куда что подключено - НО если DMSG включен!!! 

    ---- Sent utf8 encoded message: "echo "1e0e 9011" > /sys/bus/usb-serial/drivers/option1/new_id 2>/dev/null\r\n" ----
echo "1e0e 9011" > /sys/bus/usb-serial/drivers/option1/new_id 2>/dev/null
[ 6102.041184] option 4-1:1.2: GSM modem (1-port) converter detected
[ 6102.048043] usb 4-1: GSM modem (1-port) converter now attached to ttyUSB1
[ 6102.057099] option 4-1:1.4: GSM modem (1-port) converter detected
[ 6102.064194] usb 4-1: GSM modem (1-port) converter now attached to ttyUSB2
[ 6102.073013] option 4-1:1.5: GSM modem (1-port) converter detected
[ 6102.079925] usb 4-1: GSM modem (1-port) converter now attached to ttyUSB3
root@harvest05:~# 
    """
    assert harvest.cmd_timeout__check_executed_success(
        'echo "1e0e 9011" > /sys/bus/usb-serial/drivers/option1/new_id 2>/dev/null'
    ), "активация шины связи для AT команд не состоялось"
    time.sleep(1)  # даём время на создание портов

    port_candidates = harvest.cmd_parsed__ls(path="/dev/", filters=EqValid_Regexp(r"ttyUSB\d+"))
    assert port_candidates, f"не обнаружены варианты портов для перебора {port_candidates=}"

    for port in port_candidates:
        props = harvest.get_info__usb(port)

        # 4=Проверяем props ---------------
        if any([
            not props,
            props.get("ID_VENDOR_ID") != "1e0e",
            props.get("ID_MODEL_ID") != "9011",
            "A76XX" not in props.get("ID_MODEL", ""),
            props.get("ID_USB_DRIVER") != "option",
        ]):
            print(f"[SKIPPED] {port=}")
            continue

        # 5=Проверяем AT-ответ
        out = harvest.cmd_timeout__write_read__payload(
            f"stty -F {port} 115200 raw -echo 2>/dev/null; "
            f"cat {port} & sleep 0.1; "
            f"printf 'AT\\r\\n' > {port}; "
            f"sleep 0.3; "
            f"kill %1 2>/dev/null",
            timeout=3,
        )
        if "OK" not in out:
            continue

        result = port

        # 6=Настраиваем порт на постоянку (raw mode + отключаем эхо)
        assert harvest.cmd_timeout__check_executed_success(
            f"stty -F {port} 115200 raw -echo -echoe -echok -echoctl 2>/dev/null; "
            f"cat {port} & sleep 0.1; "
            f"printf 'ATE0\\r\\n' > {port}; "
            f"sleep 0.2; "
            f"kill %1 2>/dev/null",
            timeout=3,
        ), f"не удалось натсроить порт"

        if result:
            break

    assert result, f"порт устройства для отправки AT команд не найден! {port_candidates=}"

    # # убиваем ВСЕ процессы, которые могли остаться на порту
    # harvest.conn.write_bytes(f"fuser -k {result} 2>/dev/null")
    # time.sleep(0.5)

    print(f"[DETECTED] {result=}")
    return result


# ----------------------------------------------------------------------------------------------------------------------
@pytest.fixture(scope="session")
def gsm_at__dump_dict(harvest, gsm_at__port) -> dict[str, str]:
    result = harvest.at_cmd__dump_dict(port=gsm_at__port, method_simple=True)
    print(f"[gsm_at__dump_dict]")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return result


# ======================================================================================================================
@pytest.fixture(scope="session")
def internet_access(harvest) -> bool:
    return harvest.check__has_internet()


# ======================================================================================================================
@pytest.fixture(scope="session")
def wf__present(harvest) -> bool:
    """
    Проверяет наличие Wi-Fi интерфейса wlan0 и его тип.

    ---- Sent utf8 encoded message: "ip link show wlan0 2>/dev/null || echo ERROR_MSG\r\n" ----
    ip link show wlan0 2>/dev/null || echo ERROR_MSG
    2: wlan0: <NO-CARRIER,BROADCAST,MULTICAST,UP> mtu 1500 qdisc pfifo_fast state DOWN mode DORMANT group default qlen 1000
        link/ether ca:f0:e5:d6:0c:79 brd ff:ff:ff:ff:ff:ff
    root@harvest05:~#
    root@harvest05:~#
    ---- Sent utf8 encoded message: "ip link show wlan1 2>/dev/null || echo ERROR_MSG\r\n" ----
    ip link show wlan1 2>/dev/null || echo ERROR_MSG
    ERROR_MSG
    root@harvest05:~#
    root@harvest05:~#

    1=СУЩЕСТВУЕТ ---------------------------------
    ---- Sent utf8 encoded message: "ip link show wlan0\r\n" ----
    ip link show wlan0
    2: wlan0: <NO-CARRIER,BROADCAST,MULTICAST,UP> mtu 1500 qdisc pfifo_fast state DOWN mode DORMANT group default qlen 1000
        link/ether ca:f0:e5:d6:0c:79 brd ff:ff:ff:ff:ff:ff
    root@harvest05:~#
    root@harvest05:~#

    2=НЕ СУЩЕСТВУЕТ ---------------------------------
    ---- Sent utf8 encoded message: "ip link show wlan1\r\n" ----
    ip link show wlan1
    Device "wlan1" does not exist.
    root@harvest05:~#
    root@harvest05:~#
    """
    # Проверка существования
    result = harvest.cmd_timeout__check_executed_success(
        "ip link show wlan0"
    )

    # # Дополнительная проверка, что это именно беспроводной интерфейс
    # """
    # СОЕДИНЕННЫЙ К VEST
    # [COM16.WRITEREAD]
    # write=[iw dev wlan0 info]
    # read=[Interface wlan0
    #     ifindex 2
    #     wdev 0x1
    #     addr 54:78:c9:02:22:b0
    #     ssid Vest
    #     type managed
    #     wiphy 0
    #     channel 6 (2437 MHz), width: 20 MHz, center1: 2437 MHz
    #     txpower 31.00 dBm]
    #
    # НЕСОЕДИНЕННЫЙ
    # ---- Sent utf8 encoded message: "iw dev wlan0 info\r\n" ----
    # iw dev wlan0 info
    # Interface wlan0
    #         ifindex 2
    #         wdev 0x1
    #         addr 6e:70:bc:41:be:87
    #         type managed
    #         wiphy 0
    #         channel 1 (2412 MHz), width: 20 MHz, center1: 2412 MHz
    #         txpower 31.00 dBm
    # root@harvest05:~#
    # """
    # output = harvest.cmd_timeout__write_read__payload("iw dev wlan0 info")
    # assert "wlan0" in output, "iw dev не видит wlan0"
    # assert "type managed" in output.lower() or "type ap" in output.lower(), \
    #     f"wlan0 не является беспроводным интерфейсом: {output}"

    return result


@pytest.fixture(scope="session")
def wf__link_connected(harvest) -> bool:
    return harvest.wf__link_connected()


# ======================================================================================================================
@pytest.fixture(scope="session")
def ultrasonic_mac__any(harvest) -> str | None:
    """
    GOAL
    Находит УВЕРЕННО MAC-адрес любого (первого найденного) UltraSonic датчика - по имени!
    """
    script = "scr__bt_find.py"
    assert harvest.file_name__push(script), "скрипт не отправился"
    output = harvest.cmd_timeout__write_read__payload(
        f"python3 {script}",
        timeout=30,
    )
    mac_match = re.search(r'[0-9A-F:]{17}', output)
    if mac_match:
        return mac_match.group()

    # плохо работает через bash!!!
    for step in range(3):
        bt_devs = harvest.bt__scan(timeout=20, timeout_continue=5)
        for mac, values in bt_devs.items():
            if str(values.get("name", "")).lower() == "UltraSonic".lower():
                print(f"SUCCESS ultrasonic_mac__any/{mac=}")
                return mac


@pytest.fixture(scope="session")
def sql_settings(harvest) -> dict[str, str]:
    """
    GOAL
    получение данных всех настроек из устройства.
    """
    return harvest.sql_settings__get_all()


# ======================================================================================================================
# HTML REPORT
def patch_html__title(filepath, new_title, **kwargs):
    """Заменяет содержимое тега <h1 id="title"> в HTML-отчёте."""
    with open(filepath, 'r', encoding='utf-8') as f:
        html = f.read()
    new_html = re.sub(
        r'<h1 id="title">.*?</h1>',
        f'<h1 id="title">{new_title}</h1>',
        html
    )
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(new_html)
    print(f"Заголовок отчёта изменён на '{new_title}'")


# ======================================================================================================================
