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

Startup sequence and main event loop.
"""

import logging
import os
import platform
import time
import darkdetect
import ttkbootstrap as ttk
from tkinter import TkVersion
from ttkbootstrap.constants import DISABLED
import check_new_version
import convert_pillow
import dnd
import responsive
import version
from state import app, _
from export_bar import export_same_as_source_toggled
from files import file_from_command_line, open_file_common
from pipeline import compose_autoresize, fonts
from preview import fit_preview_height, preview_logo, preview_orig
from quick_actions import update_custom_preview
from settings import load_settings
from tool_panel import crop_tool_hide_show, text_tool_hide_show, tools_set, update_details
from ui_utils import log_activity


def run():
    """Finish initialization and enter the Tk event loop."""
    logging.debug("End GUI: %ss", str(time.time() - app.start_time))
    ##########################################
    # Run functions
    #

    app.Python_version = (
        "Py "
        + platform.python_version()
        + ", Tk "
        + str(TkVersion)
        + ", PIL "
        + convert_pillow.version()
    )
    app.window_title = app.title_begin + app.IMAGEMAGICK_WAND_VERSION + ", " + app.Python_version + " | "
    app.root.title(app.window_title)
    app.img_text_font_dict = fonts()  # Reading available fonts
    load_settings()  # Loading settings from config file
    app.l_border_color.configure(bg=app.img_border_color.get())
    app.l_compose_color.configure(bg=app.img_compose_color.get())

    if darkdetect.isDark():
        app.style.theme_use("bootstrap-dark")
    elif darkdetect.isLight():
        app.style.theme_use("bootstrap-light")
    responsive.sync_window_background(app.root, app.style)
    responsive.refresh_swatches()

    if app.PILLOW:
        # disable processing buttons
        app.img_logo_on.set(0)
        app.img_custom_on.set(0)
        app.cb_custom.configure(state=DISABLED)
        app.img_vignette_on.set(0)
        app.cb_vignette.configure(state=DISABLED)
        app.img_exif_on.set(0)
        app.cb_exif.configure(state=DISABLED)

    tools_set(0)
    crop_tool_hide_show()
    text_tool_hide_show()
    update_details()
    export_same_as_source_toggled()
    log_activity("Backend: %s" % app.IMAGEMAGICK_WAND_VERSION)
    if dnd.DND_AVAILABLE:
        log_activity("Drag and drop: ready")
    else:
        log_activity("Drag and drop: unavailable (install tkinterdnd2) %s" % dnd.DND_PROBLEM)
    log_activity(_("Ready"))
    app.progress_files.set(_("Ready"))
    compose_autoresize()
    update_custom_preview()
    app.command_line_file = file_from_command_line()
    if app.command_line_file:
        app.file_in_path.set(app.command_line_file)
    if os.path.isfile(app.file_in_path.get()):
        open_file_common("", app.file_in_path.get())
        app.root.after(200, preview_orig)
    if app.img_logo_on.get() == 1:
        if os.path.isfile(app.file_logo_path.get()):
            # Load preview logo
            preview_logo()


    if app.check_version.get():
        if check_new_version.check_version(version.__version__)[0]:
            ttk.Messagebox.show_warning(
                "New version of quxel is available.\nCurrent: "
                + version.__version__
                + ", New: "
                + check_new_version.check_version(version.__version__)[1]
                + "\nRun command:\npython3 -m pip install --upgrade quxel",
                title=_("New version of quxel is available"),
            )

    app.root.after(100, lambda: app.main_paned.sashpos(0, 350))
    app.root.after(250, fit_preview_height)
    logging.info("End start: %ss", str(time.time() - app.start_time))
    app.root.mainloop()

