"""Tests for the TTG text codec and setup replace."""

from find_replace_in_text_fx_ttg import ttg_setup_replace, ttg_text_encode


def test_encode() -> None:
    assert ttg_text_encode('TACO') == '84 65 67 79'


def test_encode_empty() -> None:
    assert ttg_text_encode('') == ''


def test_encode_space() -> None:
    assert ttg_text_encode('A B') == '65 32 66'


def test_setup_replace() -> None:
    setup = '<Text>84 65 67 79</Text>'
    assert ttg_setup_replace(setup, 'TACO', 'BEAN') == '<Text>66 69 65 78</Text>'


def test_setup_replace_empty_find() -> None:
    setup = '<Setup><Text>84 65 67 79</Text></Setup>'
    assert ttg_setup_replace(setup, '', 'X') == setup
