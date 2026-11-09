"""TTG Module.

This module provides functions for the text stored in a Text TimelineFX
setup (.ttg_node file). The setup stores each text as space separated
decimal character codes, e.g. "TACO" is stored as 84 65 67 79.
"""

from __future__ import annotations


def ttg_text_encode(text: str) -> str:
    """Convert text to the TTG style character codes.

    Args:
        text: The text to encode.

    Returns:
        The decimal character codes of the text, separated by spaces.
    """
    return ' '.join(str(ord(character)) for character in text)


def ttg_setup_replace(setup: str, find: str, replace: str) -> str:
    """Replace the encoded find text with the encoded replace text.

    Args:
        setup: The contents of a TTG setup file.
        find: The text to look for.
        replace: The text to put in its place.

    Returns:
        The setup with every occurrence of the encoded find text replaced.
        The setup is returned unchanged if find is empty.
    """
    if not find:
        return setup
    return setup.replace(ttg_text_encode(find), ttg_text_encode(replace))
