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

Preview stage, details dock, bindings, drag and drop and tooltips.
"""

import logging
import ttkbootstrap as ttk
from tkinter import PhotoImage
from ttkbootstrap.constants import BOTH, DISABLED, E, EW, HORIZONTAL, LEFT, N, RIGHT, S, TOP, W, X
import dnd
import gui_bindings
import gui_tooltips
import preview_anim
import responsive
from state import app, _
from files import on_drop_enter, on_drop_leave, on_files_dropped, open_file_first, open_file_last, open_file_next, open_file_prev
from pipeline import font_selected
from preview import live_preview_toggled, mouse_crop_motion, mouse_crop_nw, mouse_crop_press, mouse_crop_release, mouse_crop_se, on_preview_canvas_configure, on_sidebar_edit, preview_compose_refresh, preview_new_button, preview_new_refresh, preview_orig, preview_orig_button, preview_orig_refresh, refresh_after_edit
from settings import close_program, help_info
from tool_panel import change_ttk_theme


GIF_JPG_REFERENCE = """GIF & JPG ImageMagick quick reference
=====================================
Animated GIF (always -coalesce first, re-pack with -layers Optimize):
  Trim side blank margins, full height:
    bg=$(magick in.gif[0] -format '%[pixel:u.p{0,0}]' info:)
    magick in.gif -coalesce -background "$bg" -define trim:edges=east,west \\
      -trim -layers TrimBounds -coalesce -layers Optimize out.gif
  Mirror L/R:   magick in.gif -coalesce -flop -layers Optimize out.gif
  Flip U/D:     magick in.gif -coalesce -flip -layers Optimize out.gif
  Speed/loop:   -set delay 5 -loop 0        (delay in 1/100 s)
  Reverse:      -coalesce -reverse -loop 0 -layers Optimize
  Ping-pong:    -coalesce -duplicate 1,-2-1 -loop 0 -layers OptimizePlus
  Shrink:       -fuzz 5% -colors 64 -layers Optimize
  Split frames: magick in.gif -coalesce frame_%03d.png
  Rebuild GIF:  magick -delay 8 -loop 0 frame_*.png -layers Optimize out.gif

Resizing / cropping:
  -resize 800x600>       shrink only, keep aspect
  -sample 200%           nearest-neighbor (pixel art)
  -resize 800x600^ -gravity center -extent 800x600   cover / center-crop

JPG / WebP / metadata:
  -auto-orient -strip -define jpeg:extent=300KB   web-ready JPG
  -quality 85 -sampling-factor 4:2:0 -interlace Plane   progressive JPG
  -strip -define webp:lossless=true               lossless WebP
  -fuzz 5% -transparent white                     knockout to alpha
  -modulate 110,120,100                           brightness,saturation,hue

Inspect: magick identify -format '%w x %h | %[colors] colors | %Tcs\n' in.gif
"""


def build_stage():
    """Build preview panes, docks, bindings, drag and drop and tooltips."""
    #####################################################
    # Main stage: top-aligned Original | Result previews + details dock
    #####################################################
    app.frame_stage = ttk.Frame()
    app.main_paned.add(app.frame_stage)
    app.main_paned.pane(0, weight=0)
    app.main_paned.pane(1, weight=1)

    app.preview_paned = ttk.Panedwindow(app.frame_stage, orient=HORIZONTAL, bootstyle="default")
    app.preview_paned.pack(side=TOP, fill=BOTH, expand=0, padx=5, pady=(5, 0))

    ############################
    # Original preview
    ############################
    app.frame_second_col = ttk.Frame()
    app.frame_second_col.columnconfigure(0, weight=1)
    app.frame_second_col.rowconfigure(0, weight=1)
    app.preview_paned.add(app.frame_second_col)

    app.frame_preview_orig = ttk.Labelframe(app.frame_second_col, text=_("Original"))
    app.frame_preview_orig.grid(row=0, column=0, sticky=(N, W, E, S), padx=3, pady=3)
    app.frame_preview_orig.columnconfigure(0, weight=1)
    app.frame_preview_orig.rowconfigure(1, weight=1)

    app.frame_preview_orig_header = ttk.Frame(app.frame_preview_orig)
    app.b_preview_orig_run = ttk.Button(
        app.frame_preview_orig_header, text=_("View"), bootstyle="secondary", command=preview_orig_button
    )
    app.l_preview_orig = ttk.Label(app.frame_preview_orig_header)
    app.co_preview_selector_orig = ttk.Combobox(
        app.frame_preview_orig_header, width=5, bootstyle="secondary", values=app.preview_size_list
    )
    app.co_preview_selector_orig.configure(state="readonly")
    app.co_preview_selector_orig.current(0)
    app.pi_preview_orig = PhotoImage()
    app.pc_preview_orig = responsive.PreviewCanvas(app.frame_preview_orig)
    app.c_preview_orig_pi = app.pc_preview_orig.canvas

    app.frame_preview_orig_header.grid(row=0, column=0, sticky=EW, padx=5, pady=3)
    app.b_preview_orig_run.pack(side=LEFT, padx=(0, 5))
    app.l_preview_orig.pack(side=LEFT, fill=X, expand=1)
    app.co_preview_selector_orig.pack(side=RIGHT)
    app.pc_preview_orig.grid(row=1, column=0, sticky=(N, W, E, S), padx=5, pady=(0, 5))
    app.c_preview_orig_pi.bind(
        "<Configure>", lambda e: on_preview_canvas_configure(e, "orig", preview_orig)
    )

    ############################
    # Result preview
    ############################
    app.frame_third_col = ttk.Frame()
    app.frame_third_col.columnconfigure(0, weight=1)
    app.frame_third_col.rowconfigure(0, weight=1)
    app.preview_paned.add(app.frame_third_col)

    app.frame_preview_new = ttk.Labelframe(app.frame_third_col, text=_("Result"))
    app.frame_preview_new.grid(row=0, column=0, sticky=(N, W, E, S), padx=3, pady=3)
    app.frame_preview_new.columnconfigure(0, weight=1)
    app.frame_preview_new.rowconfigure(1, weight=1)

    app.frame_preview_new_header = ttk.Frame(app.frame_preview_new)
    app.b_preview_new_run = ttk.Button(
        app.frame_preview_new_header, text=_("View"), bootstyle="secondary", command=preview_new_button
    )
    app.l_preview_new = ttk.Label(app.frame_preview_new_header)
    app.co_preview_selector_new = ttk.Combobox(
        app.frame_preview_new_header, width=5, bootstyle="secondary", values=app.preview_size_list
    )
    app.co_preview_selector_new.configure(state="readonly")
    app.co_preview_selector_new.current(0)
    app.cb_live_preview = ttk.Checkbutton(
        app.frame_preview_new_header,
        text=_("Live"),
        variable=app.live_preview,
        onvalue=1,
        offvalue=0,
        bootstyle="info-round-toggle",
        command=live_preview_toggled,
    )
    app.pi_preview_new = PhotoImage()
    app.pc_preview_new = responsive.PreviewCanvas(app.frame_preview_new)
    app.c_preview_new_pi = app.pc_preview_new.canvas

    app.frame_preview_new_header.grid(row=0, column=0, sticky=EW, padx=5, pady=3)
    app.b_preview_new_run.pack(side=LEFT, padx=(0, 5))
    app.l_preview_new.pack(side=LEFT, fill=X, expand=1)
    app.co_preview_selector_new.pack(side=RIGHT)
    app.cb_live_preview.pack(side=RIGHT, padx=(0, 6))
    app.pc_preview_new.grid(row=1, column=0, sticky=(N, W, E, S), padx=5, pady=(0, 5))
    app.c_preview_new_pi.bind(
        "<Configure>", lambda e: on_preview_canvas_configure(e, "new", preview_new_refresh)
    )
    for _pane in (0, 1):
        app.preview_paned.pane(_pane, weight=1)

    # Looping previews for animated files, one timer per pane.
    app.preview_players["orig"] = preview_anim.GifPlayer(app.pc_preview_orig, "orig")
    app.preview_players["new"] = preview_anim.GifPlayer(app.pc_preview_new, "new")

    ############################
    # Details dock (uses the leftover vertical space productively)
    ############################
    app.stage_details = ttk.Notebook(app.frame_stage, bootstyle="default")
    app.stage_details.pack(side=TOP, fill=BOTH, expand=1, padx=5, pady=5)

    app.frame_details = ttk.ScrolledFrame(app.stage_details, autohide=True)
    app.frame_details.columnconfigure(2, weight=1)
    app.frame_details.columnconfigure(4, weight=2)
    for _r, (_key, _label) in enumerate(
        (
            ("l_detail_path", _("Source")),
            ("l_detail_size", _("Dimensions")),
            ("l_detail_bytes", _("File size")),
            ("l_detail_format", _("Format / mode")),
            ("l_detail_tools", _("Active tools")),
            ("l_detail_output", _("Last output")),
            ("l_detail_subdir", _("Export folder")),
            ("l_detail_preview", _("Preview size")),
        ), start=1
    ):
        ttk.Label(app.frame_details, text=_label, bootstyle="secondary", width=14, anchor=W).grid(
            row=_r, column=1, sticky=W, padx=8, pady=2
        )
        setattr(app, _key, ttk.Label(app.frame_details, text="-", wraplength=520, justify=LEFT, anchor=W))
        getattr(app, _key).grid(row=_r, column=2, sticky=EW, padx=4, pady=2)
    ttk.Label(app.frame_details, text=_("Pipeline preview"), bootstyle="secondary").grid(
        row=1, column=4, sticky=W, padx=12, pady=3
    )
    app.l_detail_pipeline = ttk.Label(
        app.frame_details, text="", wraplength=440, justify=LEFT, anchor=W
    )
    app.l_detail_pipeline.grid(row=2, column=4, rowspan=7, sticky=(N, W, E), padx=12, pady=3)
    app.stage_details.add(app.frame_details.container, text=_("Details"))

    app.frame_activity = ttk.Frame(app.stage_details)
    app.t_activity = ttk.ScrolledText(app.frame_activity, height=6, state=DISABLED, wrap="word")
    app.t_activity.pack(fill=BOTH, expand=1, padx=5, pady=5)
    app.stage_details.add(app.frame_activity, text=_("Activity"))

    app.frame_reference = ttk.Frame(app.stage_details)
    app.t_reference = ttk.ScrolledText(app.frame_reference, height=6, state=DISABLED, wrap="word")
    app.t_reference.insert("1.0", GIF_JPG_REFERENCE)
    app.t_reference.configure(state=DISABLED)
    app.t_reference.pack(fill=BOTH, expand=1, padx=5, pady=5)
    app.stage_details.add(app.frame_reference, text=_("IM flags"))

    app.frame_command = ttk.Frame(app.stage_details)
    app.t_command = ttk.ScrolledText(app.frame_command, height=6, state=DISABLED, wrap="word")
    app.t_command.pack(fill=BOTH, expand=1, padx=5, pady=5)
    app.stage_details.add(app.frame_command, text=_("Command"))

    ###############################################################################
    # bind
    ###############################################################################
    # binding commands to widgets
    app.root_actions = {
        "help_info": help_info,
        "change_theme": change_ttk_theme,
        "open_file_prev_key": open_file_prev,
        "open_file_next_key": open_file_next,
        "open_file_first_key": open_file_first,
        "open_file_last_key": open_file_last,
        "close_program": close_program,
    }
    app.panel_widgets = {
        "c_preview_orig_pi": app.c_preview_orig_pi,
        "c_preview_new_pi": app.c_preview_new_pi,
        "co_preview_selector_orig": app.co_preview_selector_orig,
        "co_preview_selector_new": app.co_preview_selector_new,
        "co_compose_preview_selector": app.co_compose_preview_selector,
        "co_text_font": app.co_text_font,
    }
    app.widget_actions = {
        "mouse_crop_press": mouse_crop_press,
        "mouse_crop_motion": mouse_crop_motion,
        "mouse_crop_release": mouse_crop_release,
        "mouse_crop_nw": mouse_crop_nw,
        "mouse_crop_se": mouse_crop_se,
        "preview_new_button": preview_new_button,
        "preview_orig_refresh": preview_orig_refresh,
        "preview_new_refresh": preview_new_refresh,
        "preview_compose_refresh": preview_compose_refresh,
        "font_selected": font_selected,
    }

    gui_bindings.setup_root_bindings(app.root, app.root_actions)
    gui_bindings.setup_widget_bindings(app.panel_widgets, app.widget_actions, app.OS)

    ###############################################################################
    # drag and drop: any dropped image lands in the workspace
    ###############################################################################
    if dnd.DND_AVAILABLE:
        # tkdnd accepts drops per widget, so every widget in the window has to be
        # registered - otherwise a drop over a child (label, entry, canvas, card)
        # is refused before any handler runs.
        dnd.register_drop_tree(app.root, on_files_dropped, on_drop_enter, on_drop_leave)
    else:
        logging.warning("tkinterdnd2 unavailable - drag and drop disabled: %s", dnd.DND_PROBLEM)

    ###############################################################################
    # live preview: re-render the Result pane while tool parameters are edited
    ###############################################################################
    app.root.bind_all("<KeyRelease>", on_sidebar_edit, add="+")
    app.root.bind_all("<ButtonRelease-1>", on_sidebar_edit, add="+")
    app.root.bind_all("<<ComboboxSelected>>", on_sidebar_edit, add="+")

    ###############################################################################
    # toolTips
    ###############################################################################
    app.widgets = {
        "b_file_select": app.b_file_select,
        "b_file_select_screenshot": app.b_file_select_screenshot,
        "b_file_select_first": app.b_file_select_first,
        "b_file_select_prev": app.b_file_select_prev,
        "b_file_select_next": app.b_file_select_next,
        "b_file_select_last": app.b_file_select_last,
        "rb_apply_dir": app.rb_apply_dir,
        "rb_apply_file": app.rb_apply_file,
        "co_apply_type": app.co_apply_type,
        "b_apply_run": app.b_apply_run,
        "b_last_save": app.b_last_save,
        "b_last_read": app.b_last_read,
        "cb_resize": app.cb_resize,
        "cb_crop": app.cb_crop,
        "cb_text": app.cb_text,
        "cb_rotate": app.cb_rotate,
        "cb_border": app.cb_border,
        "cb_bw": app.cb_bw,
        "cb_contrast": app.cb_contrast,
        "cb_normalize": app.cb_normalize,
        "cb_mirror": app.cb_mirror,
        "cb_vignette": app.cb_vignette,
        "cb_logo": app.cb_logo,
        "cb_custom": app.cb_custom,
        "cb_exif": app.cb_exif,
        "cb_autoorient": app.cb_autoorient,
        "cb_enhance": app.cb_enhance,
        "co_enhance_mode": app.co_enhance_mode,
        "e_enhance_v1": app.e_enhance_v1,
        "e_enhance_v2": app.e_enhance_v2,
        "b_enhance_run": app.b_enhance_run,
        "b_autoorient_run": app.b_autoorient_run,
        "rb3_bw": app.rb3_bw,
        "e_threshold": app.e_threshold,
        "co_custom_snippet": app.co_custom_snippet,
        "b_custom_insert": app.b_custom_insert,
        "cb_export_same": app.cb_export_same,
        "e_export_dir": app.e_export_dir,
        "b_export_dir_browse": app.b_export_dir_browse,
        "e_export_name": app.e_export_name,
        "b_export_open": app.b_export_open,
        "b_export_cli": app.b_export_cli,
        "co_gif_action": app.co_gif_action,
        "e_gif_param1": app.e_gif_param1,
        "e_gif_param2": app.e_gif_param2,
        "co_gif_resize_mode": app.co_gif_resize_mode,
        "e_gif_geometry": app.e_gif_geometry,
        "co_web_preset": app.co_web_preset,
        "e_web_value": app.e_web_value,
        "b_preview_orig_run": app.b_preview_orig_run,
        "co_preview_selector_orig": app.co_preview_selector_orig,
        "b_preview_new_run": app.b_preview_new_run,
        "cb_live_preview": app.cb_live_preview,
        "co_preview_selector_new": app.co_preview_selector_new,
        "b_resize_run": app.b_resize_run,
        "rb1_crop": app.rb1_crop,
        "rb2_crop": app.rb2_crop,
        "rb3_crop": app.rb3_crop,
        "e1_crop_1": app.e1_crop_1,
        "e2_crop_1": app.e2_crop_1,
        "e3_crop_1": app.e3_crop_1,
        "e4_crop_1": app.e4_crop_1,
        "e1_crop_2": app.e1_crop_2,
        "e2_crop_2": app.e2_crop_2,
        "e3_crop_2": app.e3_crop_2,
        "e4_crop_2": app.e4_crop_2,
        "e1_crop_3": app.e1_crop_3,
        "e2_crop_3": app.e2_crop_3,
        "e3_crop_3": app.e3_crop_3,
        "e4_crop_3": app.e4_crop_3,
        "b_crop_read": app.b_crop_read,
        "b_crop_show": app.b_crop_show,
        "frame_crop_gravity": app.frame_crop_gravity,
        "b_crop_run": app.b_crop_run,
        "e_text": app.e_text,
        "e_text_size": app.e_text_size,
        "e_text_angle": app.e_text_angle,
        "co_text_font": app.co_text_font,
        "rb_text_in": app.rb_text_in,
        "rb_text_out": app.rb_text_out,
        "cb_text_gravity": app.cb_text_gravity,
        "frame_text_gravity": app.frame_text_gravity,
        "cb_text_box": app.cb_text_box,
        "cb_text_arrow": app.cb_text_arrow,
        "e_text_x": app.e_text_x,
        "e_text_y": app.e_text_y,
        "l_text_color": app.l_text_color,
        "b_text_color": app.b_text_color,
        "b_text_box_color": app.b_text_box_color,
        "b_text_run": app.b_text_run,
        "rb_rotate_own": app.rb_rotate_own,
        "e_rotate_own": app.e_rotate_own,
        "l_rotate_color": app.l_rotate_color,
        "b_rotate_color": app.b_rotate_color,
        "b_rotate_run": app.b_rotate_run,
        "e1_resize_x": app.e1_resize_x,
        "e1_resize_y": app.e1_resize_y,
        "e2_resize": app.e2_resize,
        "e_border_ns": app.e_border_ns,
        "e_border_we": app.e_border_we,
        "l_border_color": app.l_border_color,
        "b_border_color": app.b_border_color,
        "b_border_run": app.b_border_run,
        "rb1_bw": app.rb1_bw,
        "rb2_bw": app.rb2_bw,
        "e_bw_sepia": app.e_bw_sepia,
        "b_bw_run": app.b_bw_run,
        "e1_contrast": app.e1_contrast,
        "e2_contrast": app.e2_contrast,
        "rb1_contrast": app.rb1_contrast,
        "rb2_contrast": app.rb2_contrast,
        "co_contrast_selection": app.co_contrast_selection,
        "b_contrast_run": app.b_contrast_run,
        "rb1_normalize": app.rb1_normalize,
        "co_normalize_channel": app.co_normalize_channel,
        "rb2_normalize": app.rb2_normalize,
        "b_normalize_run": app.b_normalize_run,
        "cb_mirror_flip": app.cb_mirror_flip,
        "cb_mirror_flop": app.cb_mirror_flop,
        "b_mirror_run": app.b_mirror_run,
        "e_vignette_radius": app.e_vignette_radius,
        "e_vignette_sigma": app.e_vignette_sigma,
        "e_vignette_dx": app.e_vignette_dx,
        "e_vignette_dy": app.e_vignette_dy,
        "l_vignette_color": app.l_vignette_color,
        "b_vignette_color": app.b_vignette_color,
        "b_vignette_run": app.b_vignette_run,
        "b_logo_select": app.b_logo_select,
        "e_logo_width": app.e_logo_width,
        "e_logo_height": app.e_logo_height,
        "e_logo_dx": app.e_logo_dx,
        "e_logo_dy": app.e_logo_dy,
        "frame_logo_gravity": app.frame_logo_gravity,
        "b_logo_run": app.b_logo_run,
        "b_compose_select": app.b_compose_select,
        "rb_compose_bottom": app.rb_compose_bottom,
        "rb_compose_right": app.rb_compose_right,
        "cb_compose_autoresize": app.cb_compose_autoresize,
        "l_compose_color": app.l_compose_color,
        "b_compose_color": app.b_compose_color,
        "rb_compose_N": app.rb_compose_N,
        "rb_compose_W": app.rb_compose_W,
        "rb_compose_C": app.rb_compose_C,
        "rb_compose_E": app.rb_compose_E,
        "rb_compose_S": app.rb_compose_S,
        "b_compose_run": app.b_compose_run,
    }
    gui_tooltips.init_tooltips(app.widgets)
    wheel_entries = gui_bindings.classify_numeric_entries(
        app.widgets, app.validation, app.validationint, app.validationfloat
    )
    wheel_ids = {id(entry[0]) for entry in wheel_entries}
    for contrast_entry in (app.e1_contrast, app.e2_contrast):
        if id(contrast_entry) not in wheel_ids:
            wheel_entries.append((contrast_entry, False, True))
    gui_bindings.setup_numeric_wheel(wheel_entries, refresh_after_edit)
