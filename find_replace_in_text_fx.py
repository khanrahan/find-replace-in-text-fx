"""
Script Name: Find and Replace in Text TimelineFX
Written by: Kieran Hanrahan

Script Version: 3.0.0
Flame Version: 2025

URL: http://github.com/khanrahan/find-replace-in-text-fx

Creation Date: 07.21.22
Update Date: 03.06.25

Description:

    This script will find a specified search string within a Text TimelineFX
    and replace that search term with something else without having to enter
    the Text editor.

    Works on segments or sequences containing Text TimelineFX.  For sequences,
    it will find all segments that have Text TimelineFX and perform the find &
    replace.

Menus:

    Right-click selected segments in a sequence -> Edit... -> Find and Replace
        in Text TimelineFX

    Right-click selected sequence or sequences -> Edit... -> Find and Replace
        in Text TimelineFX

To Install:

    Copy all of the find_replace_in_text_fx*.py files together into the same
    folder.

    For all users, copy the files to:
    /opt/Autodesk/shared/python/

    For a specific user on Linux, copy the files to:
    /home/<user_name>/flame/python/

    For a specific user on Mac, copy the files to:
    /Users/<user_name>/Library/Preferences/Autodesk/flame/python/
"""  # noqa: D205, D212, D415

from __future__ import annotations

import tempfile
from collections.abc import Generator, Iterable
from pathlib import Path
from typing import Any

import flame
from PySide6 import QtWidgets

from find_replace_in_text_fx_pyflame_window_message import PyFlameWindowMessage
from find_replace_in_text_fx_pyflame_window_progress import PyFlameWindowProgress
from find_replace_in_text_fx_ttg import ttg_setup_replace
from find_replace_in_text_fx_window_main import WindowMain

TITLE = 'Find and Replace in Text TimelineFX'
VERSION_INFO = (3, 0, 0)
VERSION = '.'.join([str(num) for num in VERSION_INFO])
TITLE_VERSION = f'{TITLE} v{VERSION}'
MESSAGE_PREFIX = '[PYTHON]'


class FindReplaceInTextFX:
    """Find and replace text within Text TimelineFX effects.

    Attributes:
        _segments: The segments with Text TimelineFX.
        _windows: Dictionary containing references to all GUI windows.
    """

    def __init__(self, segments: Iterable[flame.PySegment]) -> None:
        """Initialize FindReplaceInTextFX and show the main window.

        Args:
            segments: Iterable of Flame PySegment objects that have Text
                TimelineFX. It is read once, here.
        """
        self._message(TITLE_VERSION)
        self._message(f'Script called from {__file__}')

        self._segments = list(segments)

        self._message(
            f'Found {len(self._segments)} segments with Text TimelineFX...')

        # Windows
        self._windows = {
            'parent': self._get_flame_parent(),
            'main': None,
            'progress': None,
        }
        self._windows['main'] = WindowMain(TITLE_VERSION, self._windows['parent'])

        # Window Signals
        self._windows['main'].signal_ok.connect(self._on_ok_clicked)
        self._windows['main'].signal_cancel.connect(self._on_cancel_clicked)

        self._windows['main'].show()

    @staticmethod
    def _message(string: str) -> None:
        """Print message to shell window with prefix.

        Args:
            string: Message string to print. The global MESSAGE_PREFIX is
                prepended to the message.
        """
        print(' '.join([MESSAGE_PREFIX, string]))

    @staticmethod
    def _get_flame_parent() -> QtWidgets.QWidget | None:
        """Get the Flame main window QtWidget for use as parent window.

        Returns:
            The Flame main window QtWidget if found, otherwise None and prints
            a warning. QtWidgets accept None as a parent, so this is safe.
        """
        for widget in QtWidgets.QApplication.topLevelWidgets():
            if widget.objectName() == 'CF Main Window':
                return widget
        FindReplaceInTextFX._message('Could not find Flame main window!')
        return None

    @staticmethod
    def _get_sequence_parent(child: object) -> object:
        """Get the sequence or clip containing the Flame object.

        Args:
            child: Flame object to find the parent sequence for.

        Returns:
            The parent PySequence or PyClip object.
        """
        while not isinstance(child, (flame.PyClip, flame.PySequence)):
            child = child.parent
        return child

    @staticmethod
    def _save_text_timeline_fx(segment: flame.PySegment, setup_path: str) -> None:
        """Save out a TTG node setup."""
        for timeline_fx in segment.effects:
            if timeline_fx.type == 'Text':
                timeline_fx.save_setup(setup_path)

    @staticmethod
    def _load_text_timeline_fx(segment: flame.PySegment, setup_path: str) -> None:
        """Load a TTG node setup to segment."""
        for timeline_fx in segment.effects:
            if timeline_fx.type == 'Text':
                timeline_fx.load_setup(setup_path)

    @staticmethod
    def _add_timeline_fx(segment: flame.PySegment, effect_type: str) -> None:
        """Add Timeline FX of effect_type to segment."""
        segment.create_effect(effect_type)

    @staticmethod
    def _remove_timeline_fx(segment: flame.PySegment, effect_type: str) -> None:
        """Remove Timeline FX of specified type from segment.

        You have to remove before you can load a setup.  The setup load will
        not overwrite.
        """
        for timeline_fx in segment.effects:
            if timeline_fx.type == effect_type:
                flame.delete(timeline_fx)

    @staticmethod
    def _read_setup(setup_path: str) -> str:
        """Return the contents of a saved TTG node setup.

        Args:
            setup_path: Path of the setup without the .ttg_node extension.
        """
        with open(setup_path + '.ttg_node', newline='') as ttg:
            return ttg.read()

    @staticmethod
    def _write_setup(setup_path: str, setup: str) -> None:
        """Write the contents of a TTG node setup.

        Args:
            setup_path: Path of the setup without the .ttg_node extension.
            setup: The new contents of the setup.
        """
        with open(setup_path + '.ttg_node', 'w', newline='') as ttg:
            ttg.write(setup)

    def _process_segment(
            self, segment: flame.PySegment, find: str, replace: str
    ) -> bool:
        """Find and replace in the Text TimelineFX on a single segment.

        The new setup is written before the Text TimelineFX is removed, so a
        failure there leaves the segment as it was. A segment the find text
        is not in is left alone. The setup is saved in a temporary folder
        that is deleted afterwards.

        Args:
            segment: Flame PySegment object to process.
            find: Text to search for.
            replace: Text to replace the found text with.

        Returns:
            True if the segment was changed, False otherwise.
        """
        with tempfile.TemporaryDirectory() as folder:
            setup_path = str(Path(folder) / 'setup')

            self._save_text_timeline_fx(segment, setup_path)
            new_setup, changed = ttg_setup_replace(
                self._read_setup(setup_path), find, replace)

            if not changed:
                return False

            self._write_setup(setup_path, new_setup)
            self._remove_timeline_fx(segment, 'Text')
            self._add_timeline_fx(segment, 'Text')
            self._load_text_timeline_fx(segment, setup_path)
        return True

    def _warn_no_matches(self, find: str) -> None:
        """Tell the user the find text was not found.

        Args:
            find: The text that was searched for.
        """
        PyFlameWindowMessage.error(
            f'"{find}" was not found in any Text TimelineFX '
            'within the selection.',
            self._windows['parent'],
            title='No matches!'
        )

    def _on_ok_clicked(self) -> None:
        """Handle OK button press."""
        find = self._windows['main'].find
        replace = self._windows['main'].replace

        if not find:
            PyFlameWindowMessage.error(
                'Enter the text to find first.',
                self._windows['main'],
                title='Nothing to find'
            )
            return

        self._windows['main'].close()

        if not self._segments:
            self._warn_no_matches(find)
            return

        self._windows['progress'] = PyFlameWindowProgress(
            'Progress', len(self._segments))

        segments_changed = 0

        for index, segment in enumerate(self._segments, start=1):
            if self._windows['progress'].cancelled:
                break

            self._windows['progress'].set_text(
                f'Replacing {find} with {replace} '
                f'on {segment.name.get_value()} in '
                f'{self._get_sequence_parent(segment).name.get_value()}')

            if self._process_segment(segment, find, replace):
                segments_changed += 1

            self._windows['progress'].set_progress_value(index)

        self._windows['progress'].close()

        if self._windows['progress'].cancelled:
            self._message('Cancelled!')
            return

        self._message('Done!')

        if segments_changed == 0:
            self._warn_no_matches(find)

    def _on_cancel_clicked(self) -> None:
        """Handle Cancel button press."""
        self._windows['main'].close()
        self._message('Cancelled!')


def _has_text_fx(segment: flame.PySegment) -> bool:
    """Return True if the segment is not hidden and has a Text TimelineFX.

    Hidden segments are skipped because they crash Flame.
    """
    return (
        # hidden segments cause crash
        not segment.hidden.get_value()
        and any(effect.type == 'Text' for effect in segment.effects)
    )


def _filter_segments(
        selection: tuple[object, ...]
) -> Generator[flame.PySegment, None, None]:
    """Filter segments from selection that have Text TimelineFX effects.

    This is needed because the Flame API returns both the segment objects AND
    the timelineFX objects when segments are selected.

    Args:
        selection: Tuple of selected Flame objects.

    Yields:
        Flame PySegment objects that have Text TimelineFX effects.
    """
    return (segment
            for segment in selection
            if isinstance(segment, flame.PySegment)
            and _has_text_fx(segment))


def _filter_sequences(
        selection: tuple[object, ...]
) -> Generator[flame.PySegment, None, None]:
    """Filter segments from sequences that have Text TimelineFX effects.

    Iterates through all versions, tracks, and segments of the selected
    sequences.

    Args:
        selection: Tuple of selected Flame PySequence or PyClip objects.

    Yields:
        Flame PySegment objects that have Text TimelineFX effects.
    """
    return (segment
            for timeline in selection
            for version in timeline.versions
            for track in version.tracks
            for segment in track.segments
            if _has_text_fx(segment))


def find_replace_segments(selection: tuple[object, ...]) -> FindReplaceInTextFX:
    """Create FindReplaceInTextFX instance for the selected segments.

    Args:
        selection: Tuple of selected Flame objects (PySegment or
            PyTransition) provided by the Flame API.

    Returns:
        FindReplaceInTextFX instance for the selected segments that have Text
        TimelineFX.
    """
    return FindReplaceInTextFX(_filter_segments(selection))


def find_replace_sequences(selection: tuple[object, ...]) -> FindReplaceInTextFX:
    """Create FindReplaceInTextFX instance for segments in the sequences.

    Args:
        selection: Tuple of selected Flame objects (PySequence or PyClip)
            provided by the Flame API.

    Returns:
        FindReplaceInTextFX instance for the segments inside the selected
        sequences that have Text TimelineFX.
    """
    return FindReplaceInTextFX(_filter_sequences(selection))


def scope_selection_media_panel(selection: tuple[object, ...]) -> bool:
    """Return True if selection contains only valid sequence objects.

    Args:
        selection: Tuple of selected Flame objects to validate.

    Returns:
        True if all items in selection are PyClip or PySequence objects,
        False otherwise.
    """
    valid_objects = (
            flame.PyClip,
            flame.PySequence,
    )

    return all(isinstance(item, valid_objects) for item in selection)


def scope_selection_timeline(selection: tuple[object, ...]) -> bool:
    """Return True if selection contains only valid timeline objects.

    Args:
        selection: Tuple of selected Flame objects to validate.

    Returns:
        True if all items in selection are PyClip, PySegment, or PyTransition
        objects, False otherwise.

    Note:
        PyTransition is included because a shift + left click range selection
        of segments will include the transitions in between. Otherwise, the
        artist will not be presented with the menu item.
    """
    valid_objects = (
            flame.PyClip,
            flame.PySegment,
            flame.PyTransition,
    )

    return all(isinstance(item, valid_objects) for item in selection)


def get_media_panel_custom_ui_actions() -> list[dict[str, Any]]:
    """Add right click menu item to Media Panel or Desktop."""
    menu_name = 'Edit...'
    action = {
        'name': 'Find and Replace in Text TimelineFX',
        'isVisible': scope_selection_media_panel,
        'execute': find_replace_sequences,
        'minimumVersion': '2025.0.0.0'
    }
    menu = {'name': menu_name, 'actions': [action]}
    return [menu]


def get_timeline_custom_ui_actions() -> list[dict[str, Any]]:
    """Add right click menu item to Timeline."""
    menu_name = 'Edit...'
    action = {
        'name': 'Find and Replace in Text TimelineFX',
        'isVisible': scope_selection_timeline,
        'execute': find_replace_segments,
        'minimumVersion': '2025.0.0.0'
    }
    menu = {'name': menu_name, 'actions': [action]}
    return [menu]
