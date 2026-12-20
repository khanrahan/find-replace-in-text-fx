"""Main Window Module.

This module provides the WindowMain widget class for the main application
interface.
"""

from __future__ import annotations

from PySide6 import QtCore, QtGui, QtWidgets

from find_replace_in_text_fx_pyflame_button import PyFlameButton
from find_replace_in_text_fx_pyflame_label import PyFlameLabel
from find_replace_in_text_fx_pyflame_line_edit import PyFlameLineEdit
from find_replace_in_text_fx_pyflame_window_mixin import WindowMixin


class WindowMain(WindowMixin, QtWidgets.QWidget):
    """Main application window for Find and Replace in Text TimelineFX.

    This class provides the primary interface for the application, including:
    - Find text input field
    - Replace text input field
    - OK/Cancel action buttons
    - Keyboard shortcuts for Enter/Return/Escape

    The window uses Qt signals to communicate user interactions to the
    controller class (FindReplaceInTextFX), following a view-controller
    pattern.

    Attributes:
        signal_ok: Emitted when OK button is clicked.
        signal_cancel: Emitted when Cancel button is clicked.
    """
    signal_ok = QtCore.Signal()
    signal_cancel = QtCore.Signal()

    def __init__(
            self,
            title_version: str,
            parent_widget: QtWidgets.QWidget | None = None
    ) -> None:
        """Initialize the main window instance.

        Args:
            title_version: Window title string to display.
            parent_widget: Optional parent Qt widget.

        Notes:
            PySide can behave unexpectedly when a parent widget is not
            provided. For example, the WindowMain could get lost behind the
            Flame app window.

            Qt.NoFocus is set to ensure that the window does not steal focus
            when tabbing through the line edits.  Qt.NoFocus is the default for
            QWidget, but setting it explicitly for clarity.
        """
        super().__init__(parent=parent_widget)
        self.title_version = title_version
        self._labels = {}
        self._line_edits = {}
        self._buttons = {}
        self._layouts = {}
        self._shortcuts = {}
        self._init_window()

    def _init_labels(self) -> None:
        """Initialize all label widgets used in the window."""
        self._labels['find'] = PyFlameLabel('Find', 'normal')
        self._labels['replace'] = PyFlameLabel('Replace', 'normal')

    def _init_line_edits(self) -> None:
        """Initialize all line edit widgets used in the window."""
        self._line_edits['find'] = PyFlameLineEdit('')
        self._line_edits['replace'] = PyFlameLineEdit('')

    def _init_buttons(self) -> None:
        """Initialize all button widgets used in the window."""
        self._buttons['ok'] = PyFlameButton('Ok', button_color='blue')
        self._buttons['ok'].clicked.connect(self.signal_ok.emit)
        self._buttons['cancel'] = PyFlameButton('Cancel')
        self._buttons['cancel'].clicked.connect(self.signal_cancel.emit)

        # Shortcuts
        self._shortcuts['enter'] = QtGui.QShortcut(
            QtGui.QKeySequence('Enter'), self._buttons['ok'],
            self.signal_ok.emit)
        self._shortcuts['escape'] = QtGui.QShortcut(
            QtGui.QKeySequence('Escape'), self._buttons['cancel'],
            self.signal_cancel.emit)
        self._shortcuts['return'] = QtGui.QShortcut(
            QtGui.QKeySequence('Return'), self._buttons['ok'],
            self.signal_ok.emit)

    def _init_layouts(self) -> None:
        """Initialize and configure all layout managers for the window."""
        self._layouts['grid'] = QtWidgets.QGridLayout()
        self._layouts['grid'].setVerticalSpacing(10)
        self._layouts['grid'].setHorizontalSpacing(10)

        self._layouts['grid'].addWidget(self._labels['find'], 0, 0)
        self._layouts['grid'].addWidget(self._line_edits['find'], 0, 1)
        self._layouts['grid'].addWidget(self._labels['replace'], 1, 0)
        self._layouts['grid'].addWidget(self._line_edits['replace'], 1, 1)

        self._layouts['hbox'] = QtWidgets.QHBoxLayout()
        self._layouts['hbox'].addStretch(1)
        self._layouts['hbox'].addWidget(self._buttons['cancel'])
        self._layouts['hbox'].addWidget(self._buttons['ok'])

        self._layouts['vbox'] = QtWidgets.QVBoxLayout()
        self._layouts['vbox'].setContentsMargins(20, 20, 20, 20)
        self._layouts['vbox'].addLayout(self._layouts['grid'])
        self._layouts['vbox'].addSpacing(20)
        self._layouts['vbox'].addLayout(self._layouts['hbox'])

    def _init_window(self) -> None:
        """Build and configure the complete window interface.

        Sets window properties (size, style, title, flags), initializes all
        widgets (labels, line edits, buttons), arranges them in layouts, sets
        the main layout, and centers the window on screen.

        This method is called during initialization to set up the entire GUI.
        """
        self.setMinimumSize(600, 130)
        self.setStyleSheet('background-color: #272727')
        self.setWindowTitle(self.title_version)

        # Mac needs this to close the window
        self.setAttribute(QtCore.Qt.WA_DeleteOnClose)

        # Keeps on top of Flame but not other windows
        self.setWindowFlags(QtCore.Qt.Tool)

        # Widgets
        self._init_labels()
        self._init_line_edits()
        self._init_buttons()

        # Layouts
        self._init_layouts()
        self.setLayout(self._layouts['vbox'])

        # Tab Order
        self.setTabOrder(self._line_edits['find'], self._line_edits['replace'])
        self.setTabOrder(self._line_edits['replace'], self._line_edits['find'])

        # Focus
        self.setFocusPolicy(QtCore.Qt.NoFocus)
        self._line_edits['find'].setFocus()

        # Center window
        self._center_window()

    @property
    def find(self) -> str:
        """The current find value. Can be set.

        Returns:
            The find string entered in the find line edit field.
        """
        return self._line_edits['find'].text()

    @find.setter
    def find(self, string: str) -> None:
        self._line_edits['find'].setText(string)

    @property
    def replace(self) -> str:
        """The current replace value. Can be set.

        Returns:
            The replace string entered in the replace line edit field.
        """
        return self._line_edits['replace'].text()

    @replace.setter
    def replace(self, string: str) -> None:
        self._line_edits['replace'].setText(string)
