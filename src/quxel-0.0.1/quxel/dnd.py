# -*- coding: utf-8 -*-
"""
Copyright (c) 2026 Tomasz Łuczak, TeaM-TL

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included
in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
THE SOFTWARE.

Optional drag-and-drop support. Tk has no DnD of its own, so tkdnd is loaded
through the `tkinterdnd2` wheel; when it is missing the GUI still works and
drops are simply unavailable.
"""

import logging
import os
import urllib.parse

import ttkbootstrap as ttk

module_logger = logging.getLogger(__name__)

try:
    from tkinterdnd2 import DND_FILES, TkinterDnD

    DND_AVAILABLE = True
    DND_PROBLEM = ""
except Exception as import_error:  # missing wheel or no tkdnd binary for this platform
    DND_FILES = None
    TkinterDnD = None
    DND_AVAILABLE = False
    DND_PROBLEM = str(import_error)

DROP_ENTER = "<<DropEnter>>"
DROP_LEAVE = "<<DropLeave>>"
DROP = "<<Drop>>"


def create_window(**kwargs):
    """Main window: a ttkbootstrap Window with tkdnd attached when possible."""
    global DND_AVAILABLE, DND_PROBLEM
    if not DND_AVAILABLE:
        return ttk.Window(**kwargs)

    class DnDWindow(ttk.Window, TkinterDnD.DnDWrapper):
        """ttk.Window + tkdnd methods (drop_target_register, dnd_bind, ...)."""

        def __init__(self, **window_kwargs):
            super().__init__(**window_kwargs)
            self.TkdndVersion = TkinterDnD._require(self)

    try:
        return DnDWindow(**kwargs)
    except Exception as error_detail:  # tkdnd rejected the interpreter
        DND_AVAILABLE = False
        DND_PROBLEM = str(error_detail)
        module_logger.warning("Drag and drop unavailable: %s", error_detail)
        return ttk.Window(**kwargs)


def walk_widgets(widget):
    """Yield widget and every descendant (dialogs created later are not included)."""
    yield widget
    try:
        children = widget.winfo_children()
    except Exception:
        return
    for child in children:
        yield from walk_widgets(child)


def register_drop(widget, on_drop, on_enter=None, on_leave=None):
    """Accept dropped files on widget; on_drop receives a list of paths."""
    if not DND_AVAILABLE:
        return False
    try:
        widget.drop_target_register(DND_FILES)
        widget.dnd_bind(DROP, lambda event: on_drop(split_drop_data(widget, event.data)))
        if on_enter is not None:
            widget.dnd_bind(DROP_ENTER, lambda event: on_enter(widget))
        if on_leave is not None:
            widget.dnd_bind(DROP_LEAVE, lambda event: on_leave(widget))
    except Exception as error_detail:
        module_logger.warning("Cannot register drop target: %s", error_detail)
        return False
    return True


def register_drop_tree(root, on_drop, on_enter=None, on_leave=None):
    """Make the whole window a drop target.

    tkdnd accepts drops per widget: a drop over a child that is not registered
    is rejected by the toolkit before any handler runs, so every widget has to
    be registered, not just the toplevel.
    """
    registered = 0
    for widget in walk_widgets(root):
        if register_drop(widget, on_drop, on_enter, on_leave):
            registered += 1
    module_logger.info("Drop targets registered: %d", registered)
    return registered


def split_drop_data(widget, data):
    """tkdnd hands over a Tcl list; braces keep paths with spaces intact."""
    if not data:
        return []
    try:
        items = list(widget.tk.splitlist(data))
    except Exception:
        items = [data]
    paths = []
    for item in items:
        if item.startswith("file://"):
            item = urllib.parse.unquote(urllib.parse.urlparse(item).path)
        if item:
            paths.append(item)
    # An unbraced path with spaces arrives as several items; rejoin if that is
    # what the sender actually meant.
    if len(paths) > 1 and not any(os.path.exists(path) for path in paths):
        joined = " ".join(items)
        if os.path.exists(joined):
            return [joined]
    return paths


