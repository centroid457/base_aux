import re
import pytest

from base_aux.base_lambdas.m1_lambda import Lambda


# ======================================================================================================================
def _count_unpack_fields(fmt: str):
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


# ----------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("fmt, expected", [
    (">e", 1),
    (">10sHHb", 4),  # (10s - одно поле, H, H, b)
    (">4h", 4),
    (">2s3xI", 2),  # (2s - одно, 3x пропускаем, I - одно)
])
def test00__count_unpack_fields(fmt, expected):
    Lambda(_count_unpack_fields, fmt).check_expected__assert(expected)


# ======================================================================================================================
