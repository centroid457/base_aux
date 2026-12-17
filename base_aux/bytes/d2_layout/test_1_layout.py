import re
import pytest

from base_aux.bytes.d2_layout.m1_layout import BytePkgLayout
from base_aux.base_lambdas.m1_lambda import Lambda


# ======================================================================================================================
def count_unpack_fields(fmt: str):
    # Убираем префикс порядка байт
    if fmt and fmt[0] in '@=<>!':
        fmt = fmt[1:]

    count = 0
    # Ищем числа и следующие за ними символы формата
    for num_str, char in re.findall(r'(\d*)([a-zA-Z?])', fmt):
        num = int(num_str) if num_str else 1

        if char == 'x':
            continue  # padding, не возвращает значение
        elif char in ('s', 'p'):
            count += 1  # строка всегда одно поле, даже с числом
        else:
            count += num  # остальные символы с числом - это повторения

    return count


# ======================================================================================================================
class Test0_BytePckgLayout():
    @pytest.mark.parametrize("fmt, expected", [
        (">e", 1),
        (">10sHHb", 4),  # (10s - одно поле, H, H, b)
        (">4h", 4),
        (">2s3xI", 2),  # (2s - одно, 3x пропускаем, I - одно)
    ])
    def test00__count_unpack_fields(self, fmt, expected):
        Lambda(count_unpack_fields, fmt).check_expected__assert(expected)

    # ------------------------------------------------------------------------------------------------------------------
    @pytest.mark.parametrize("names_fmt, defaults, init_exception", [
        (dict(n1='B'), None, None),
        (dict(n1='B'), dict(n1=1), None),
        (dict(n1='B', n2='B'), dict(n2=1), None),

        # raises
        (dict(n1='B'), 1, Exception),
        (dict(n1='B'), dict(n1=1000), Exception),
        (dict(n1='B'), dict(n111=1), Exception),

        # bytes
        (dict(n1='B'), b"\x00", None),
        (dict(n1='B'), b"\x00\x00", Exception),
        (dict(n1='B'), dict(n1=b"\x00"), Exception),    # потому что значение INT!!!
        (dict(n1='B'), dict(n1=1), None),
        (dict(n1='s'), dict(n1=b"\x00"), None),     # здесь чистый raw! поэтому нет ошибки!!!
        (dict(n1='s'), dict(n1=b"\x00\x00"), None), # валидация проходит потому что обрезается значение!
        (dict(n1='s'), dict(n1=0), Exception),

    ])
    def test0__init(self, names_fmt, defaults, init_exception):
        Lambda(BytePkgLayout, names_fmt, defaults).check_expected__assert(BytePkgLayout if init_exception is None else init_exception)

    # ------------------------------------------------------------------------------------------------------------------
    @pytest.mark.parametrize("names_fmt, defaults, values, expected", [
        # len1
        (dict(n1='B'), dict(), dict(), b'\x00'),
        (dict(n1='B'), dict(), dict(n1=1), b'\x01'),
        (dict(n1='B'), dict(n1=1), dict(), b'\x01'),
        (dict(n1='B'), dict(n1=1), dict(n1=2), b'\x02'),

        (dict(n1='B'), dict(n1=1), dict(n1=1000), Exception),
        (dict(n1='B'), dict(n1=1), dict(n1111=2), Exception),

        # len2
        (dict(n1='B', n2='B'), dict(), dict(), b'\x00\x00'),
        (dict(n1='B', n2='B'), dict(n1=1), dict(n2=2), b'\x01\x02'),

        (dict(n1='B', n2='B'), b'\x01\x01', dict(n2=2), b'\x01\x02'),
        (dict(n1='B', n2='B'), b'\x01\x01', dict(), b'\x01\x01'),

        (dict(n1='s'), dict(n1=b"\x00\x00"), dict(), b'\x00'),
        (dict(n1='s'), dict(n1=b"\x00\x00"), dict(), b'\x00'),
    ])
    def test1__build(self, names_fmt, defaults, values, expected):
        obj = BytePkgLayout(names_fmt, defaults)
        Lambda(obj.build, **values).check_expected__assert(expected)

    def test2__build_update(self):
        obj = BytePkgLayout(dict(n1='B', n2='B'))
        assert obj.build() == b'\x00\x00'
        assert obj.build(n1=1) == b'\x01\x00'
        assert obj.build(n2=2) == b'\x00\x02'

        assert obj.build_update() == b'\x00\x00'
        assert obj.build_update(n1=1) == b'\x01\x00'
        assert obj.build_update(n2=2) == b'\x01\x02'

    # ------------------------------------------------------------------------------------------------------------------
    @pytest.mark.parametrize("names_fmt, defaults, source, expected", [
        (dict(n1='B'), dict(), b'\x00', dict(n1=0)),
        (dict(n1='B'), dict(), b'\x01', dict(n1=1)),
        (dict(n1='B'), dict(n1=9), b'\x01', dict(n1=1)),
        (dict(n1='B'), dict(n1=9), b'\x02', dict(n1=2)),
    ])
    def test3__parse__tuple_dict(self, names_fmt, defaults, source, expected):
        obj = BytePkgLayout(names_fmt, defaults)
        Lambda(obj.parse__to_tuple, source).check_expected__assert(tuple(expected.values()))
        Lambda(obj.parse__to_dict, source).check_expected__assert(expected)


# ======================================================================================================================
