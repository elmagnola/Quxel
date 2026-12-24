# -*- coding: utf-8 -*-

"""
Copyright (c) 2019-2026 Tomasz Łuczak, TeaM-TL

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

Small UI helpers shared by the feature modules.
"""

import logging
import time
from tkinter import TclError
from ttkbootstrap.dialogs.colorchooser import ColorChooserDialog
from ttkbootstrap.constants import DISABLED, END, NORMAL
from state import app


def widget_is_inside(widget, ancestor):
    """True when widget lives inside the ancestor's widget subtree."""
    try:
        path = str(widget)
        root_path = str(ancestor)
    except Exception:
        return False
    return path == root_path or path.startswith(root_path + ".")

def schedule_preview_refresh(key, callback, delay=120):
    """Debounce canvas resize events so dragging a pane stays responsive."""
    if key in app._preview_after:
        try:
            app.root.after_cancel(app._preview_after[key])
        except TclError:
            pass
    app._preview_after[key] = app.root.after(delay, callback)

def shorten_path(path, limit=72):
    """Keep long paths readable in the header."""
    if len(path) <= limit:
        return path
    head = limit // 3
    tail = limit - head - 3
    return path[:head] + "..." + path[-tail:]

def ask_color(initial):
    """Use color widget ColorChooserDialog from ttkbootstrap"""
    color_dialog = ColorChooserDialog(initialcolor=initial)
    color_dialog.show()
    colors = color_dialog.result
    if colors:
        result = colors.hex
    else:
        result = None
    return result

def color_choose_rotate():
    """color selection for rotate"""
    color = ask_color(app.img_rotate_color.get())
    if color is not None:
        app.img_rotate_color.set(color)
        app.l_rotate_color.configure(bg=color)

def color_choose_border():
    """Border color selection"""
    color = ask_color(app.img_border_color.get())
    if color is not None:
        app.img_border_color.set(color)
        app.l_border_color.configure(bg=color)

def color_choose_vignette():
    """color selection for rotate"""
    color = ask_color(app.img_vignette_color.get())
    if color is not None:
        app.img_vignette_color.set(color)
        app.l_vignette_color.configure(bg=color)

def color_choose_box():
    """Background color selection"""
    color = ask_color(app.img_text_color.get())
    if color is not None:
        app.img_text_box_color.set(color)
        app.l_text_color.configure(bg=app.img_text_box_color.get())

def color_choose():
    """Color selection"""
    color = ask_color(app.img_text_color.get())
    if color is not None:
        app.img_text_color.set(color)
        app.l_text_color.configure(fg=app.img_text_color.get())

def color_choose_compose():
    """color selection for compose"""
    color = ask_color(app.img_compose_color.get())
    if color is not None:
        app.img_compose_color.set(color)
        app.l_compose_color.configure(bg=color)

def log_activity(message):
    """Append a timestamped line to the activity dock."""
    try:
        app.t_activity.configure(state=NORMAL)
        app.t_activity.insert(END, "%s  %s\n" % (time.strftime("%H:%M:%S"), message))
        app.t_activity.see(END)
        app.t_activity.configure(state=DISABLED)
    except (NameError, TclError):
        pass
    logging.info("Activity: %s", message)
