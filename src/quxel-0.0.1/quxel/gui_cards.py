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

Tool cards and GIF/Web quick-action widgets.
"""

import shutil
import ttkbootstrap as ttk
from tkinter import PhotoImage
from ttkbootstrap.constants import BOTH, BOTTOM, DISABLED, E, EW, LEFT, N, NORMAL, RIGHT, S, W, X
import gif_tools
import responsive
from state import app, _
from files import open_file_compose, open_file_logo
from pipeline import compose_autoresize, compose_autoresize_gravity, convert_autoorient_button, convert_border_button, convert_bw_button, convert_compose_button, convert_contrast_button, convert_crop_button, convert_enhance_button, convert_logo_button, convert_mirror_button, convert_normalize_button, convert_resize_button, convert_rotate_button, convert_text_button, convert_vignette_button, crop_read
from preview import compose_preview_button, preview_orig
from quick_actions import convert_custom_button, convert_custom_clear, gif_action_button, gif_resize_button, insert_custom_snippet, update_custom_preview, update_gif_action_params, web_preset_button
from tool_panel import crop_tool_hide_show, on_tool_toggled, text_tool_hide_show
from ui_utils import color_choose, color_choose_border, color_choose_box, color_choose_compose, color_choose_rotate, color_choose_vignette
from quick_actions import CUSTOM_SNIPPETS, GIF_LABEL_TO_ACTION


def build_cards():
    """Build tool cards, quick-action widgets and the tool palette."""
    app.PALETTE_FLOWS = {}
    for _cat in ("Geometry", "Color", "Overlays", "Custom"):
        _lf = ttk.Labelframe(app.palette_container, text=_(_cat))
        _lf.pack(fill=X, padx=4, pady=2)
        _flow = responsive.FlowFrame(_lf, pad_x=4, pad_y=2)
        _flow.pack(fill=X)
        app.PALETTE_FLOWS[_cat] = _flow

    ###########################
    # Label if no tool is selected
    ###########################
    app.l_info_when_no_tool = ttk.Label(
        app.frame_active_tools,
        text=_(
            "Open or drop an image, choose tools above,\nthen press Run all or a tool's Execute button."
        ),
    )

    ###########################
    # Resize
    ###########################
    app.frame_resize = ttk.Labelframe(app.frame_active_tools, text=_("Scale/Resize"))
    app.flow_resize = responsive.FlowFrame(app.frame_resize, pad_x=5, pad_y=3)
    app.flow_resize.pack(fill=X)
    app.rb_resize_3 = ttk.Radiobutton(
        app.flow_resize, text="FullHD (1920x1080)", variable=app.img_resize, value="3"
    )
    app.rb_resize_4 = ttk.Radiobutton(
        app.flow_resize, text="2K (2048x1556)", variable=app.img_resize, value="4"
    )
    app.rb_resize_5 = ttk.Radiobutton(
        app.flow_resize, text="4K (4096x3112)", variable=app.img_resize, value="5"
    )
    app.frame_resize_max = ttk.Frame(app.flow_resize)
    app.rb_resize_1 = ttk.Radiobutton(app.frame_resize_max, text=_("Max"), variable=app.img_resize, value="1")
    app.l_resize_x = ttk.Label(app.frame_resize_max, text="X")
    app.e1_resize_x = ttk.Entry(
        app.frame_resize_max, width=4, validate="key", validatecommand=(app.validation, "%S")
    )
    app.l_resize_y = ttk.Label(app.frame_resize_max, text="Y")
    app.e1_resize_y = ttk.Entry(
        app.frame_resize_max, width=4, validate="key", validatecommand=(app.validation, "%S")
    )
    for _w in (app.rb_resize_1, app.l_resize_x, app.e1_resize_x, app.l_resize_y, app.e1_resize_y):
        _w.pack(side=LEFT, padx=3)
    app.frame_resize_percent = ttk.Frame(app.flow_resize)
    app.rb_resize_2 = ttk.Radiobutton(
        app.frame_resize_percent, text=_("Percent"), variable=app.img_resize, value="2"
    )
    app.e2_resize = ttk.Entry(
        app.frame_resize_percent, width=3, validate="key", validatecommand=(app.validation, "%S")
    )
    app.rb_resize_2.pack(side=LEFT, padx=3)
    app.e2_resize.pack(side=LEFT, padx=3)
    app.b_resize_run = ttk.Button(app.flow_resize, text=_("Execute"), command=convert_resize_button)
    for _w in (
        app.rb_resize_3, app.rb_resize_4, app.rb_resize_5,
        app.frame_resize_max, app.frame_resize_percent, app.b_resize_run,
    ):
        app.flow_resize.add(_w)

    ############################
    # crop
    ############################
    app.frame_crop = ttk.Labelframe(app.frame_active_tools, text=_("Crop"))
    app.frame_crop.grid(row=2, column=0, sticky=(N, W, E), padx=5, pady=4)
    app.l_crop_hint = ttk.Label(
        app.frame_crop,
        text=_("Drag on the Original preview to select, or click two corners."),
        bootstyle="secondary",
        wraplength=240,
        justify=LEFT,
    )
    app.l_crop_hint.grid(row=0, column=0, sticky=W, padx=5, pady=(3, 0))

    app.rb1_crop = ttk.Radiobutton(
        app.frame_crop,
        variable=app.img_crop,
        value="1",
        text=_("Two corners (x1, y1) and (x2, y2)"),
        command=crop_tool_hide_show,
    )
    app.f_clickL_crop = ttk.Frame(app.frame_crop)
    app.l_clickL_crop = ttk.Label(app.f_clickL_crop, text=_("Corner 1 (x, y)"))
    app.e1_crop_1 = ttk.Entry(
        app.f_clickL_crop, width=5, validate="key", validatecommand=(app.validation, "%S")
    )
    app.e2_crop_1 = ttk.Entry(
        app.f_clickL_crop, width=5, validate="key", validatecommand=(app.validation, "%S")
    )
    app.f_clickR_crop = ttk.Frame(app.frame_crop)
    app.l_clickR_crop = ttk.Label(app.f_clickR_crop, text=_("Corner 2 (x, y)"))
    app.e3_crop_1 = ttk.Entry(
        app.f_clickR_crop, width=5, validate="key", validatecommand=(app.validation, "%S")
    )
    app.e4_crop_1 = ttk.Entry(
        app.f_clickR_crop, width=5, validate="key", validatecommand=(app.validation, "%S")
    )

    app.rb2_crop = ttk.Radiobutton(
        app.frame_crop,
        variable=app.img_crop,
        value="2",
        text=_("Origin (x1,y1) and size (X, Y)"),
        command=crop_tool_hide_show,
    )
    app.frame_crop_2 = ttk.Frame(app.frame_crop)
    app.e1_crop_2 = ttk.Entry(
        app.frame_crop_2, width=5, validate="key", validatecommand=(app.validation, "%S")
    )
    app.e2_crop_2 = ttk.Entry(
        app.frame_crop_2, width=5, validate="key", validatecommand=(app.validation, "%S")
    )
    app.e3_crop_2 = ttk.Entry(
        app.frame_crop_2, width=5, validate="key", validatecommand=(app.validation, "%S")
    )
    app.e4_crop_2 = ttk.Entry(
        app.frame_crop_2, width=5, validate="key", validatecommand=(app.validation, "%S")
    )

    app.rb3_crop = ttk.Radiobutton(
        app.frame_crop,
        variable=app.img_crop,
        value="3",
        text=_("Offset (dx,dy), size (X, Y) and gravity"),
        command=crop_tool_hide_show,
    )
    app.frame_crop_3 = ttk.Frame(app.frame_crop)
    app.e1_crop_3 = ttk.Entry(
        app.frame_crop_3, width=5, validate="key", validatecommand=(app.validation, "%S")
    )
    app.e2_crop_3 = ttk.Entry(
        app.frame_crop_3, width=5, validate="key", validatecommand=(app.validation, "%S")
    )
    app.e3_crop_3 = ttk.Entry(
        app.frame_crop_3, width=5, validate="key", validatecommand=(app.validation, "%S")
    )
    app.e4_crop_3 = ttk.Entry(
        app.frame_crop_3, width=5, validate="key", validatecommand=(app.validation, "%S")
    )

    app.frame_crop_gravity = ttk.Frame(app.frame_crop)
    app.rb_crop_NW = ttk.Radiobutton(
        app.frame_crop_gravity, text="NW", variable=app.img_crop_gravity, value="NW", command=preview_orig
    )
    app.rb_crop_N = ttk.Radiobutton(
        app.frame_crop_gravity, text="N", variable=app.img_crop_gravity, value="N", command=preview_orig
    )
    app.rb_crop_NE = ttk.Radiobutton(
        app.frame_crop_gravity, text="NE", variable=app.img_crop_gravity, value="NE", command=preview_orig
    )
    app.rb_crop_W = ttk.Radiobutton(
        app.frame_crop_gravity, text="W", variable=app.img_crop_gravity, value="W", command=preview_orig
    )
    app.rb_crop_C = ttk.Radiobutton(
        app.frame_crop_gravity, text=_("Center"), variable=app.img_crop_gravity, value="C", command=preview_orig
    )
    app.rb_crop_E = ttk.Radiobutton(
        app.frame_crop_gravity, text="E", variable=app.img_crop_gravity, value="E", command=preview_orig
    )
    app.rb_crop_SW = ttk.Radiobutton(
        app.frame_crop_gravity, text="SW", variable=app.img_crop_gravity, value="SW", command=preview_orig
    )
    app.rb_crop_S = ttk.Radiobutton(
        app.frame_crop_gravity, text="S", variable=app.img_crop_gravity, value="S", command=preview_orig
    )
    app.rb_crop_SE = ttk.Radiobutton(
        app.frame_crop_gravity, text="SE", variable=app.img_crop_gravity, value="SE", command=preview_orig
    )
    app.frame_crop_buttons = ttk.Frame(app.frame_crop)
    app.b_crop_show = ttk.Button(
        app.frame_crop_buttons, text=_("Preview"), command=preview_orig, bootstyle="outline"
    )
    app.b_crop_read = ttk.Button(
        app.frame_crop_buttons, text=_("From image"), command=crop_read, bootstyle="outline"
    )
    app.b_crop_run = ttk.Button(app.frame_crop_buttons, text=_("Execute"), command=convert_crop_button)

    app.rb1_crop.grid(row=1, column=0, sticky=W, padx=5, pady=3)
    app.f_clickL_crop.grid(row=2, column=0, sticky=W, padx=15, pady=2)
    app.f_clickR_crop.grid(row=3, column=0, sticky=W, padx=15, pady=2)
    app.rb2_crop.grid(row=4, column=0, sticky=W, padx=5, pady=3)
    app.frame_crop_2.grid(row=5, column=0, sticky=W, padx=15, pady=2)
    app.rb3_crop.grid(row=6, column=0, sticky=W, padx=5, pady=3)
    app.frame_crop_3.grid(row=7, column=0, sticky=W, padx=15, pady=2)
    app.frame_crop_gravity.grid(row=8, column=0, sticky=W, padx=15, pady=2)
    app.frame_crop_buttons.grid(row=9, column=0, sticky=W, padx=5, pady=5)

    for _parent, _labels, _entries in (
        (app.f_clickL_crop, ("x", "y"), (app.e1_crop_1, app.e2_crop_1)),
        (app.f_clickR_crop, ("x", "y"), (app.e3_crop_1, app.e4_crop_1)),
        (app.frame_crop_2, ("x1", "y1", "X", "Y"), (app.e1_crop_2, app.e2_crop_2, app.e3_crop_2, app.e4_crop_2)),
        (app.frame_crop_3, ("dx", "dy", "X", "Y"), (app.e1_crop_3, app.e2_crop_3, app.e3_crop_3, app.e4_crop_3)),
    ):
        for _col, (_label, _entry) in enumerate(zip(_labels, _entries)):
            ttk.Label(_parent, text=_label).grid(row=1, column=_col * 2, padx=(5, 1), sticky=W)
            _entry.grid(row=1, column=_col * 2 + 1, padx=(0, 8), sticky=W)
        _parent.grid_columnconfigure(len(_entries) * 2, weight=1)
    app.l_clickL_crop.grid(row=0, column=0, columnspan=4, sticky=W)
    app.l_clickR_crop.grid(row=0, column=0, columnspan=4, sticky=W)

    for _r, _rb_row in enumerate(
        ((app.rb_crop_NW, app.rb_crop_N, app.rb_crop_NE),
         (app.rb_crop_W, app.rb_crop_C, app.rb_crop_E),
         (app.rb_crop_SW, app.rb_crop_S, app.rb_crop_SE)), start=1
    ):
        for _c, _rb in enumerate(_rb_row, start=1):
            _rb.grid(row=_r, column=_c, padx=4, pady=1, sticky=W)

    app.b_crop_read.grid(row=1, column=1, padx=(0, 5), sticky=W)
    app.b_crop_show.grid(row=1, column=2, padx=5, sticky=W)
    app.b_crop_run.grid(row=1, column=3, padx=15, sticky=W)

    ###########################
    # Tekst
    ###########################
    app.frame_text = ttk.Labelframe(app.frame_active_tools, text=_("Add text"))
    app.e_text = ttk.Entry(app.frame_text, width=30)

    app.rb_text_in = ttk.Radiobutton(
        app.frame_text,
        text=_("Inside"),
        variable=app.img_text_inout,
        value="0",
        command=text_tool_hide_show,
    )
    app.rb_text_out = ttk.Radiobutton(
        app.frame_text,
        text=_("Outside"),
        variable=app.img_text_inout,
        value="1",
        command=text_tool_hide_show,
    )
    app.cb_text_box = ttk.Checkbutton(
        app.frame_text, text=_("Background"), variable=app.img_text_box, onvalue="1", offvalue="0"
    )
    app.cb_text_arrow = ttk.Checkbutton(
        app.frame_text, text=_("Arrow"), variable=app.img_text_arrow, onvalue="1", offvalue="0"
    )
    app.cb_text_gravity = ttk.Checkbutton(
        app.frame_text,
        text=_("Gravity"),
        variable=app.img_text_gravity_onoff,
        onvalue="1",
        offvalue="0",
        command=text_tool_hide_show,
    )
    app.l_text_xy_x = ttk.Label(app.frame_text, text=_("dx"))
    app.l_text_xy_y = ttk.Label(app.frame_text, text=_("dy"))
    app.e_text_x = ttk.Entry(
        app.frame_text, width=4, validate="key", validatecommand=(app.validation, "%S")
    )
    app.e_text_y = ttk.Entry(
        app.frame_text, width=4, validate="key", validatecommand=(app.validation, "%S")
    )

    app.frame_text_gravity = ttk.Frame(app.frame_text)
    app.rb_text_NW = ttk.Radiobutton(app.frame_text_gravity, text="NW", variable=app.img_text_gravity, value="NW")
    app.rb_text_N = ttk.Radiobutton(app.frame_text_gravity, text="N", variable=app.img_text_gravity, value="N")
    app.rb_text_NE = ttk.Radiobutton(app.frame_text_gravity, text="NE", variable=app.img_text_gravity, value="NE")
    app.rb_text_W = ttk.Radiobutton(app.frame_text_gravity, text="W", variable=app.img_text_gravity, value="W")
    app.rb_text_C = ttk.Radiobutton(app.frame_text_gravity, text=_("Center"), variable=app.img_text_gravity, value="C")
    app.rb_text_E = ttk.Radiobutton(app.frame_text_gravity, text="E", variable=app.img_text_gravity, value="E")
    app.rb_text_SW = ttk.Radiobutton(app.frame_text_gravity, text="SW", variable=app.img_text_gravity, value="SW")
    app.rb_text_S = ttk.Radiobutton(app.frame_text_gravity, text="S", variable=app.img_text_gravity, value="S")
    app.rb_text_SE = ttk.Radiobutton(app.frame_text_gravity, text="SE", variable=app.img_text_gravity, value="SE")

    app.co_text_font = ttk.Combobox(app.frame_text, width=20, textvariable=app.img_text_font)
    app.co_text_font.configure(state="readonly")
    app.e_text_size = ttk.Entry(
        app.frame_text, width=3, validate="key", validatecommand=(app.validation, "%S")
    )
    app.l_text_color = responsive.ColorSwatch(app.frame_text, text=_("Color test"), width=10)
    app.b_text_color = ttk.Button(
        app.frame_text, text=_("Font"), command=color_choose, bootstyle="outline"
    )
    app.l_text_heght = ttk.Label(app.frame_text, text=_("Height"))
    app.b_text_box_color = ttk.Button(
        app.frame_text, text=_("Background"), command=color_choose_box, bootstyle="outline"
    )
    app.b_text_run = ttk.Button(app.frame_text, text=_("Execute"), command=convert_text_button)

    app.e_text.grid(row=1, column=1, columnspan=4, sticky=EW, padx=5, pady=(5, 2))
    app.rb_text_in.grid(row=2, column=1, sticky=W, padx=5, pady=1)
    app.rb_text_out.grid(row=3, column=1, sticky=W, padx=5, pady=1)
    app.frame_text_gravity.grid(row=2, column=2, rowspan=3, padx=5, pady=2, sticky=(W, N))
    app.cb_text_gravity.grid(row=2, column=3, sticky=W, pady=1)
    app.cb_text_arrow.grid(row=3, column=3, sticky=W, pady=1)
    if not app.PILLOW:
        app.cb_text_box.grid(row=4, column=3, sticky=W, pady=1)
    app.l_text_xy_x.grid(row=5, column=1, sticky=W, padx=5, pady=1)
    app.e_text_x.grid(row=5, column=2, sticky=W, padx=5, pady=1)
    app.l_text_xy_y.grid(row=5, column=3, sticky=W, padx=5, pady=1)
    app.e_text_y.grid(row=5, column=4, sticky=W, padx=5, pady=1)

    for _r, _rb_row in enumerate(
        ((app.rb_text_NW, app.rb_text_N, app.rb_text_NE),
         (app.rb_text_W, app.rb_text_C, app.rb_text_E),
         (app.rb_text_SW, app.rb_text_S, app.rb_text_SE)), start=1
    ):
        for _c, _rb in enumerate(_rb_row, start=1):
            _rb.grid(row=_r, column=_c, padx=2, pady=1, sticky=W)

    app.co_text_font.grid(row=6, column=1, columnspan=2, sticky=EW, padx=5, pady=(4, 2))
    app.l_text_heght.grid(row=6, column=3, sticky=W, padx=5)
    app.e_text_size.grid(row=6, column=4, sticky=W, padx=5)
    app.l_text_color.grid(row=7, column=1, sticky=W, padx=5, pady=2)
    app.b_text_color.grid(row=7, column=2, sticky=W, padx=5, pady=2)
    app.b_text_box_color.grid(row=7, column=3, columnspan=2, sticky=W, padx=5, pady=2)

    app.frame_text_rotate = ttk.Frame(app.frame_text)
    app.flow_text_rotate = responsive.FlowFrame(app.frame_text_rotate, pad_x=4, pad_y=2)
    app.flow_text_rotate.pack(fill=X)
    app.rb_text_rotate_0 = ttk.Radiobutton(app.flow_text_rotate, text="0", variable=app.img_text_rotate, value="0")
    app.rb_text_rotate_90 = ttk.Radiobutton(app.flow_text_rotate, text="90", variable=app.img_text_rotate, value="90")
    app.rb_text_rotate_180 = ttk.Radiobutton(app.flow_text_rotate, text="180", variable=app.img_text_rotate, value="180")
    app.rb_text_rotate_270 = ttk.Radiobutton(app.flow_text_rotate, text="270", variable=app.img_text_rotate, value="270")
    app.rb_text_rotate_own = ttk.Radiobutton(app.flow_text_rotate, text=_("Custom"), variable=app.img_text_rotate, value="-1")
    app.e_text_angle = ttk.Entry(
        app.flow_text_rotate, width=3, validate="key", validatecommand=(app.validation, "%S")
    )
    if not app.PILLOW:
        for _w in (
            app.rb_text_rotate_0, app.rb_text_rotate_90, app.rb_text_rotate_180,
            app.rb_text_rotate_270, app.rb_text_rotate_own, app.e_text_angle,
        ):
            app.flow_text_rotate.add(_w)
        app.frame_text_rotate.grid(row=8, column=1, columnspan=4, sticky=EW, padx=5, pady=2)
    app.b_text_run.grid(row=9, column=1, columnspan=4, sticky=E, padx=5, pady=5)
    app.frame_text.columnconfigure(1, weight=1)

    ###########################
    # Rotate
    ###########################
    app.frame_rotate = ttk.Labelframe(app.frame_active_tools, text=_("Rotate"))
    app.flow_rotate = responsive.FlowFrame(app.frame_rotate, pad_x=5, pad_y=3)
    app.flow_rotate.pack(fill=X)
    app.rb_rotate_90 = ttk.Radiobutton(app.flow_rotate, text="90", variable=app.img_rotate, value="90")
    app.rb_rotate_180 = ttk.Radiobutton(app.flow_rotate, text="180", variable=app.img_rotate, value="180")
    app.rb_rotate_270 = ttk.Radiobutton(app.flow_rotate, text="270", variable=app.img_rotate, value="270")
    app.frame_rotate_own = ttk.Frame(app.flow_rotate)
    app.rb_rotate_own = ttk.Radiobutton(app.frame_rotate_own, text=_("Custom"), variable=app.img_rotate, value="0")
    app.e_rotate_own = ttk.Entry(
        app.frame_rotate_own, width=3, validate="key", validatecommand=(app.validation, "%S")
    )
    app.rb_rotate_own.pack(side=LEFT, padx=5)
    app.e_rotate_own.pack(side=LEFT, padx=3)
    app.frame_rotate_color = ttk.Frame(app.flow_rotate)
    app.l_rotate_color = responsive.ColorSwatch(app.frame_rotate_color, width=3)
    app.b_rotate_color = ttk.Button(
        app.frame_rotate_color, text=_("Color"), command=color_choose_rotate, bootstyle="outline"
    )
    app.l_rotate_color.pack(side=LEFT, padx=3)
    app.b_rotate_color.pack(side=LEFT, padx=3)
    app.b_rotate_run = ttk.Button(app.flow_rotate, text=_("Execute"), command=convert_rotate_button)
    for _w in (
        app.rb_rotate_90, app.rb_rotate_180, app.rb_rotate_270, app.frame_rotate_own,
        app.frame_rotate_color, app.b_rotate_run,
    ):
        app.flow_rotate.add(_w)

    ###########################
    # Border
    ###########################
    app.frame_border = ttk.Labelframe(app.frame_active_tools, text=_("Border"))
    app.l_border_color = responsive.ColorSwatch(app.frame_border, width=3)
    app.l_border_we = ttk.Label(app.frame_border, text="WE")
    app.e_border_we = ttk.Entry(
        app.frame_border, width=3, validate="key", validatecommand=(app.validation, "%S")
    )
    app.l_border_ns = ttk.Label(app.frame_border, text="NS")
    app.e_border_ns = ttk.Entry(
        app.frame_border, width=3, validate="key", validatecommand=(app.validation, "%S")
    )
    app.b_border_color = ttk.Button(
        app.frame_border, text=_("Color"), command=color_choose_border, bootstyle="outline"
    )
    app.b_border_run = ttk.Button(
        app.frame_border, text=_("Execute"), command=convert_border_button
    )

    app.l_border_we.grid(row=1, column=1, padx=5, pady=0)
    app.e_border_we.grid(row=1, column=2, padx=5, pady=0)
    app.l_border_ns.grid(row=2, column=1, padx=5, pady=5)
    app.e_border_ns.grid(row=2, column=2, padx=5, pady=5)
    app.l_border_color.grid(row=1, column=3)
    app.b_border_color.grid(row=1, column=5, padx=5, pady=0)
    app.b_border_run.grid(row=2, column=5, padx=5, pady=5, sticky=E)

    ############################
    # Black-white
    ############################
    app.frame_bw = ttk.Labelframe(app.frame_active_tools, text=_("Black-white"))
    app.rb1_bw = ttk.Radiobutton(app.frame_bw, text=_("Black-white"), variable=app.img_bw, value="1")
    app.rb2_bw = ttk.Radiobutton(app.frame_bw, text=_("Sepia"), variable=app.img_bw, value="2")
    app.e_bw_sepia = ttk.Entry(
        app.frame_bw, width=3, validate="key", validatecommand=(app.validation, "%S")
    )
    app.l_bw_sepia = ttk.Label(app.frame_bw, text="%")
    app.rb3_bw = ttk.Radiobutton(app.frame_bw, text=_("Threshold"), variable=app.img_bw, value="3")
    app.e_threshold = ttk.Entry(
        app.frame_bw, width=3, textvariable=app.e_threshold, validate="key", validatecommand=(app.validation, "%S")
    )
    app.l_threshold = ttk.Label(app.frame_bw, text="%")
    app.b_bw_run = ttk.Button(app.frame_bw, text=_("Execute"), command=convert_bw_button)

    app.rb1_bw.grid(row=1, column=1, padx=5, pady=5, sticky=W)
    if not app.PILLOW:
        app.rb2_bw.grid(row=2, column=1, padx=5, pady=2, sticky=W)
        app.e_bw_sepia.grid(row=2, column=2, padx=5, pady=2, sticky=W)
        app.l_bw_sepia.grid(row=2, column=3, padx=5, pady=2, sticky=W)
    app.rb3_bw.grid(row=3, column=1, padx=5, pady=2, sticky=W)
    app.e_threshold.grid(row=3, column=2, padx=5, pady=2, sticky=W)
    app.l_threshold.grid(row=3, column=3, padx=5, pady=2, sticky=W)
    app.b_bw_run.grid(row=1, column=3, padx=5, pady=5, sticky=E)

    ########################
    # Contrast
    #########################
    app.frame_contrast = ttk.Labelframe(app.frame_active_tools, text=_("Contrast"))
    app.rb1_contrast = ttk.Radiobutton(
        app.frame_contrast, text=_("Stretch"), variable=app.img_contrast, value="1"
    )
    app.rb2_contrast = ttk.Radiobutton(
        app.frame_contrast, text=_("Contrast"), variable=app.img_contrast, value="2"
    )
    app.co_contrast_selection = ttk.Combobox(app.frame_contrast, width=3, values=app.contrast_selection)
    app.co_contrast_selection.configure(state="readonly")

    app.e1_contrast = ttk.Entry(app.frame_contrast, width=4)
    app.e2_contrast = ttk.Entry(app.frame_contrast, width=4)
    app.l1_contrast = ttk.Label(app.frame_contrast, text=_("Black"))
    app.l2_contrast = ttk.Label(app.frame_contrast, text=_("White"))
    app.b_contrast_run = ttk.Button(
        app.frame_contrast, text=_("Execute"), command=convert_contrast_button
    )

    app.rb1_contrast.grid(row=1, column=1, padx=5, pady=5, sticky=W)
    app.l1_contrast.grid(row=1, column=2, padx=5, pady=5, sticky=E)
    app.e1_contrast.grid(row=1, column=3, padx=5, pady=5, sticky=E)
    app.l2_contrast.grid(row=1, column=4, padx=5, pady=5, sticky=W)
    app.e2_contrast.grid(row=1, column=5, padx=5, pady=5, sticky=W)
    if not app.PILLOW:
        app.rb2_contrast.grid(row=2, column=1, padx=5, pady=5, sticky=W)
        app.co_contrast_selection.grid(row=2, column=2, padx=5, pady=5, sticky=W)
    app.b_contrast_run.grid(row=2, column=3, padx=5, pady=5, columnspan=3, sticky=E)

    ############################
    # Color normalize
    ############################
    app.frame_normalize = ttk.Labelframe(app.frame_active_tools, text=_("Color normalize"))
    app.rb1_normalize = ttk.Radiobutton(
        app.frame_normalize, text=_("Normalize"), variable=app.img_normalize, value="1"
    )
    app.rb2_normalize = ttk.Radiobutton(
        app.frame_normalize, text=_("AutoLevel"), variable=app.img_normalize, value="2"
    )
    app.l_normalize_channel = ttk.Label(app.frame_normalize, text=_("Channel:"))
    app.co_normalize_channel = ttk.Combobox(app.frame_normalize, width=7, values=app.normalize_channels)
    app.co_normalize_channel.configure(state="readonly")
    app.b_normalize_run = ttk.Button(
        app.frame_normalize, text=_("Execute"), command=convert_normalize_button
    )

    app.rb1_normalize.grid(row=1, column=1, padx=5, pady=0, sticky=W)
    if not app.PILLOW:
        app.l_normalize_channel.grid(row=1, column=2, padx=5, pady=4, sticky=E)
        app.co_normalize_channel.grid(row=1, column=3, padx=5, pady=4, sticky=E)
    app.rb2_normalize.grid(row=2, column=1, padx=5, pady=4, sticky=W)
    app.b_normalize_run.grid(row=2, column=2, columnspan=2, padx=5, pady=4, sticky=E)

    ###########################
    # Mirror
    ###########################
    app.frame_mirror = ttk.Labelframe(app.frame_active_tools, text=_("Mirror"))

    app.cb_mirror_flip = ttk.Checkbutton(
        app.frame_mirror, text="NS", variable=app.img_mirror_flip, offvalue="0", onvalue="1"
    )
    app.cb_mirror_flop = ttk.Checkbutton(
        app.frame_mirror, text="WE", variable=app.img_mirror_flop, offvalue="0", onvalue="1"
    )
    app.b_mirror_run = ttk.Button(
        app.frame_mirror, text=_("Execute"), command=convert_mirror_button
    )

    app.cb_mirror_flip.grid(row=1, column=1, sticky=(N, W, E, S), padx=5, pady=5)
    app.cb_mirror_flop.grid(row=1, column=2, sticky=(N, W, E, S), padx=5, pady=5)
    app.b_mirror_run.grid(row=1, column=5, sticky=E, padx=5, pady=5)

    ###########################
    # vignette
    ###########################
    app.frame_vignette = ttk.Labelframe(app.frame_active_tools, text=_("Vignette"))
    app.l_vignette_radius = ttk.Label(app.frame_vignette, text=_("Radius"))
    app.e_vignette_radius = ttk.Entry(
        app.frame_vignette, width=3, validate="key", validatecommand=(app.validation, "%S")
    )
    app.l_vignette_sigma = ttk.Label(app.frame_vignette, text=_("Sigma"))
    app.e_vignette_sigma = ttk.Entry(
        app.frame_vignette, width=3, validate="key", validatecommand=(app.validation, "%S")
    )
    app.l_vignette_dx = ttk.Label(app.frame_vignette, text=_("dx"))
    app.e_vignette_dx = ttk.Entry(
        app.frame_vignette, width=3, validate="key", validatecommand=(app.validationint, "%S")
    )
    app.l_vignette_dy = ttk.Label(app.frame_vignette, text=_("dy"))
    app.e_vignette_dy = ttk.Entry(
        app.frame_vignette, width=3, validate="key", validatecommand=(app.validationint, "%S")
    )
    app.l_vignette_color = responsive.ColorSwatch(app.frame_vignette, width=3)
    app.b_vignette_color = ttk.Button(
        app.frame_vignette, text=_("Color"), command=color_choose_vignette, bootstyle="outline"
    )
    app.b_vignette_run = ttk.Button(
        app.frame_vignette, text=_("Execute"), command=convert_vignette_button
    )
    app.l_vignette_radius.grid(row=1, column=1, padx=5, pady=0)
    app.e_vignette_radius.grid(row=1, column=2, padx=5, pady=0)
    app.l_vignette_sigma.grid(row=2, column=1, padx=5, pady=5)
    app.e_vignette_sigma.grid(row=2, column=2, padx=5, pady=5)
    app.l_vignette_dx.grid(row=1, column=3, padx=5, pady=0)
    app.e_vignette_dx.grid(row=1, column=4, padx=5, pady=0)
    app.l_vignette_dy.grid(row=2, column=3, padx=5, pady=5)
    app.e_vignette_dy.grid(row=2, column=4, padx=5, pady=5)
    app.l_vignette_color.grid(row=1, column=5)
    app.b_vignette_color.grid(row=1, column=6, padx=5, pady=0)
    app.b_vignette_run.grid(row=2, column=6, padx=5, pady=5)

    ###########################
    # Logo
    ###########################
    app.frame_logo = ttk.Labelframe(app.frame_active_tools, text=_("Logo"))

    app.b_logo_select = ttk.Button(
        app.frame_logo, text=_("File selection"), command=open_file_logo, bootstyle="outline"
    )

    app.b_logo_run = ttk.Button(app.frame_logo, text=_("Execute"), command=convert_logo_button)
    app.l_logo_filename = ttk.Label(app.frame_logo, width=25)

    app.b_logo_select.grid(row=1, column=1, padx=5, pady=5)
    app.l_logo_filename.grid(row=1, column=2, padx=5, pady=5, sticky=W)
    app.b_logo_run.grid(row=1, column=3, padx=5, pady=5, sticky=E)

    app.frame_logo_xy = ttk.Frame(app.frame_logo)
    app.l_logo_XxY = ttk.Label(app.frame_logo_xy, text=_("Width\nHeight"))
    app.l_logo_dxdy = ttk.Label(app.frame_logo_xy, text=_("Offset\n(dx,dy)"))
    app.e_logo_width = ttk.Entry(
        app.frame_logo_xy, width=4, validate="key", validatecommand=(app.validation, "%S")
    )
    app.e_logo_height = ttk.Entry(
        app.frame_logo_xy, width=4, validate="key", validatecommand=(app.validation, "%S")
    )
    app.e_logo_dx = ttk.Entry(
        app.frame_logo_xy, width=4, validate="key", validatecommand=(app.validation, "%S")
    )
    app.e_logo_dy = ttk.Entry(
        app.frame_logo_xy, width=4, validate="key", validatecommand=(app.validation, "%S")
    )

    app.frame_logo_xy.grid(row=2, column=2, padx=5, pady=5)
    app.l_logo_XxY.grid(row=1, column=1, sticky=W, padx=5)
    app.e_logo_width.grid(row=2, column=1, sticky=W, padx=5)
    app.e_logo_height.grid(row=3, column=1, sticky=W, padx=5)
    app.l_logo_dxdy.grid(row=1, column=2, sticky=W, padx=5)
    app.e_logo_dx.grid(row=2, column=2, sticky=W, padx=5)
    app.e_logo_dy.grid(row=3, column=2, sticky=W, padx=5)

    app.frame_logo_gravity = ttk.Frame(app.frame_logo)
    app.rb_logo_NW = ttk.Radiobutton(
        app.frame_logo_gravity, text="NW", variable=app.img_logo_gravity, value="NW"
    )
    app.rb_logo_N = ttk.Radiobutton(
        app.frame_logo_gravity, text="N", variable=app.img_logo_gravity, value="N"
    )
    app.rb_logo_NE = ttk.Radiobutton(
        app.frame_logo_gravity, text="NE", variable=app.img_logo_gravity, value="NE"
    )
    app.rb_logo_W = ttk.Radiobutton(
        app.frame_logo_gravity, text="W", variable=app.img_logo_gravity, value="W"
    )
    app.rb_logo_C = ttk.Radiobutton(
        app.frame_logo_gravity, text=_("Center"), variable=app.img_logo_gravity, value="C"
    )
    app.rb_logo_E = ttk.Radiobutton(
        app.frame_logo_gravity, text="E", variable=app.img_logo_gravity, value="E"
    )
    app.rb_logo_SW = ttk.Radiobutton(
        app.frame_logo_gravity, text="SW", variable=app.img_logo_gravity, value="SW"
    )
    app.rb_logo_S = ttk.Radiobutton(
        app.frame_logo_gravity, text="S", variable=app.img_logo_gravity, value="S"
    )
    app.rb_logo_SE = ttk.Radiobutton(
        app.frame_logo_gravity, text="SE", variable=app.img_logo_gravity, value="SE"
    )
    app.frame_logo_gravity.grid(row=2, column=3, padx=5, pady=5, sticky=(S, E))

    app.rb_logo_NW.grid(row=1, column=1, sticky=W, padx=3, pady=2)
    app.rb_logo_N.grid(row=1, column=2, padx=3, pady=2)
    app.rb_logo_NE.grid(row=1, column=3, sticky=W, padx=3, pady=2)
    app.rb_logo_W.grid(row=2, column=1, sticky=W, padx=3, pady=2)
    app.rb_logo_C.grid(row=2, column=2, padx=3, pady=2)
    app.rb_logo_E.grid(row=2, column=3, sticky=W, padx=3, pady=2)
    app.rb_logo_SW.grid(row=3, column=1, sticky=W, padx=3, pady=2)
    app.rb_logo_S.grid(row=3, column=2, padx=3, pady=2)
    app.rb_logo_SE.grid(row=3, column=3, sticky=W, padx=3, pady=2)

    app.frame_logo_preview = ttk.Frame(app.frame_logo)
    app.frame_logo_preview.grid(row=2, column=1)
    app.pi_logo_preview = PhotoImage()
    app.l_logo_preview_pi = ttk.Label(app.frame_logo_preview, image=app.pi_logo_preview)
    app.l_logo_preview = ttk.Label(app.frame_logo_preview)
    app.l_logo_preview_pi.grid(row=2, column=1, padx=5, pady=1)
    app.l_logo_preview.grid(row=1, column=1, padx=5, pady=1)

    ############################
    # Custom command
    ############################
    app.frame_custom = ttk.Labelframe(app.frame_active_tools, text=_("Custom command"))

    app.b_custom_clear = ttk.Button(
        app.frame_custom, text=_("Clear"), bootstyle="warning", command=convert_custom_clear
    )
    app.b_custom_run = ttk.Button(
        app.frame_custom, text=_("Execute"), command=convert_custom_button
    )

    app.frame_custom_snippet = ttk.Frame(app.frame_custom)
    app.co_custom_snippet = ttk.Combobox(
        app.frame_custom_snippet,
        width=22,
        state="readonly",
        values=list(CUSTOM_SNIPPETS),
    )
    app.co_custom_snippet.current(0)
    app.b_custom_insert = ttk.Button(
        app.frame_custom_snippet, text=_("Insert"), command=insert_custom_snippet, bootstyle="outline"
    )
    app.co_custom_snippet.pack(side=LEFT, padx=5, pady=5)
    app.b_custom_insert.pack(side=LEFT, padx=5, pady=5)
    app.frame_custom_snippet.pack(fill=X, padx=5, pady=(5, 0))

    app.frame_custom_buttons = ttk.Frame(app.frame_custom)
    app.b_custom_clear.pack(side=RIGHT, padx=5, pady=5)
    app.b_custom_run.pack(side=RIGHT, padx=5, pady=5)
    app.frame_custom_buttons.pack(fill=X)

    app.t_custom = ttk.ScrolledText(
        app.frame_custom, state=NORMAL, height=5, width=40, wrap="word", undo=True
    )
    app.l_custom_preview = ttk.Label(app.frame_custom, text="", wraplength=360, justify=LEFT)

    app.t_custom.pack(fill=BOTH, padx=5, pady=5)
    app.l_custom_preview.pack(fill=X, padx=5, pady=(0, 5))
    app.t_custom.bind("<KeyRelease>", update_custom_preview)
    app.co_custom_snippet.bind("<<ComboboxSelected>>", insert_custom_snippet)

    ###########################
    # Compose
    ###########################
    app.frame_compose = ttk.Labelframe(app.frame_active_tools, text=_("Compose"))

    # ## Main
    app.frame_compose_main = ttk.Frame(app.frame_compose)
    app.b_compose_select = ttk.Button(
        app.frame_compose_main,
        text=_("File selection"),
        command=open_file_compose,
        bootstyle="outline",
    )
    app.rb_compose_bottom = ttk.Radiobutton(
        app.frame_compose_main,
        text=_("Bottom"),
        variable=app.img_compose_right,
        value="0",
        command=compose_autoresize_gravity,
    )
    app.rb_compose_right = ttk.Radiobutton(
        app.frame_compose_main,
        text=_("Right"),
        variable=app.img_compose_right,
        value="1",
        command=compose_autoresize_gravity,
    )
    app.cb_compose_autoresize = ttk.Checkbutton(
        app.frame_compose_main,
        text=_("Autoresize"),
        variable=app.img_compose_autoresize,
        onvalue="1",
        offvalue="0",
        command=compose_autoresize,
    )

    app.b_compose_run = ttk.Button(
        app.frame_compose_main, text=_("Execute"), command=convert_compose_button
    )

    app.b_compose_select.pack(padx=5, pady=5, anchor=W, side=LEFT)
    app.rb_compose_bottom.pack(padx=5, pady=5, anchor=W, side=LEFT)
    app.rb_compose_right.pack(padx=5, pady=5, anchor=W, side=LEFT)
    app.cb_compose_autoresize.pack(padx=5, pady=5, anchor=W, side=LEFT)
    app.b_compose_run.pack(padx=5, pady=5, anchor=W, side=LEFT)

    app.frame_compose_main.grid(row=1, padx=5, pady=5, sticky=W)

    # ## Autoresize
    app.frame_compose_autoresize = ttk.Frame(app.frame_compose)

    app.b_compose_color = ttk.Button(
        app.frame_compose_autoresize,
        text=_("Color"),
        bootstyle="outline",
        command=color_choose_compose,
    )
    app.l_compose_color = responsive.ColorSwatch(app.frame_compose_autoresize, width=3)
    app.rb_compose_N = ttk.Radiobutton(
        app.frame_compose_autoresize, text=_("Top"), variable=app.img_compose_gravity, value="N"
    )
    app.rb_compose_W = ttk.Radiobutton(
        app.frame_compose_autoresize, text=_("Left"), variable=app.img_compose_gravity, value="W"
    )
    app.rb_compose_C = ttk.Radiobutton(
        app.frame_compose_autoresize, text=_("Center"), variable=app.img_compose_gravity, value="C"
    )
    app.rb_compose_E = ttk.Radiobutton(
        app.frame_compose_autoresize, text=_("Right"), variable=app.img_compose_gravity, value="E"
    )
    app.rb_compose_S = ttk.Radiobutton(
        app.frame_compose_autoresize, text=_("Bottom"), variable=app.img_compose_gravity, value="S"
    )

    app.b_compose_color.grid(padx=5, pady=5, row=1, column=1)
    app.l_compose_color.grid(padx=5, pady=5, row=1, column=2)
    app.rb_compose_N.grid(padx=5, pady=5, row=1, column=3)
    app.rb_compose_W.grid(padx=5, pady=5, row=1, column=3)
    app.rb_compose_C.grid(padx=5, pady=5, row=1, column=4)
    app.rb_compose_E.grid(padx=5, pady=5, row=1, column=5)
    app.rb_compose_S.grid(padx=5, pady=5, row=1, column=5)

    app.frame_compose_autoresize.grid(row=2, padx=5, pady=5, sticky=W)

    # ## Preview
    app.frame_compose_preview = ttk.Frame(app.frame_compose)
    app.frame_compose_preview.grid(row=3, padx=5, pady=5, sticky=W)

    app.b_compose_preview_run = ttk.Button(
        app.frame_compose_preview,
        text=_("Preview"),
        bootstyle="secondary",
        command=compose_preview_button,
    )
    app.l_compose_preview = ttk.Label(app.frame_compose_preview)
    app.co_compose_preview_selector = ttk.Combobox(
        app.frame_compose_preview, width=4, bootstyle="secondary", values=app.preview_size_list
    )
    app.co_compose_preview_selector.configure(state="readonly")
    app.pi_compose_preview = PhotoImage()
    app.pc_compose_preview = responsive.PreviewCanvas(app.frame_compose_preview)
    app.c_compose_preview_pi = app.pc_compose_preview.canvas
    app.pc_compose_preview.configure(width=360, height=260)
    app.pc_compose_preview.pack(side=BOTTOM, anchor=W, fill=BOTH, expand=1)
    app.b_compose_preview_run.pack(side=LEFT, padx=5, pady=5)
    app.l_compose_preview.pack(side=LEFT, padx=5, pady=5)
    app.co_compose_preview_selector.pack(side=LEFT, padx=5, pady=1)

    ###########################
    # Auto-orient (one-click, no parameters)
    ###########################
    app.frame_autoorient = ttk.Labelframe(app.frame_active_tools, text=_("EXIF auto-orient"))
    app.b_autoorient_run = ttk.Button(
        app.frame_autoorient, text=_("Apply orientation"), command=convert_autoorient_button
    )
    app.b_autoorient_run.pack(padx=5, pady=5, anchor=W)

    ###########################
    # Enhance (sharpen / blur / saturation / gamma / brightness)
    ###########################
    app.frame_enhance = ttk.Labelframe(app.frame_active_tools, text=_("Enhance"))
    app.co_enhance_mode = ttk.Combobox(
        app.frame_enhance,
        width=10,
        textvariable=app.var_enhance_mode,
        values=app.enhance_modes,
        state="readonly",
    )
    app.co_enhance_mode.current(0)
    app.l_enhance_v1 = ttk.Label(app.frame_enhance, text=_("Value 1"))
    app.e_enhance_v1 = ttk.Entry(
        app.frame_enhance, width=5, textvariable=app.var_enhance_v1, validate="key", validatecommand=(app.validationfloat, "%S")
    )
    app.l_enhance_v2 = ttk.Label(app.frame_enhance, text=_("Value 2"))
    app.e_enhance_v2 = ttk.Entry(
        app.frame_enhance, width=5, textvariable=app.var_enhance_v2, validate="key", validatecommand=(app.validationfloat, "%S")
    )
    app.b_enhance_run = ttk.Button(app.frame_enhance, text=_("Execute"), command=convert_enhance_button)

    app.co_enhance_mode.grid(row=1, column=1, padx=5, pady=(5, 2), sticky=W)
    app.b_enhance_run.grid(row=1, column=2, padx=5, pady=(5, 2), sticky=E)
    app.l_enhance_v1.grid(row=2, column=1, padx=5, pady=(0, 5), sticky=W)
    app.e_enhance_v1.grid(row=2, column=2, padx=5, pady=(0, 5), sticky=W)
    app.l_enhance_v2.grid(row=2, column=3, padx=5, pady=(0, 5), sticky=W)
    app.e_enhance_v2.grid(row=2, column=4, padx=5, pady=(0, 5), sticky=W)

    ###########################
    # Keep EXIF (card for the palette toggle; destination lives in the Export bar)
    ###########################
    app.frame_options = ttk.Labelframe(app.frame_active_tools, text=_("Keep EXIF"))
    app.l_exif_hint = ttk.Label(
        app.frame_options,
        text=_("EXIF metadata is copied from the source into the exported file."),
        wraplength=380,
        justify=LEFT,
    )
    app.l_exif_hint.grid(row=1, column=1, padx=5, pady=5, sticky=W)

    ###########################
    # GIF & Web quick actions (collapsible, always accessible)
    ###########################
    app.section_gif = responsive.CollapsibleSection(
        app.frame_sidebar, _("GIF & Web quick actions"), expanded=False
    )
    app.section_gif.pack(side=BOTTOM, fill=X, padx=5, pady=(0, 5))
    app.gif_scroll = ttk.Frame(app.section_gif.content)
    app.gif_scroll.pack(fill=X)

    app.frame_gif_actions = ttk.Labelframe(app.gif_scroll, text=_("Animated GIF - actions"))
    app.co_gif_action = ttk.Combobox(
        app.frame_gif_actions,
        width=24,
        textvariable=app.var_gif_action,
        state="readonly",
        values=list(GIF_LABEL_TO_ACTION),
    )
    app.co_gif_action.current(0)
    app.b_gif_action_run = ttk.Button(
        app.frame_gif_actions, text=_("Execute"), command=gif_action_button
    )
    app.l_gif_param1 = ttk.Label(app.frame_gif_actions)
    app.e_gif_param1 = ttk.Entry(
        app.frame_gif_actions, width=5, textvariable=app.var_gif_param1, validate="key", validatecommand=(app.validationint, "%S")
    )
    app.l_gif_param2 = ttk.Label(app.frame_gif_actions)
    app.e_gif_param2 = ttk.Entry(
        app.frame_gif_actions, width=5, textvariable=app.var_gif_param2, validate="key", validatecommand=(app.validation, "%S")
    )
    app.l_gif_info = ttk.Label(app.frame_gif_actions, text="", wraplength=360, justify=LEFT)

    app.co_gif_action.grid(row=1, column=1, columnspan=2, sticky=EW, padx=5, pady=5)
    app.b_gif_action_run.grid(row=1, column=3, sticky=E, padx=5, pady=5)
    app.l_gif_param1.grid(row=2, column=1, sticky=W, padx=5, pady=2)
    app.e_gif_param1.grid(row=2, column=2, sticky=W, padx=5, pady=2)
    app.l_gif_param2.grid(row=2, column=3, sticky=W, padx=5, pady=2)
    app.e_gif_param2.grid(row=2, column=4, sticky=W, padx=5, pady=2)
    app.l_gif_info.grid(row=3, column=1, columnspan=4, sticky=W, padx=5, pady=(0, 5))
    app.co_gif_action.bind("<<ComboboxSelected>>", update_gif_action_params)

    ###########################
    # Animated GIF - resize
    ###########################
    app.frame_gif_resize = ttk.Labelframe(app.gif_scroll, text=_("Animated GIF - resize"))
    app.co_gif_resize_mode = ttk.Combobox(
        app.frame_gif_resize,
        width=12,
        textvariable=app.var_gif_resize_mode,
        state="readonly",
        values=gif_tools.GIF_RESIZE_MODES,
    )
    app.co_gif_resize_mode.current(0)
    app.e_gif_geometry = ttk.Entry(
        app.frame_gif_resize, width=10, textvariable=app.var_gif_geometry
    )
    app.b_gif_resize_run = ttk.Button(
        app.frame_gif_resize, text=_("Execute"), command=gif_resize_button
    )
    app.co_gif_resize_mode.grid(row=1, column=1, padx=5, pady=5, sticky=W)
    app.e_gif_geometry.grid(row=1, column=2, padx=5, pady=5, sticky=W)
    app.b_gif_resize_run.grid(row=1, column=3, padx=5, pady=5, sticky=E)

    ###########################
    # Web export presets
    ###########################
    app.frame_web_export = ttk.Labelframe(app.gif_scroll, text=_("Web export presets"))
    app.co_web_preset = ttk.Combobox(
        app.frame_web_export,
        width=20,
        textvariable=app.var_web_preset,
        state="readonly",
        values=gif_tools.WEB_PRESETS,
    )
    app.co_web_preset.current(0)
    app.e_web_value = ttk.Entry(app.frame_web_export, width=10, textvariable=app.var_web_value)
    app.b_web_run = ttk.Button(app.frame_web_export, text=_("Execute"), command=web_preset_button)
    app.co_web_preset.grid(row=1, column=1, columnspan=2, padx=5, pady=5, sticky=W)
    app.e_web_value.grid(row=2, column=1, padx=5, pady=(0, 5), sticky=W)
    app.b_web_run.grid(row=2, column=2, padx=5, pady=(0, 5), sticky=E)

    if not shutil.which("magick.exe" if app.OS == "Windows" else "magick"):
        for _child in (
            app.b_gif_action_run, app.b_gif_resize_run, app.b_web_run,
            app.co_gif_action, app.co_gif_resize_mode, app.co_web_preset,
        ):
            _child.configure(state=DISABLED)
        app.l_gif_info.configure(text=_("ImageMagick CLI not found in PATH"))

    ############################
    # Declarative tool palette + active cards
    ############################
    TOOL_SPECS = (
        # (category, checkbutton name, label, variable, card frame)
        ("Geometry", "cb_crop", _("Crop"), app.img_crop_on, app.frame_crop),
        ("Geometry", "cb_autoorient", _("Auto-orient"), app.img_autoorient_on, app.frame_autoorient),
        ("Geometry", "cb_mirror", _("Mirror"), app.img_mirror_on, app.frame_mirror),
        ("Geometry", "cb_resize", _("Scale/Resize"), app.img_resize_on, app.frame_resize),
        ("Geometry", "cb_rotate", _("Rotate"), app.img_rotate_on, app.frame_rotate),
        ("Color", "cb_bw", _("Black&white"), app.img_bw_on, app.frame_bw),
        ("Color", "cb_contrast", _("Contrast"), app.img_contrast_on, app.frame_contrast),
        ("Color", "cb_normalize", _("Colors normalize"), app.img_normalize_on, app.frame_normalize),
        ("Color", "cb_enhance", _("Enhance"), app.img_enhance_on, app.frame_enhance),
        ("Color", "cb_vignette", _("Vignette"), app.img_vignette_on, app.frame_vignette),
        ("Overlays", "cb_text", _("Text"), app.img_text_on, app.frame_text),
        ("Overlays", "cb_border", _("Border"), app.img_border_on, app.frame_border),
        ("Overlays", "cb_logo", _("Logo"), app.img_logo_on, app.frame_logo),
        ("Overlays", "cb_compose", _("Compose"), app.img_compose_on, app.frame_compose),
        ("Custom", "cb_custom", _("Custom"), app.img_custom_on, app.frame_custom),
        ("Custom", "cb_exif", _("Keep EXIF"), app.img_exif_on, app.frame_options),
    )

    app.l_info_when_no_tool.grid(row=0, column=0, padx=5, pady=10, sticky=W)
    for _row, (_category, _cb_name, _label, _var, _frame) in enumerate(TOOL_SPECS, start=1):
        _cb = ttk.Checkbutton(
            app.PALETTE_FLOWS[_category], text=_label, variable=_var, bootstyle="info"
        )
        app.PALETTE_FLOWS[_category].add(_cb)
        setattr(app, _cb_name, _cb)
        _cb.configure(command=lambda v=_var: on_tool_toggled(v))
        _frame.grid(row=_row, column=0, sticky=(N, W, E), padx=5, pady=4)
        app.TOOL_CONTROLS.append((_var, _cb, _frame, _category))

    app.frame_gif_actions.pack(fill=X, padx=2, pady=2)
    app.frame_gif_resize.pack(fill=X, padx=2, pady=2)
    app.frame_web_export.pack(fill=X, padx=2, pady=2)
    update_gif_action_params()

