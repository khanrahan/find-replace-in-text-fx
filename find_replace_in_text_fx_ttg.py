"""TTG Module.

This module provides functions for the text stored in a Text TimelineFX
setup (.ttg_node file). The setup is one long line of XML. Each text is
stored in a <Text> element as space separated decimal character codes,
e.g. "TACO" is stored as <Text>84 65 67 79</Text>.
"""

from __future__ import annotations

import re

_TEXT_ELEMENT = re.compile(r'<Text>([^<]*)</Text>')


def ttg_text_encode(text: str) -> str:
    """Convert text to the TTG style character codes.

    Args:
        text: The text to encode.

    Returns:
        The decimal character codes of the text, separated by spaces.
    """
    return ' '.join(str(ord(character)) for character in text)


def ttg_text_decode(codes: str) -> str:
    """Convert TTG style character codes to text.

    Args:
        codes: Decimal character codes separated by spaces.

    Returns:
        The text the codes stand for.

    Raises:
        ValueError: If a code is not a valid character code.
    """
    return ''.join(chr(int(code)) for code in codes.split())


def ttg_setup_replace(setup: str, find: str, replace: str) -> tuple[str, int]:
    """Replace text inside the <Text> elements of a setup.

    Each <Text> element is decoded, the replace is done on the text, and the
    result is encoded again. Everything outside of the <Text> elements is left
    exactly as it was, as are <Text> elements the find text is not in and
    those that cannot be decoded.

    Args:
        setup: The contents of a TTG setup file.
        find: The text to look for.
        replace: The text to put in its place.

    Returns:
        A tuple of the new setup text and the number of <Text> elements that
        changed. The setup is returned unchanged with 0 if find is empty.
    """
    if not find:
        return setup, 0

    changed = 0

    def replace_element(match: re.Match[str]) -> str:
        nonlocal changed
        try:
            text = ttg_text_decode(match.group(1))
        except (ValueError, OverflowError):
            return match.group(0)
        new_text = text.replace(find, replace)
        if new_text == text:
            return match.group(0)
        changed += 1
        return f'<Text>{ttg_text_encode(new_text)}</Text>'

    new_setup = _TEXT_ELEMENT.sub(replace_element, setup)
    return new_setup, changed
