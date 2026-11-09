"""
Script Name: Find and Replace in Text TimelineFX
Written by: Kieran Hanrahan

Script Version: 3.0.0
Flame Version: 2025

URL: http://github.com/khanrahan/find-replace-in-text-fx

Creation Date: 07.21.22
Update Date: 03.06.25

Description:

    This script will find a specified search string within a Text TimelineFX and
    replace that search term with something else without having to enter the Text
    editor.

    Works on segments or sequences containing Text TimelineFX.  For sequences, it will
    find all segments that have Text TimelineFX and perform the find & replace.

Menus:

    Right-click selected segments in a sequence -> Edit... -> Find and Replace in Text
        TimelineFX

    Right-click selected sequence or sequences -> Edit... -> Find and Replace in Text
        TimelineFX

To Install:

    For all users, copy this file to:
    /opt/Autodesk/shared/python/

    For a specific user on Linux, copy this file to:
    /home/<user_name>/flame/python/

    For a specific user on Mac, copy this file to:
    /Users/<user_name>/Library/Preferences/Autodesk/flame/python/
"""


import flame

from find_replace_in_text_fx_pyflame_window_progress import PyFlameWindowProgress
from find_replace_in_text_fx_window_main import WindowMain

TITLE = 'Find and Replace in Text TimelineFX'
VERSION_INFO = (3, 0, 0)
VERSION = '.'.join([str(num) for num in VERSION_INFO])
TITLE_VERSION = f'{TITLE} v{VERSION}'
MESSAGE_PREFIX = '[PYTHON]'

TEMP_SETUP = '/var/tmp/find_and_replace_in_text_timelinefx_temp'


class FindReplaceInTextFX:
    """Find and replace some text within a Text timelineFX."""

    def __init__(self, selection, **kwargs):
        """Initialize!"""
        self.selection = selection
        self.target = kwargs['target']

        self.message(TITLE_VERSION)
        self.message(f'Script called from {__file__}')

        self.segments = []

        if self.target == 'segments':
            self.filter_segments()
        if self.target == 'sequences':
            self.filter_sequences()

        self.message(f'Found {len(self.segments)} segments with Text TimelineFX...')

        self.window = WindowMain(TITLE_VERSION)
        self.window.signal_ok.connect(self.on_ok_clicked)
        self.window.signal_cancel.connect(self.on_cancel_clicked)
        self.window.show()

    @staticmethod
    def get_parent_sequence(child):
        """Returns object of the container sequence for the given flame object."""
        parents = []

        while child:
            if isinstance(child, flame.PySequence):
                break
            child = child.parent
            parents.append(child)

        parent_sequence = parents[-1]
        return parent_sequence

    @staticmethod
    def save_text_timeline_fx(segment, setup_path):
        """Save out a TTG node setup."""
        for timeline_fx in segment.effects:
            if timeline_fx.type == 'Text':
                timeline_fx.save_setup(setup_path)

    @staticmethod
    def load_text_timeline_fx(segment, setup_path):
        """Load a TTG node setup to segment."""
        for timeline_fx in segment.effects:
            if timeline_fx.type == 'Text':
                timeline_fx.load_setup(setup_path)

    @staticmethod
    def add_timeline_fx(segment, effect_type):
        """Add Timeline FX of effect_type to segment."""
        segment.create_effect(effect_type)

    @staticmethod
    def remove_timeline_fx(segment, effect_type):
        """Remove Timeline FX of specified type from segment.

        You have to remove before you can load a setup.  The setup load will not
        overwrite.
        """
        for timeline_fx in segment.effects:
            if timeline_fx.type == effect_type:
                flame.delete(timeline_fx)

    @staticmethod
    def convert_to_ttg_text(string):
        """Returns TTG style string"""
        return ' '.join(str(ord(character)) for character in list(string))

    @staticmethod
    def message(string):
        """Print to the shell window."""
        print(' '.join([MESSAGE_PREFIX, string]))

    def filter_segments(self):
        """Needed to filter the selection results of a segment.

        Flame API returns the segment or segments that are selected AND the timelineFX
        on those segments.
        """
        for item in self.selection:
            if isinstance(item, flame.PySegment):
                # hidden segments cause crash
                if not item.hidden.get_value():
                    for effect in item.effects:
                        if effect.type == 'Text':
                            self.segments.append(item)

    def filter_sequences(self):
        """Filter out just segments that have Text TimelineFX."""
        for timeline in self.selection:
            for version in timeline.versions:
                for track in version.tracks:
                    for segment in track.segments:
                        # hidden segments cause crash
                        if not segment.hidden.get_value():
                            for effect in segment.effects:
                                if effect.type == 'Text':
                                    self.segments.append(segment)

    def find_and_write(self, ttg_node_file, find, replace):
        """Find strings to replace and write out new file.

        Takes a path to a ttg setup and searches for a string and replaces
        it.
        """
        ttg_node_file += '.ttg_node'  # append extension

        try:
            with open(ttg_node_file, newline='') as ttg:  # python3
                file_data = ttg.read()
        except TypeError:
            with open(ttg_node_file, 'rU') as ttg:  # python2.7
                file_data = ttg.read()

        new = file_data.replace(self.convert_to_ttg_text(find),
                                self.convert_to_ttg_text(replace))

        with open(ttg_node_file, 'w') as ttg:
            ttg.write(new)

    def process_segment(self, segment, find, replace):
        """Find and replace on a single segment object."""
        self.save_text_timeline_fx(segment, TEMP_SETUP)
        self.remove_timeline_fx(segment, 'Text')
        self.add_timeline_fx(segment, 'Text')
        self.find_and_write(TEMP_SETUP, find, replace)
        self.load_text_timeline_fx(segment, TEMP_SETUP)

    def on_ok_clicked(self):
        """Execute these when OK is pressed."""
        self.window.close()

        self.progress_window = PyFlameWindowProgress(
                'Progress', len(self.segments))

        for segment in self.segments:
            if self.progress_window.cancelled:
                break

            self.progress_window.set_text(
                    f'Replacing {self.window.find} with {self.window.replace} ' +
                    f'on {segment.name.get_value()} in ' +
                    f'{self.get_parent_sequence(segment).name.get_value()}')

            self.process_segment(segment, self.window.find, self.window.replace)

            self.progress_window.set_progress_value(
                    self.segments.index(segment) + 1)

        self.progress_window.close()

        if self.progress_window.cancelled:
            self.message('Cancelled!')
        else:
            self.message('Done!')

    def on_cancel_clicked(self):
        """Close the main window."""
        self.window.close()
        self.message('Cancelled!')


def find_replace_segments(selection):
    """Call the class with a target destination."""
    FindReplaceInTextFX(selection, target='segments')


def find_replace_sequences(selection):
    """Call the class with a target destination."""
    FindReplaceInTextFX(selection, target='sequences')


def scope_timeline(selection):
    """Return True if selection is a sequence."""
    return all(isinstance(item, flame.PySequence) for item in selection)


def scope_timeline_segment(selection):
    """Return bool for whether selection contains only valid objects.

    PyTransition is included because a shift + left click range selection of segments
    will include the transitions in between.  Otherwise, the artist will not be
    presented with the menu item.
    """
    valid_objects = (
            flame.PyClip,
            flame.PySegment,
            flame.PyTransition)

    return all(isinstance(item, valid_objects) for item in selection)


def get_media_panel_custom_ui_actions():
    """Add right click menu items for the Media Panel."""
    return [{'name': 'Edit...',
             'actions': [{'name': 'Find and Replace in Text TimelineFX',
                          'isVisible': scope_timeline,
                          'execute': find_replace_sequences,
                          'minimumVersion': '2025.0.0.0'}]
            }]


def get_timeline_custom_ui_actions():
    """Add right click menu items for the Timeline."""
    return [{'name': 'Edit...',
             'actions': [{'name': 'Find and Replace in Text TimelineFX',
                          'isVisible': scope_timeline_segment,
                          'execute': find_replace_segments,
                          'minimumVersion': '2025.0.0.0'}]
            }]
