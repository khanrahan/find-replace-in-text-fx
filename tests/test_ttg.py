"""Tests for the TTG text codec and setup replace."""

import pytest

from find_replace_in_text_fx_ttg import (
    ttg_setup_replace,
    ttg_text_decode,
    ttg_text_encode,
)

TACO = '84 65 67 79'


def _setup(*texts: str) -> str:
    """Return a synthetic setup with the encoded texts between settings."""
    elements = ''.join(
        f'<Text>{ttg_text_encode(text)}</Text><DocWidth>960</DocWidth>'
        for text in texts)
    return (
        '<Setup><FontSize>28</FontSize><UnderlineWidth>50</UnderlineWidth>'
        f'{elements}</Setup>')


def test_encode() -> None:
    assert ttg_text_encode('TACO') == TACO


def test_encode_empty() -> None:
    assert ttg_text_encode('') == ''


def test_encode_space() -> None:
    assert ttg_text_encode('A B') == '65 32 66'


def test_decode() -> None:
    assert ttg_text_decode(TACO) == 'TACO'


def test_decode_empty() -> None:
    assert ttg_text_decode('') == ''


@pytest.mark.parametrize('text', ['TACO', 'a b  c', 'café', '日本', 'x\U0001f32e'])
def test_round_trip(text: str) -> None:
    assert ttg_text_decode(ttg_text_encode(text)) == text


def test_decode_invalid() -> None:
    with pytest.raises(ValueError, match='invalid literal'):
        ttg_text_decode('84 x')


def test_setup_replace() -> None:
    new, count = ttg_setup_replace(_setup('TACO'), 'TACO', 'BEAN')
    assert new == _setup('BEAN')
    assert count == 1


def test_setup_replace_partial() -> None:
    new, count = ttg_setup_replace(_setup('TACO TUESDAY'), 'TACO', 'BURRITO')
    assert new == _setup('BURRITO TUESDAY')
    assert count == 1


def test_setup_replace_empty_find() -> None:
    setup = _setup('TACO')
    assert ttg_setup_replace(setup, '', 'X') == (setup, 0)


def test_setup_replace_empty_replace_deletes() -> None:
    new, count = ttg_setup_replace(_setup('TACO TUESDAY'), ' TUESDAY', '')
    assert new == _setup('TACO')
    assert count == 1


def test_setup_replace_not_found() -> None:
    setup = _setup('TACO')
    assert ttg_setup_replace(setup, 'BEAN', 'X') == (setup, 0)


def test_setup_replace_same_text_counts_nothing() -> None:
    setup = _setup('TACO')
    assert ttg_setup_replace(setup, 'TACO', 'TACO') == (setup, 0)


def test_setup_replace_digit_leaves_settings_alone() -> None:
    # '2' is code 50, which UnderlineWidth also holds.
    setup = _setup('A2B')
    new, count = ttg_setup_replace(setup, '2', '3')
    assert new == _setup('A3B')
    assert '<UnderlineWidth>50</UnderlineWidth>' in new
    assert count == 1


def test_setup_replace_digit_not_in_text_changes_nothing() -> None:
    setup = _setup('TACO')
    assert ttg_setup_replace(setup, '2', '3') == (setup, 0)


def test_setup_replace_does_not_match_inside_other_codes() -> None:
    # 'A' is 65, which sits inside the code 165 (the yen sign).
    setup = '<Setup><Text>165 66</Text></Setup>'
    assert ttg_setup_replace(setup, 'A', 'X') == (setup, 0)


def test_setup_replace_several_characters() -> None:
    new, count = ttg_setup_replace(_setup('HELLO WORLD'), 'LO WOR', 'p')
    assert new == _setup('HELpLD')
    assert count == 1


def test_setup_replace_several_elements() -> None:
    new, count = ttg_setup_replace(
        _setup('TACO', 'BEAN', 'TACO TACO'), 'TACO', 'RICE')
    assert new == _setup('RICE', 'BEAN', 'RICE RICE')
    assert count == 2


def test_setup_replace_unicode() -> None:
    new, count = ttg_setup_replace(_setup('café'), 'é', 'é')
    assert new == _setup('café')
    assert count == 1


def test_setup_replace_empty_text_element_stays() -> None:
    setup = '<Setup><Text></Text><Text>84 65</Text></Setup>'
    new, count = ttg_setup_replace(setup, 'T', 'B')
    assert new == '<Setup><Text></Text><Text>66 65</Text></Setup>'
    assert count == 1


def test_setup_replace_undecodable_element_stays() -> None:
    setup = '<Setup><Text>84 x</Text><Text>84</Text></Setup>'
    new, count = ttg_setup_replace(setup, 'T', 'B')
    assert new == '<Setup><Text>84 x</Text><Text>66</Text></Setup>'
    assert count == 1


def test_setup_replace_keeps_everything_else_exactly() -> None:
    setup = (
        '<?xml version="1.0"?>\r\n<Setup a="1" >\t<Text>84</Text>\r\n</Setup>')
    new, _ = ttg_setup_replace(setup, 'T', 'B')
    assert new == setup.replace('<Text>84</Text>', '<Text>66</Text>')
