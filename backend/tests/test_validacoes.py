from datetime import date, time

from agenda import _data_valida, _hora_valida


def test_data_valida_aceita_formato_ano_mes_dia():
    assert _data_valida("2030-05-20") == date(2030, 5, 20)


def test_data_valida_rejeita_data_incorreta():
    assert _data_valida("20/05/2030") is None
    assert _data_valida("2030-02-30") is None
    assert _data_valida(None) is None


def test_hora_valida_aceita_hora_e_minuto():
    assert _hora_valida("14:30") == time(14, 30)


def test_hora_valida_rejeita_valores_incorretos():
    assert _hora_valida("25:70") is None
    assert _hora_valida("14h30") is None
    assert _hora_valida(None) is None
