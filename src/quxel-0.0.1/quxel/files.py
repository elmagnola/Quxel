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

Opening, browsing and dropping images.
"""

import datetime
import logging
import os
import sys
import tempfile
import ttkbootstrap as ttk
from PIL import ImageGrab
import common
import convert_common
import file_browser
from state import app, _
from export_bar import extension_from_file, update_export_path_label
from preview import preview_compose, preview_compose_clear, preview_logo, preview_logo_clear, preview_new_refresh, preview_orig, preview_orig_clear
from tool_panel import update_details
from ui_utils import log_activity


def file_from_command_line():
    """First existing file passed as an argument (desktop entry, shell)."""
    for argument in sys.argv[1:]:
        if os.path.isfile(argument):
            return os.path.abspath(argument)
    return ""

def open_file_compose():
    """open file to append and compose"""
    filename = open_file_dialog(
        os.path.dirname(app.img_compose_file.get()), _("Select picture for composing")
    )
    app.img_compose_file.set(filename)
    if os.path.isfile(app.img_compose_file.get()):
        preview_compose()
    else:
        preview_compose_clear()

def open_file_logo():
    """open logo file for inserting"""
    filename = open_file_dialog(
        os.path.dirname(app.file_logo_path.get()), _("Select logo picture for inserting")
    )

    app.file_logo_path.set(filename)

    if os.path.isfile(app.file_logo_path.get()):
        preview_logo()
    else:
        preview_logo_clear()

def open_file():
    """open image for processing"""

    dirname = os.path.dirname(app.file_in_path.get())
    filename = open_file_dialog(dirname, _("Select picture for processing"))
    open_file_common(dirname, filename)

def open_file_common(cwd, filename):
    """common function for: open, first, last, next, prev"""
    if filename is not None:
        app.file_in_path.set(common.spacja(os.path.join(cwd, filename)))
        app.root.title(app.window_title + app.file_in_path.get())
        image_size = convert_common.get_image_size(app.file_in_path.get(), app.PILLOW)
        if image_size != (0, 0):
            app.file_in_width.set(image_size[0])
            app.file_in_height.set(image_size[1])
            log_activity("Opened %s (%dx%d)" % (filename, image_size[0], image_size[1]))
            update_details()
            preview_orig()
            extension_from_file()
            update_export_path_label()
            preview_new_refresh("none")
        else:
            preview_orig_clear()

def open_file_dialog(dir_initial, title):
    """Pick an image with the in-app browser (GIFs included)."""
    return file_browser.ask_image(
        app.root, initial_dir=dir_initial, title=title, pillow=app.PILLOW
    )

def on_files_dropped(paths):
    """Open the first image among the paths dropped onto the workspace."""
    candidates = []
    for path in paths:
        if os.path.isdir(path):
            found = common.list_of_images(path, app.OS, app.PILLOW)
            if found:
                candidates.append(os.path.join(path, found[0]))
        elif os.path.isfile(path):
            candidates.append(path)
    app.progress_files.set(_("Ready"))
    if not candidates:
        log_activity("Dropped item is not an image")
        return
    if len(candidates) > 1:
        log_activity("Dropped %d files, opening the first" % len(candidates))
    open_file_common(os.path.dirname(candidates[0]), os.path.basename(candidates[0]))

def on_drop_enter(_widget):
    """Hint that the drop will be accepted."""
    app.progress_files.set(_("Drop to open"))

def on_drop_leave(_widget):
    """Restore the status line once the pointer leaves."""
    app.progress_files.set(_("Ready"))

def open_file_with_action(action):
    """
    Open file according action: 'first', 'last', 'next', 'previous'.
    common for function open_file_(first| last| next| previous)
    """
    current_path = app.file_in_path.get()
    if not current_path or not os.path.isfile(current_path):
        return
    dir_name = os.path.dirname(current_path)
    file_list = common.list_of_images(dir_name, app.OS, app.PILLOW)
    current_file = os.path.basename(current_path)
    filename = common.file_from_list_of_images(file_list, current_file, action)
    open_file_common(dir_name, filename)

def open_file_last():
    """Open last file"""
    open_file_with_action("last")

def open_file_next():
    """Open next file"""
    open_file_with_action("next")

def open_file_first():
    """Open first file"""
    open_file_with_action("first")

def open_file_prev():
    """Open previous file"""
    open_file_with_action("previous")

def open_screenshot():
    """Make screenshot"""
    now = datetime.datetime.now()
    today = now.strftime("%F")
    today_dir = os.path.join(tempfile.gettempdir(), today)
    if not os.path.isdir(today_dir):
        try:
            os.mkdir(today_dir)
        except:
            logging.error("Error in open_screenshot, make today directory")

    filename = now.strftime("%F_%H-%M-%S_%f") + ".png"
    out_file = os.path.normpath(os.path.join(today_dir, filename))
    try:
        screenshot = ImageGrab.grabclipboard()
        if screenshot is None:
            raise ValueError("No image in clipboard")
        screenshot.save(out_file, "PNG")
    except Exception as error_detail:
        logging.error("open_screenshot(): %s", error_detail)
        if app.OS == "UNIX":
            message = _(
                "Sorry, nothing in clipboard\nOr xclip (X11) or wl-clipboard (Wayland) is not installed\n Install xclip or wl-clipboard and try again!"
            )
            ttk.Messagebox.show_error(message, title=_("Missing package"))
        return
    open_file_common(today_dir, filename)
