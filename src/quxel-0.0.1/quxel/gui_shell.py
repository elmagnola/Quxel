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

Root window, header bar, export bar, status bar and sidebar shell.
"""

import logging
import os
import time
import ttkbootstrap as ttk
from tkinter import TclError
from ttkbootstrap.constants import BOTH, BOTTOM, DISABLED, HORIZONTAL, LEFT, RIGHT, TOP, W, X
import common
import dnd
import gui
import responsive
import version
from state import app, _
from export_bar import copy_magick_command, export_dir_browse, export_same_as_source_toggled, open_export_folder, update_export_path_label
from files import open_file, open_file_first, open_file_last, open_file_next, open_file_prev, open_screenshot
from pipeline import apply_all_button
from preview import schedule_live_preview
from settings import help_info, load_settings, save_settings
from tool_panel import change_ttk_theme, on_tool_filter_changed


def create_root():
    """Create the Tk root, style and icon."""
    logging.info("GUI: %ss", str(time.time() - app.start_time))
    app.title_begin = (
        version.__appname__ + " v" + version.__version__ + " | "
    )
    app.root = dnd.create_window(resizable=(1, 1), title=app.title_begin, className="quxel")
    responsive.apply_dpi_scaling(app.root)
    app.window_icon = gui.window_icon(
        os.path.join(os.path.dirname(__file__), "icons", "quxel-icon.png")
    )
    if app.window_icon is not None:
        app.root.iconphoto(True, app.window_icon)
    app.root.minsize(1024, 620)
    app.root.geometry(
        "%dx%d"
        % (
            min(1680, max(1024, int(app.root.winfo_screenwidth() * 0.92))),
            min(1024, max(680, int(app.root.winfo_screenheight() * 0.90))),
        )
    )
    ttk.Sizegrip()
    app.style = ttk.Style()
    # hidden file
    # https://code.activestate.com/lists/python-tkinter-discuss/3723/
    try:
        # call a dummy dialog with an impossible option to initialize the file
        # dialog without really getting a dialog window; this will throw a
        # TclError, so we need a try...except :
        try:
            app.root.tk.call("tk_getOpenFile", "-foobarbaz")
        except TclError:
            pass
        # now set the magic variables accordingly
        app.root.tk.call("set", "::tk::dialog::file::showHiddenBtn", "1")
        app.root.tk.call("set", "::tk::dialog::file::showHiddenVar", "0")
    except:
        pass


def fit_top_tabs(_event=None):
    """Match the top notebook's height to the visible tab.

    ttk.Notebook reserves the tallest tab's height for every tab, which would
    keep the empty export rows on screen while the File tab is active.
    """
    try:
        current = app.top_tabs.select()
        if not current:
            return
        tab = app.top_tabs.nametowidget(current)
        height = max(1, tab.winfo_reqheight())
        if int(app.top_tabs.cget("height")) != height:
            app.top_tabs.configure(height=height)
    except (TclError, AttributeError, ValueError):
        pass


def build_shell():
    """Build the tabbed top bar, status bar and sidebar shell."""
    ######################################################################
    # Workspace layout: tabbed file/export bar, sidebar toolbox + active
    # cards, top-aligned preview stage + details dock, slim status bar
    ######################################################################
    app.top_tabs = ttk.Notebook(bootstyle="default")
    app.header_bar = ttk.Frame(app.top_tabs)
    app.header_flow = responsive.FlowFrame(app.header_bar, pad_x=4, pad_y=2)
    app.header_flow.pack(fill=X)
    # File actions and export settings share one row of vertical space; only
    # the active tab's content is laid out.
    app.frame_export = ttk.Frame(app.top_tabs)
    app.top_tabs.add(app.header_bar, text=_("File"))
    app.top_tabs.add(app.frame_export, text=_("Export"))
    app.status_bar = ttk.Frame()
    app.main_paned = ttk.Panedwindow(orient=HORIZONTAL, bootstyle="default")

    app.top_tabs.pack(side=TOP, expand=0, fill=X, padx=5, pady=(4, 0))
    app.top_tabs.bind("<<NotebookTabChanged>>", fit_top_tabs)
    app.status_bar.pack(side=BOTTOM, expand=0, fill=X)
    app.main_paned.pack(side=TOP, expand=1, fill=BOTH)

    app.validation = app.root.register(gui.only_numbers)  # Entry validation
    app.validationint = app.root.register(gui.only_integer)
    app.validationfloat = app.root.register(gui.only_float)

    app.progressbar = ttk.Progressbar(
        app.status_bar,
        orient=HORIZONTAL,
        bootstyle="info",
        mode="determinate",
        variable=app.progressbar_var,
        maximum=100,
    )
    app.progressbar.pack(side=RIGHT, padx=8, pady=4, fill=X, expand=1)
    app.b_theme_toggle = ttk.Button(
        app.status_bar, text="\u263d Theme (F2)", bootstyle="secondary-outline", command=change_ttk_theme
    )
    app.b_theme_toggle.pack(side=RIGHT, padx=6, pady=4)
    app.b_help = ttk.Button(
        app.status_bar, text="Help (F1)", bootstyle="secondary-outline", command=help_info
    )
    app.b_help.pack(side=RIGHT, padx=2, pady=4)
    app.l_pb = ttk.Label(app.status_bar, textvariable=app.progress_files, width=20, anchor=W)
    app.l_pb.pack(side=LEFT, padx=8, pady=4)
    app.l_hint = ttk.Label(
        app.status_bar,
        text=(
            "Drop images here \u00b7 Home/PgUp/PgDn/End: browse images"
            if dnd.DND_AVAILABLE
            else "Home/PgUp/PgDn/End: browse images"
        ),
        bootstyle="secondary",
    )
    app.l_hint.pack(side=LEFT, padx=4, pady=4)

    ####################################################################
    # Header bar: file actions, current file, config save/load
    ####################################################################
    app.frame_file_select = ttk.Frame(app.header_bar)
    app.b_file_select = ttk.Button(
        app.frame_file_select, text=_("Open"), command=open_file, bootstyle="info"
    )
    app.b_file_select_screenshot = ttk.Button(
        app.frame_file_select, text=_("Clipboard"), command=open_screenshot, bootstyle="info-outline"
    )
    app.b_file_select_first = ttk.Button(
        app.frame_file_select, text="|<", bootstyle="secondary-outline", command=open_file_first
    )
    app.b_file_select_prev = ttk.Button(
        app.frame_file_select, text="<", bootstyle="secondary-outline", command=open_file_prev
    )
    app.b_file_select_next = ttk.Button(
        app.frame_file_select, text=">", bootstyle="secondary-outline", command=open_file_next
    )
    app.b_file_select_last = ttk.Button(
        app.frame_file_select, text=">|", bootstyle="secondary-outline", command=open_file_last
    )
    for _w in (
        app.b_file_select, app.b_file_select_screenshot,
        app.b_file_select_first, app.b_file_select_prev, app.b_file_select_next, app.b_file_select_last,
    ):
        _w.pack(side=LEFT, padx=2)

    app.l_file_path = ttk.Label(app.header_bar, text=_("No image"), width=22, anchor=W)
    app.l_file_dims = ttk.Label(app.header_bar, text="", width=9, bootstyle="secondary")

    app.frame_save = ttk.Frame(app.header_bar)
    app.b_last_save = ttk.Button(
        app.frame_save, text=_("Save Config"), bootstyle="secondary-outline", command=save_settings
    )
    app.b_last_read = ttk.Button(
        app.frame_save, text=_("Load Config"), bootstyle="secondary-outline", command=load_settings
    )
    app.b_last_save.pack(side=LEFT, padx=2)
    app.b_last_read.pack(side=LEFT, padx=2)
    for _group in (app.frame_file_select, app.l_file_path, app.l_file_dims, app.frame_save):
        app.header_flow.add(_group)

    ####################################################################
    # Export bar: where results go and under which name, always visible
    ####################################################################
    app.export_flow = responsive.FlowFrame(app.frame_export, pad_x=6, pad_y=4)
    app.export_flow.pack(fill=X)

    app.frame_export_dest = ttk.Frame(app.export_flow)
    app.cb_export_same = ttk.Checkbutton(
        app.frame_export_dest,
        text=_("Same folder as source"),
        variable=app.export_same_as_source,
        onvalue=1,
        offvalue=0,
        bootstyle="info-round-toggle",
        command=export_same_as_source_toggled,
    )
    app.e_export_dir = ttk.Entry(
        app.frame_export_dest, width=26, textvariable=app.export_dir
    )
    app.b_export_dir_browse = ttk.Button(
        app.frame_export_dest,
        text="...",
        width=3,
        bootstyle="secondary-outline",
        command=export_dir_browse,
    )
    for _w in (app.cb_export_same, app.e_export_dir, app.b_export_dir_browse):
        _w.pack(side=LEFT, padx=(0, 4))

    app.frame_export_name = ttk.Frame(app.export_flow)
    app.l_export_name = ttk.Label(app.frame_export_name, text=_("Name"))
    app.e_export_name = ttk.Entry(
        app.frame_export_name, width=16, textvariable=app.export_name
    )
    app.l_export_ext = ttk.Label(app.frame_export_name, text=_("Format"))
    app.co_apply_type = ttk.Combobox(
        app.frame_export_name, width=6, values=common.file_extension_patterns_output(app.PILLOW)
    )
    app.co_apply_type.configure(state="readonly")
    app.co_apply_type.current(common.file_extension_patterns_output(app.PILLOW).index(".jpg"))
    for _w in (app.l_export_name, app.e_export_name, app.l_export_ext, app.co_apply_type):
        _w.pack(side=LEFT, padx=(0, 4))

    app.frame_export_scope = ttk.Frame(app.export_flow)
    app.rb_apply_file = ttk.Radiobutton(
        app.frame_export_scope, text=_("This file"), bootstyle="info", variable=app.file_dir_selector, value="0"
    )
    app.rb_apply_dir = ttk.Radiobutton(
        app.frame_export_scope, text=_("Whole folder"), bootstyle="info", variable=app.file_dir_selector, value="1"
    )
    app.b_apply_run = ttk.Button(
        app.frame_export_scope, text=_("Run all"), bootstyle="success", command=apply_all_button
    )
    for _w in (app.rb_apply_file, app.rb_apply_dir, app.b_apply_run):
        _w.pack(side=LEFT, padx=(0, 4))

    app.frame_export_result = ttk.Frame(app.export_flow)
    app.b_export_open = ttk.Button(
        app.frame_export_result,
        text=_("Open folder"),
        bootstyle="secondary-outline",
        command=open_export_folder,
        state=DISABLED,
    )
    app.b_export_cli = ttk.Button(
        app.frame_export_result,
        text=_("Copy magick"),
        bootstyle="secondary-outline",
        command=copy_magick_command,
    )
    app.l_export_result = ttk.Label(app.frame_export_result, text="", bootstyle="secondary")
    app.b_export_open.pack(side=LEFT, padx=(0, 4))
    app.b_export_cli.pack(side=LEFT, padx=(0, 4))
    app.l_export_result.pack(side=LEFT)

    for _w in (app.frame_export_dest, app.frame_export_name, app.frame_export_scope, app.frame_export_result):
        app.export_flow.add(_w)

    app.l_export_path = ttk.Label(app.frame_export, text="", bootstyle="secondary", anchor=W)
    app.l_export_path.pack(fill=X, padx=8, pady=(0, 4))

    for _var in (app.export_dir, app.export_name):
        _var.trace_add("write", lambda *_args: update_export_path_label())
    app.co_apply_type.bind("<<ComboboxSelected>>", lambda _event: update_export_path_label())
    app.co_apply_type.bind("<<ComboboxSelected>>", lambda _event: schedule_live_preview())
    for _flow in (app.header_flow, app.export_flow):
        _flow.bind("<Configure>", fit_top_tabs, add="+")
    fit_top_tabs()

    ####################################################################
    # Sidebar: categorized tool palette (compact) + active tool cards
    ####################################################################
    app.frame_sidebar = ttk.ScrolledFrame(autohide=True)
    app.main_paned.add(app.frame_sidebar.container)

    app.frame_palette = ttk.Labelframe(app.frame_sidebar, text=_("Tools"))
    app.frame_palette.pack(side=TOP, fill=X, padx=5, pady=(5, 2))
    app.e_tool_filter = ttk.Entry(app.frame_palette, width=18)
    app.e_tool_filter.pack(fill=X, padx=5, pady=(5, 2))
    app.e_tool_filter.insert(0, _("Filter tools..."))
    app.e_tool_filter.bind("<KeyRelease>", on_tool_filter_changed)

    app.palette_container = ttk.ScrolledFrame(app.frame_palette, autohide=True, height=270)
    app.palette_container.pack(fill=X)

    app.frame_active_tools = ttk.Frame(app.frame_sidebar)
    app.frame_active_tools.pack(side=TOP, fill=BOTH, expand=1, padx=5, pady=(4, 5))

    ####################################################################
    # main row
    ####################################################################
    #####################################################
    # First column
    #####################################################
    ###########################
    # Compact categorized tool palette (replaces the old horizontal checkbox bar)
    ###########################

