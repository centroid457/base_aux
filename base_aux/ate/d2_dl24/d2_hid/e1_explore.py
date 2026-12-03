import hid
import json
import pytest
import time
import struct

from base_aux.base_types.m2_info import *
# from base_aux.aux_attr.m4_dump1_dumping1_dict import *


# ======================================================================================================================
vid = 1155
pid = 22352


# ======================================================================================================================
def test_1__dl24_explore():
    items = hid.enumerate()
    print(len(items))
    for item in items:
        # item_dict = AttrDictDumping_Existed(item).resolve()
        # print(json.dumps(item_dict, indent=2))
        # print(json.loads(str(item)))

        for exclude in ["Logitech", 'A4tech']:
            if exclude in str(item):
                break
            print(f"{item}")
    """
    dl24
    {'path': b'\\\\?\\HID#VID_0483&PID_5750#6&20047e17&0&0000#{4d1e55b2-f16f-11cf-88cb-001111000030}', 'vendor_id': 1155, 'product_id': 22352, 'serial_number': '986215', 'release_number': 256, 'manufacturer_string': 'APP', 'product_string': 'ATORCH DL24 V1.1.0', 'usage_page': 65282, 'usage': 2, 'interface_number': 0, 'bus_type': <BusType.USB: 1>}
    {'path': b'\\\\?\\HID#VID_0483&PID_5750#6&20047e17&0&0000#{4d1e55b2-f16f-11cf-88cb-001111000030}', 'vendor_id': 1155, 'product_id': 22352, 'serial_number': '986215', 'release_number': 256, 'manufacturer_string': 'APP', 'product_string': 'ATORCH DL24 V1.1.0', 'usage_page': 65282, 'usage': 2, 'interface_number': 0, 'bus_type': <BusType.USB: 1>}

    39
    {'path': b'\\\\?\\HID#INTC816&Col03#3&d2322f2&0&0002#{4d1e55b2-f16f-11cf-88cb-001111000030}', 'vendor_id': 32903, 'product_id': 2590, 'serial_number': '', 'release_number': 512, 'manufacturer_string': '', 'product_string': '', 'usage_page': 1, 'usage': 128, 'interface_number': -1, 'bus_type': <BusType.UNKNOWN: 0>}
    {'path': b'\\\\?\\HID#INTC816&Col03#3&d2322f2&0&0002#{4d1e55b2-f16f-11cf-88cb-001111000030}', 'vendor_id': 32903, 'product_id': 2590, 'serial_number': '', 'release_number': 512, 'manufacturer_string': '', 'product_string': '', 'usage_page': 1, 'usage': 128, 'interface_number': -1, 'bus_type': <BusType.UNKNOWN: 0>}
    {'path': b'\\\\?\\HID#INTC816&Col0A#3&d2322f2&0&0009#{4d1e55b2-f16f-11cf-88cb-001111000030}', 'vendor_id': 32903, 'product_id': 2590, 'serial_number': '', 'release_number': 512, 'manufacturer_string': '', 'product_string': '', 'usage_page': 12, 'usage': 1, 'interface_number': -1, 'bus_type': <BusType.UNKNOWN: 0>}
    {'path': b'\\\\?\\HID#INTC816&Col0A#3&d2322f2&0&0009#{4d1e55b2-f16f-11cf-88cb-001111000030}', 'vendor_id': 32903, 'product_id': 2590, 'serial_number': '', 'release_number': 512, 'manufacturer_string': '', 'product_string': '', 'usage_page': 12, 'usage': 1, 'interface_number': -1, 'bus_type': <BusType.UNKNOWN: 0>}
    {'path': b'\\\\?\\HID#INTC816&Col09#3&d2322f2&0&0008#{4d1e55b2-f16f-11cf-88cb-001111000030}', 'vendor_id': 32903, 'product_id': 2590, 'serial_number': '', 'release_number': 512, 'manufacturer_string': '', 'product_string': '', 'usage_page': 12, 'usage': 1, 'interface_number': -1, 'bus_type': <BusType.UNKNOWN: 0>}
    {'path': b'\\\\?\\HID#INTC816&Col09#3&d2322f2&0&0008#{4d1e55b2-f16f-11cf-88cb-001111000030}', 'vendor_id': 32903, 'product_id': 2590, 'serial_number': '', 'release_number': 512, 'manufacturer_string': '', 'product_string': '', 'usage_page': 12, 'usage': 1, 'interface_number': -1, 'bus_type': <BusType.UNKNOWN: 0>}
    {'path': b'\\\\?\\HID#VID_09DA&PID_0025&MI_01&Col04#8&939bdbd&0&0003#{4d1e55b2-f16f-11cf-88cb-001111000030}', 'vendor_id': 2522, 'product_id': 37, 'serial_number': '', 'release_number': 512, 'manufacturer_string': 'HS6209', 'product_string': 'A4tech 2.4G Wireless Device', 'usage_page': 1, 'usage': 128, 'interface_number': 1, 'bus_type': <BusType.USB: 1>}
    {'path': b'\\\\?\\HID#INTC816&Col0E#3&d2322f2&0&000d#{4d1e55b2-f16f-11cf-88cb-001111000030}', 'vendor_id': 32903, 'product_id': 2590, 'serial_number': '', 'release_number': 512, 'manufacturer_string': '', 'product_string': '', 'usage_page': 12, 'usage': 1, 'interface_number': -1, 'bus_type': <BusType.UNKNOWN: 0>}
    {'path': b'\\\\?\\HID#INTC816&Col0E#3&d2322f2&0&000d#{4d1e55b2-f16f-11cf-88cb-001111000030}', 'vendor_id': 32903, 'product_id': 2590, 'serial_number': '', 'release_number': 512, 'manufacturer_string': '', 'product_string': '', 'usage_page': 12, 'usage': 1, 'interface_number': -1, 'bus_type': <BusType.UNKNOWN: 0>}
    {'path': b'\\\\?\\HID#SYNA8008&Col04#5&16b1e0b&0&0003#{4d1e55b2-f16f-11cf-88cb-001111000030}', 'vendor_id': 1739, 'product_id': 52632, 'serial_number': '9999', 'release_number': 513, 'manufacturer_string': 'Microsoft', 'product_string': 'HIDI2C Device', 'usage_page': 65280, 'usage': 1, 'interface_number': -1, 'bus_type': <BusType.I2C: 3>}
    {'path': b'\\\\?\\HID#SYNA8008&Col04#5&16b1e0b&0&0003#{4d1e55b2-f16f-11cf-88cb-001111000030}', 'vendor_id': 1739, 'product_id': 52632, 'serial_number': '9999', 'release_number': 513, 'manufacturer_string': 'Microsoft', 'product_string': 'HIDI2C Device', 'usage_page': 65280, 'usage': 1, 'interface_number': -1, 'bus_type': <BusType.I2C: 3>}
    {'path': b'\\\\?\\HID#INTC816&Col04#3&d2322f2&0&0003#{4d1e55b2-f16f-11cf-88cb-001111000030}', 'vendor_id': 32903, 'product_id': 2590, 'serial_number': '', 'release_number': 512, 'manufacturer_string': '', 'product_string': '', 'usage_page': 1, 'usage': 128, 'interface_number': -1, 'bus_type': <BusType.UNKNOWN: 0>}
    {'path': b'\\\\?\\HID#INTC816&Col04#3&d2322f2&0&0003#{4d1e55b2-f16f-11cf-88cb-001111000030}', 'vendor_id': 32903, 'product_id': 2590, 'serial_number': '', 'release_number': 512, 'manufacturer_string': '', 'product_string': '', 'usage_page': 1, 'usage': 128, 'interface_number': -1, 'bus_type': <BusType.UNKNOWN: 0>}
    {'path': b'\\\\?\\HID#VID_09DA&PID_0025&MI_01&Col05#8&939bdbd&0&0004#{4d1e55b2-f16f-11cf-88cb-001111000030}', 'vendor_id': 2522, 'product_id': 37, 'serial_number': '', 'release_number': 512, 'manufacturer_string': 'HS6209', 'product_string': 'A4tech 2.4G Wireless Device', 'usage_page': 65468, 'usage': 136, 'interface_number': 1, 'bus_type': <BusType.USB: 1>}
    {'path': b'\\\\?\\HID#INTC816&Col0F#3&d2322f2&0&000e#{4d1e55b2-f16f-11cf-88cb-001111000030}', 'vendor_id': 32903, 'product_id': 2590, 'serial_number': '', 'release_number': 512, 'manufacturer_string': '', 'product_string': '', 'usage_page': 65459, 'usage': 16, 'interface_number': -1, 'bus_type': <BusType.UNKNOWN: 0>}
    {'path': b'\\\\?\\HID#INTC816&Col0F#3&d2322f2&0&000e#{4d1e55b2-f16f-11cf-88cb-001111000030}', 'vendor_id': 32903, 'product_id': 2590, 'serial_number': '', 'release_number': 512, 'manufacturer_string': '', 'product_string': '', 'usage_page': 65459, 'usage': 16, 'interface_number': -1, 'bus_type': <BusType.UNKNOWN: 0>}
    {'path': b'\\\\?\\HID#INTC816&Col01#3&d2322f2&0&0000#{4d1e55b2-f16f-11cf-88cb-001111000030}\\KBD', 'vendor_id': 32903, 'product_id': 2590, 'serial_number': '', 'release_number': 512, 'manufacturer_string': '', 'product_string': '', 'usage_page': 1, 'usage': 6, 'interface_number': -1, 'bus_type': <BusType.UNKNOWN: 0>}
    {'path': b'\\\\?\\HID#INTC816&Col01#3&d2322f2&0&0000#{4d1e55b2-f16f-11cf-88cb-001111000030}\\KBD', 'vendor_id': 32903, 'product_id': 2590, 'serial_number': '', 'release_number': 512, 'manufacturer_string': '', 'product_string': '', 'usage_page': 1, 'usage': 6, 'interface_number': -1, 'bus_type': <BusType.UNKNOWN: 0>}
    {'path': b'\\\\?\\HID#INTC816&Col05#3&d2322f2&0&0004#{4d1e55b2-f16f-11cf-88cb-001111000030}', 'vendor_id': 32903, 'product_id': 2590, 'serial_number': '', 'release_number': 512, 'manufacturer_string': '', 'product_string': '', 'usage_page': 1, 'usage': 128, 'interface_number': -1, 'bus_type': <BusType.UNKNOWN: 0>}
    {'path': b'\\\\?\\HID#INTC816&Col05#3&d2322f2&0&0004#{4d1e55b2-f16f-11cf-88cb-001111000030}', 'vendor_id': 32903, 'product_id': 2590, 'serial_number': '', 'release_number': 512, 'manufacturer_string': '', 'product_string': '', 'usage_page': 1, 'usage': 128, 'interface_number': -1, 'bus_type': <BusType.UNKNOWN: 0>}
    {'path': b'\\\\?\\HID#INTC816&Col10#3&d2322f2&0&000f#{4d1e55b2-f16f-11cf-88cb-001111000030}', 'vendor_id': 32903, 'product_id': 2590, 'serial_number': '', 'release_number': 512, 'manufacturer_string': '', 'product_string': '', 'usage_page': 65459, 'usage': 16, 'interface_number': -1, 'bus_type': <BusType.UNKNOWN: 0>}
    {'path': b'\\\\?\\HID#INTC816&Col10#3&d2322f2&0&000f#{4d1e55b2-f16f-11cf-88cb-001111000030}', 'vendor_id': 32903, 'product_id': 2590, 'serial_number': '', 'release_number': 512, 'manufacturer_string': '', 'product_string': '', 'usage_page': 65459, 'usage': 16, 'interface_number': -1, 'bus_type': <BusType.UNKNOWN: 0>}
    {'path': b'\\\\?\\HID#VID_09DA&PID_0025&MI_00#8&20fd4a02&0&0000#{4d1e55b2-f16f-11cf-88cb-001111000030}\\KBD', 'vendor_id': 2522, 'product_id': 37, 'serial_number': '', 'release_number': 512, 'manufacturer_string': 'HS6209', 'product_string': 'A4tech 2.4G Wireless Device', 'usage_page': 1, 'usage': 6, 'interface_number': 0, 'bus_type': <BusType.USB: 1>}
    {'path': b'\\\\?\\HID#INTC816&Col11#3&d2322f2&0&0010#{4d1e55b2-f16f-11cf-88cb-001111000030}', 'vendor_id': 32903, 'product_id': 2590, 'serial_number': '', 'release_number': 512, 'manufacturer_string': '', 'product_string': '', 'usage_page': 65459, 'usage': 16, 'interface_number': -1, 'bus_type': <BusType.UNKNOWN: 0>}
    {'path': b'\\\\?\\HID#INTC816&Col11#3&d2322f2&0&0010#{4d1e55b2-f16f-11cf-88cb-001111000030}', 'vendor_id': 32903, 'product_id': 2590, 'serial_number': '', 'release_number': 512, 'manufacturer_string': '', 'product_string': '', 'usage_page': 65459, 'usage': 16, 'interface_number': -1, 'bus_type': <BusType.UNKNOWN: 0>}
    {'path': b'\\\\?\\HID#INTC816&Col06#3&d2322f2&0&0005#{4d1e55b2-f16f-11cf-88cb-001111000030}', 'vendor_id': 32903, 'product_id': 2590, 'serial_number': '', 'release_number': 512, 'manufacturer_string': '', 'product_string': '', 'usage_page': 12, 'usage': 1, 'interface_number': -1, 'bus_type': <BusType.UNKNOWN: 0>}
    {'path': b'\\\\?\\HID#INTC816&Col06#3&d2322f2&0&0005#{4d1e55b2-f16f-11cf-88cb-001111000030}', 'vendor_id': 32903, 'product_id': 2590, 'serial_number': '', 'release_number': 512, 'manufacturer_string': '', 'product_string': '', 'usage_page': 12, 'usage': 1, 'interface_number': -1, 'bus_type': <BusType.UNKNOWN: 0>}
    {'path': b'\\\\?\\HID#VID_09DA&PID_0025&MI_01&Col01#8&939bdbd&0&0000#{4d1e55b2-f16f-11cf-88cb-001111000030}', 'vendor_id': 2522, 'product_id': 37, 'serial_number': '', 'release_number': 512, 'manufacturer_string': 'HS6209', 'product_string': 'A4tech 2.4G Wireless Device', 'usage_page': 1, 'usage': 2, 'interface_number': 1, 'bus_type': <BusType.USB: 1>}
    {'path': b'\\\\?\\HID#INTC816&Col0B#3&d2322f2&0&000a#{4d1e55b2-f16f-11cf-88cb-001111000030}', 'vendor_id': 32903, 'product_id': 2590, 'serial_number': '', 'release_number': 512, 'manufacturer_string': '', 'product_string': '', 'usage_page': 12, 'usage': 1, 'interface_number': -1, 'bus_type': <BusType.UNKNOWN: 0>}
    {'path': b'\\\\?\\HID#INTC816&Col0B#3&d2322f2&0&000a#{4d1e55b2-f16f-11cf-88cb-001111000030}', 'vendor_id': 32903, 'product_id': 2590, 'serial_number': '', 'release_number': 512, 'manufacturer_string': '', 'product_string': '', 'usage_page': 12, 'usage': 1, 'interface_number': -1, 'bus_type': <BusType.UNKNOWN: 0>}
    {'path': b'\\\\?\\HID#SYNA8008&Col01#5&16b1e0b&0&0000#{4d1e55b2-f16f-11cf-88cb-001111000030}', 'vendor_id': 1739, 'product_id': 52632, 'serial_number': '9999', 'release_number': 513, 'manufacturer_string': 'Microsoft', 'product_string': 'HIDI2C Device', 'usage_page': 1, 'usage': 2, 'interface_number': -1, 'bus_type': <BusType.I2C: 3>}
    {'path': b'\\\\?\\HID#SYNA8008&Col01#5&16b1e0b&0&0000#{4d1e55b2-f16f-11cf-88cb-001111000030}', 'vendor_id': 1739, 'product_id': 52632, 'serial_number': '9999', 'release_number': 513, 'manufacturer_string': 'Microsoft', 'product_string': 'HIDI2C Device', 'usage_page': 1, 'usage': 2, 'interface_number': -1, 'bus_type': <BusType.I2C: 3>}
    {'path': b'\\\\?\\HID#ConvertedDevice&Col01#5&3a3de26e&0&0000#{4d1e55b2-f16f-11cf-88cb-001111000030}\\KBD', 'vendor_id': 1118, 'product_id': 0, 'serial_number': '', 'release_number': 0, 'manufacturer_string': '', 'product_string': '', 'usage_page': 1, 'usage': 6, 'interface_number': -1, 'bus_type': <BusType.UNKNOWN: 0>}
    {'path': b'\\\\?\\HID#ConvertedDevice&Col01#5&3a3de26e&0&0000#{4d1e55b2-f16f-11cf-88cb-001111000030}\\KBD', 'vendor_id': 1118, 'product_id': 0, 'serial_number': '', 'release_number': 0, 'manufacturer_string': '', 'product_string': '', 'usage_page': 1, 'usage': 6, 'interface_number': -1, 'bus_type': <BusType.UNKNOWN: 0>}
    {'path': b'\\\\?\\HID#INTC816&Col12#3&d2322f2&0&0011#{4d1e55b2-f16f-11cf-88cb-001111000030}', 'vendor_id': 32903, 'product_id': 2590, 'serial_number': '', 'release_number': 512, 'manufacturer_string': '', 'product_string': '', 'usage_page': 1, 'usage': 13, 'interface_number': -1, 'bus_type': <BusType.UNKNOWN: 0>}
    {'path': b'\\\\?\\HID#INTC816&Col12#3&d2322f2&0&0011#{4d1e55b2-f16f-11cf-88cb-001111000030}', 'vendor_id': 32903, 'product_id': 2590, 'serial_number': '', 'release_number': 512, 'manufacturer_string': '', 'product_string': '', 'usage_page': 1, 'usage': 13, 'interface_number': -1, 'bus_type': <BusType.UNKNOWN: 0>}
    {'path': b'\\\\?\\HID#INTC816&Col07#3&d2322f2&0&0006#{4d1e55b2-f16f-11cf-88cb-001111000030}', 'vendor_id': 32903, 'product_id': 2590, 'serial_number': '', 'release_number': 512, 'manufacturer_string': '', 'product_string': '', 'usage_page': 12, 'usage': 1, 'interface_number': -1, 'bus_type': <BusType.UNKNOWN: 0>}
    {'path': b'\\\\?\\HID#INTC816&Col07#3&d2322f2&0&0006#{4d1e55b2-f16f-11cf-88cb-001111000030}', 'vendor_id': 32903, 'product_id': 2590, 'serial_number': '', 'release_number': 512, 'manufacturer_string': '', 'product_string': '', 'usage_page': 12, 'usage': 1, 'interface_number': -1, 'bus_type': <BusType.UNKNOWN: 0>}
    {'path': b'\\\\?\\HID#VID_09DA&PID_0025&MI_01&Col02#8&939bdbd&0&0001#{4d1e55b2-f16f-11cf-88cb-001111000030}', 'vendor_id': 2522, 'product_id': 37, 'serial_number': '', 'release_number': 512, 'manufacturer_string': 'HS6209', 'product_string': 'A4tech 2.4G Wireless Device', 'usage_page': 65461, 'usage': 1, 'interface_number': 1, 'bus_type': <BusType.USB: 1>}
    {'path': b'\\\\?\\HID#INTC816&Col0C#3&d2322f2&0&000b#{4d1e55b2-f16f-11cf-88cb-001111000030}', 'vendor_id': 32903, 'product_id': 2590, 'serial_number': '', 'release_number': 512, 'manufacturer_string': '', 'product_string': '', 'usage_page': 12, 'usage': 1, 'interface_number': -1, 'bus_type': <BusType.UNKNOWN: 0>}
    {'path': b'\\\\?\\HID#INTC816&Col0C#3&d2322f2&0&000b#{4d1e55b2-f16f-11cf-88cb-001111000030}', 'vendor_id': 32903, 'product_id': 2590, 'serial_number': '', 'release_number': 512, 'manufacturer_string': '', 'product_string': '', 'usage_page': 12, 'usage': 1, 'interface_number': -1, 'bus_type': <BusType.UNKNOWN: 0>}
    {'path': b'\\\\?\\HID#SYNA8008&Col02#5&16b1e0b&0&0001#{4d1e55b2-f16f-11cf-88cb-001111000030}', 'vendor_id': 1739, 'product_id': 52632, 'serial_number': '9999', 'release_number': 513, 'manufacturer_string': 'Microsoft', 'product_string': 'HIDI2C Device', 'usage_page': 13, 'usage': 5, 'interface_number': -1, 'bus_type': <BusType.I2C: 3>}
    {'path': b'\\\\?\\HID#SYNA8008&Col02#5&16b1e0b&0&0001#{4d1e55b2-f16f-11cf-88cb-001111000030}', 'vendor_id': 1739, 'product_id': 52632, 'serial_number': '9999', 'release_number': 513, 'manufacturer_string': 'Microsoft', 'product_string': 'HIDI2C Device', 'usage_page': 13, 'usage': 5, 'interface_number': -1, 'bus_type': <BusType.I2C: 3>}
    {'path': b'\\\\?\\HID#ConvertedDevice&Col02#5&3a3de26e&0&0001#{4d1e55b2-f16f-11cf-88cb-001111000030}', 'vendor_id': 1118, 'product_id': 0, 'serial_number': '', 'release_number': 0, 'manufacturer_string': '', 'product_string': '', 'usage_page': 12, 'usage': 1, 'interface_number': -1, 'bus_type': <BusType.UNKNOWN: 0>}
    {'path': b'\\\\?\\HID#ConvertedDevice&Col02#5&3a3de26e&0&0001#{4d1e55b2-f16f-11cf-88cb-001111000030}', 'vendor_id': 1118, 'product_id': 0, 'serial_number': '', 'release_number': 0, 'manufacturer_string': '', 'product_string': '', 'usage_page': 12, 'usage': 1, 'interface_number': -1, 'bus_type': <BusType.UNKNOWN: 0>}
    {'path': b'\\\\?\\HID#INTC816&Col02#3&d2322f2&0&0001#{4d1e55b2-f16f-11cf-88cb-001111000030}', 'vendor_id': 32903, 'product_id': 2590, 'serial_number': '', 'release_number': 512, 'manufacturer_string': '', 'product_string': '', 'usage_page': 1, 'usage': 12, 'interface_number': -1, 'bus_type': <BusType.UNKNOWN: 0>}
    {'path': b'\\\\?\\HID#INTC816&Col02#3&d2322f2&0&0001#{4d1e55b2-f16f-11cf-88cb-001111000030}', 'vendor_id': 32903, 'product_id': 2590, 'serial_number': '', 'release_number': 512, 'manufacturer_string': '', 'product_string': '', 'usage_page': 1, 'usage': 12, 'interface_number': -1, 'bus_type': <BusType.UNKNOWN: 0>}
    {'path': b'\\\\?\\HID#ConvertedDevice&Col03#5&3a3de26e&0&0002#{4d1e55b2-f16f-11cf-88cb-001111000030}', 'vendor_id': 1118, 'product_id': 0, 'serial_number': '', 'release_number': 0, 'manufacturer_string': '', 'product_string': '', 'usage_page': 1, 'usage': 128, 'interface_number': -1, 'bus_type': <BusType.UNKNOWN: 0>}
    {'path': b'\\\\?\\HID#ConvertedDevice&Col03#5&3a3de26e&0&0002#{4d1e55b2-f16f-11cf-88cb-001111000030}', 'vendor_id': 1118, 'product_id': 0, 'serial_number': '', 'release_number': 0, 'manufacturer_string': '', 'product_string': '', 'usage_page': 1, 'usage': 128, 'interface_number': -1, 'bus_type': <BusType.UNKNOWN: 0>}
    {'path': b'\\\\?\\HID#INTC816&Col08#3&d2322f2&0&0007#{4d1e55b2-f16f-11cf-88cb-001111000030}', 'vendor_id': 32903, 'product_id': 2590, 'serial_number': '', 'release_number': 512, 'manufacturer_string': '', 'product_string': '', 'usage_page': 12, 'usage': 1, 'interface_number': -1, 'bus_type': <BusType.UNKNOWN: 0>}
    {'path': b'\\\\?\\HID#INTC816&Col08#3&d2322f2&0&0007#{4d1e55b2-f16f-11cf-88cb-001111000030}', 'vendor_id': 32903, 'product_id': 2590, 'serial_number': '', 'release_number': 512, 'manufacturer_string': '', 'product_string': '', 'usage_page': 12, 'usage': 1, 'interface_number': -1, 'bus_type': <BusType.UNKNOWN: 0>}
    {'path': b'\\\\?\\HID#VID_09DA&PID_0025&MI_01&Col03#8&939bdbd&0&0002#{4d1e55b2-f16f-11cf-88cb-001111000030}', 'vendor_id': 2522, 'product_id': 37, 'serial_number': '', 'release_number': 512, 'manufacturer_string': 'HS6209', 'product_string': 'A4tech 2.4G Wireless Device', 'usage_page': 12, 'usage': 1, 'interface_number': 1, 'bus_type': <BusType.USB: 1>}
    {'path': b'\\\\?\\HID#INTC816&Col0D#3&d2322f2&0&000c#{4d1e55b2-f16f-11cf-88cb-001111000030}', 'vendor_id': 32903, 'product_id': 2590, 'serial_number': '', 'release_number': 512, 'manufacturer_string': '', 'product_string': '', 'usage_page': 12, 'usage': 1, 'interface_number': -1, 'bus_type': <BusType.UNKNOWN: 0>}
    {'path': b'\\\\?\\HID#INTC816&Col0D#3&d2322f2&0&000c#{4d1e55b2-f16f-11cf-88cb-001111000030}', 'vendor_id': 32903, 'product_id': 2590, 'serial_number': '', 'release_number': 512, 'manufacturer_string': '', 'product_string': '', 'usage_page': 12, 'usage': 1, 'interface_number': -1, 'bus_type': <BusType.UNKNOWN: 0>}
    {'path': b'\\\\?\\HID#SYNA8008&Col03#5&16b1e0b&0&0002#{4d1e55b2-f16f-11cf-88cb-001111000030}', 'vendor_id': 1739, 'product_id': 52632, 'serial_number': '9999', 'release_number': 513, 'manufacturer_string': 'Microsoft', 'product_string': 'HIDI2C Device', 'usage_page': 13, 'usage': 14, 'interface_number': -1, 'bus_type': <BusType.I2C: 3>}
    {'path': b'\\\\?\\HID#SYNA8008&Col03#5&16b1e0b&0&0002#{4d1e55b2-f16f-11cf-88cb-001111000030}', 'vendor_id': 1739, 'product_id': 52632, 'serial_number': '9999', 'release_number': 513, 'manufacturer_string': 'Microsoft', 'product_string': 'HIDI2C Device', 'usage_page': 13, 'usage': 14, 'interface_number': -1, 'bus_type': <BusType.I2C: 3>}
    """


# ======================================================================================================================
def test_2__dl24_connect():
    with hid.Device(vid, pid) as dev:
        # ObjectInfo(dev).print()
        print(f'{dev.manufacturer=}')
        print(f'{dev.product=}')
        print(f'{dev.serial=}')


# ======================================================================================================================
def test_3__dl24_work():
    # Обратите внимание: в C-коде вы отправляете 64 или 65 байт (в зависимости от массива).
    # В Python нужно явно указывать Report ID (первый байт) и данные.
    # Если ваше устройство не использует нумерованные отчеты, первый байт обычно 0x00.
    cmd_data = bytes([0x00, 0x55, 0x05, 0x01, 0x05, 0x0b, 0x00, 0x8c, 0xee, 0xff] + [0x00] * 54)  # Пример
    # если отправить меньше байт - ничего не считается!

    with hid.Device(vid, pid) as dev:
        print(f'{dev.manufacturer=}')
        print(f'{dev.product=}')
        print(f'{dev.serial=}')
        print()

        print(f"try write {len(cmd_data)}: {list(cmd_data)}")
        bytes_written = dev.write(cmd_data)
        print(f"written: {bytes_written}")

        response = dev.read(64, timeout=2000)

        if response:
            print(f"Получено {len(response)}: {list(response)}")
            if len(response) >= 20:
                # Пример для little-endian (проверьте порядок байтов на вашем устройстве)
                voltage = struct.unpack('<I', bytes(response[8:12]))[0]
                current = struct.unpack('<I', bytes(response[12:16]))[0]
                power = struct.unpack('<I', bytes(response[16:20]))[0]
                print(f"Напряжение: {voltage} mV, Ток: {current} mA, Мощность: {power} mW")
        else:
            print("Ответ не получен (таймаут).")

        """
        Отправка: b'\x00U\x05\x01\x05\x0b\x00\x8c\xee\xff\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00'
Записано байт: 65
Получено 64 байт: b'\xaa\x05\x01\x05\x00\x00\x00\x00\xf6\x12\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00w\x96\x98\x00\xf34\x06\x00F\xf8;\x010u\x00\x00\xa8\xc0\x00\x00\xe1u\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00 \x00\xee\xff'
Напряжение: 4854 mV, Ток: 0 mA, Мощность: 0 mW
        """


# ======================================================================================================================
class AtorchDl24Hid:
    VID: int = 1155
    PID: int = 22352




# ======================================================================================================================
