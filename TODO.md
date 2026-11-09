# TODO

## Menu check

- `scope_selection_media_panel` and `scope_selection_timeline` use `all()`, which is
  true for an empty selection, so the menu item may appear with nothing selected. In
  `set-in-out-marks`, right-clicking empty space in the Media Panel did this. Test it
  here in Flame. If it happens, change the check to `bool(selection) and all(...)`.

## Parent sequence

- `FindReplaceInTextFX._get_sequence_parent` walks up `child.parent` until it finds a
  `PyClip` or `PySequence`. If a segment is not inside a sequence it will run off the
  top and raise. Not seen so far; check what it should do then.

## Progress window

- Test Cancel in Flame. The library's `set_progress_value` now calls `processEvents()`
  so a click on Cancel should register during the replace loop, and `cancel()` hides
  the window instead of closing it. Check that Cancel stops the loop, that the
  segments already done keep their new text, and that the `.close()` after the loop
  does not raise.
