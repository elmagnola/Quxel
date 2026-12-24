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

Tool palette state, active cards and the details dock.
"""

import os
from tkinter import TclError
import common
import responsive
from state import app, _
from preview import preview_new_refresh, preview_orig, schedule_live_preview
from ui_utils import log_activity


# Populated after the tool widgets are constructed: (var, checkbutton, frame, tab_index)
app.TOOL_CONTROLS = []

def change_ttk_theme(event=None):
    """Press F2 to change ttkbootstrap theme"""
    app.root.toggle_theme()
    responsive.sync_window_background(app.root, app.style)
    log_activity("Theme toggled")
    app.root.after_idle(responsive.refresh_swatches)
    app.root.after_idle(preview_orig)
    app.root.after_idle(preview_new_refresh, None)

def on_tool_toggled(var):
    """Enforce compose exclusivity and refresh the active-card list."""
    if var.get():
        if var is app.img_compose_on:
            for other_var, _, _, _ in app.TOOL_CONTROLS:
                if other_var is not app.img_compose_on:
                    other_var.set(0)
        elif app.img_compose_on.get():
            app.img_compose_on.set(0)
    tools_set(0)
    if var is app.img_crop_on or var is app.img_text_on:
        preview_orig()
    label = next((cb.cget("text") for v, cb, _f, _c in app.TOOL_CONTROLS if v is var), "tool")
    log_activity("%s %s" % (label, "enabled" if var.get() else "disabled"))

def on_tool_filter_changed(event=None):
    """Filter the palette checkbuttons by substring (case-insensitive)."""
    query = app.e_tool_filter.get().strip().lower()
    if query in ("filter tools...", ""):
        query = ""
    for flow in app.PALETTE_FLOWS.values():
        flow.filter_visible(lambda widget: query in widget.cget("text").lower())

def tools_set(preview_on):
    """Show only the enabled tool cards in the active-tools area."""
    from preview import schedule_live_preview  # deferred: preview uses tool_panel state
    any_tool = False
    active_names = []
    for var, cb, frame, _category in app.TOOL_CONTROLS:
        enabled = bool(var.get())
        if enabled:
            any_tool = True
            active_names.append(cb.cget("text"))
            frame.grid()
        else:
            frame.grid_remove()
    if any_tool:
        app.l_info_when_no_tool.grid_remove()
    else:
        app.l_info_when_no_tool.grid()
    update_details(active_names)
    schedule_live_preview()
    if preview_on:
        preview_orig()

def tool_summary():
    """Human-readable summary of enabled tool parameters for the details dock."""
    lines = []
    if app.img_crop_on.get():
        from pipeline import convert_crop_entries  # deferred: pipeline uses tool_panel helpers
        mode = int(app.img_crop.get() or 1)
        rect = common.resolve_crop_rect(
            mode,
            convert_crop_entries(),
            (app.file_in_width.get(), app.file_in_height.get()),
            app.img_crop_gravity.get(),
        )
        if rect is None:
            lines.append("Crop (%s): no valid rectangle" % mode)
        elif mode == 1:
            lines.append("Crop (corners): %d,%d -> %d,%d" % rect)
        elif mode == 2:
            lines.append("Crop (origin+size): %d,%d %dx%d" % (
                rect[0], rect[1], rect[2] - rect[0], rect[3] - rect[1]
            ))
        else:
            lines.append("Crop (%s+offset): %d,%d %dx%d" % (
                app.img_crop_gravity.get() or "C", rect[0], rect[1],
                rect[2] - rect[0], rect[3] - rect[1],
            ))
    if app.img_autoorient_on.get():
        lines.append("Auto-orient: apply EXIF orientation")
    if app.img_mirror_on.get():
        lines.append("Mirror: flip=%s flop=%s" % (app.img_mirror_flip.get(), app.img_mirror_flop.get()))
    if app.img_resize_on.get():
        lines.append(
            "Resize (%s): %sx%s / %s%%"
            % (app.img_resize.get(), app.e1_resize_x.get(), app.e1_resize_y.get(), app.e2_resize.get())
        )
    if app.img_rotate_on.get():
        lines.append("Rotate: %s deg" % (app.img_rotate.get() or app.e_rotate_own.get() or "0"))
    if app.img_bw_on.get() == 3:
        lines.append("Threshold: %s%%" % app.e_threshold.get())
    elif app.img_bw_on.get():
        lines.append("Black-white/Sepia: mode=%s (%s%%)" % (app.img_bw.get(), app.e_bw_sepia.get()))
    if app.img_contrast_on.get():
        lines.append("Contrast: %s (%s, %s)" % (app.co_contrast_selection.get(), app.e1_contrast.get(), app.e2_contrast.get()))
    if app.img_normalize_on.get():
        lines.append("Normalize: %s (%s)" % (app.img_normalize.get(), app.co_normalize_channel.get()))
    if app.img_enhance_on.get():
        lines.append("Enhance: %s (%s, %s)" % (app.var_enhance_mode.get(), app.var_enhance_v1.get(), app.var_enhance_v2.get()))
    if app.img_vignette_on.get():
        lines.append("Vignette: r=%s sigma=%s dx=%s dy=%s" % (
            app.e_vignette_radius.get(), app.e_vignette_sigma.get(), app.e_vignette_dx.get(), app.e_vignette_dy.get()
        ))
    if app.img_text_on.get():
        lines.append("Text: '%s' (%s, size=%s)" % (app.e_text.get(), app.img_text_inout.get() and "outside" or "inside", app.e_text_size.get()))
    if app.img_border_on.get():
        lines.append("Border: WE=%s NS=%s" % (app.e_border_we.get(), app.e_border_ns.get()))
    if app.img_logo_on.get():
        lines.append("Logo: %s" % os.path.basename(app.file_logo_path.get()))
    if app.img_compose_on.get():
        lines.append("Compose: %s" % os.path.basename(app.img_compose_file.get()))
    if app.img_custom_on.get():
        lines.append("Custom: %s" % app.t_custom.get("1.0", "end-1c").replace("\n", " ")[:120])
    return "\n".join(lines) or _("No tool enabled")

def update_details(active_names=None):
    """Refresh the image-details dock and header badges."""
    from export_bar import export_directory, update_magick_command  # deferred: export_bar uses tool_panel helpers
    path = app.file_in_path.get()
    if path and os.path.isfile(path):
        app.l_file_path.configure(text=os.path.basename(path))
        app.l_file_dims.configure(
            text="%dx%d" % (app.file_in_width.get(), app.file_in_height.get())
        )
    else:
        app.l_file_path.configure(text=_("No image"))
        app.l_file_dims.configure(text="")
    try:
        if active_names is None:
            active_names = [
                cb.cget("text") for var, cb, _f, _c in app.TOOL_CONTROLS if var.get()
            ]
        app.l_detail_path.configure(text=path or "-")
        app.l_detail_size.configure(
            text="%dx%d" % (app.file_in_width.get(), app.file_in_height.get())
            if path else "-"
        )
        app.l_detail_bytes.configure(
            text=common.humansize(os.path.getsize(path)) if path and os.path.isfile(path) else "-"
        )
        app.l_detail_format.configure(
            text=(os.path.splitext(path)[1].lstrip(".").upper() or "-")
            if path else "-"
        )
        app.l_detail_tools.configure(text=", ".join(active_names) or _("None"))
        app.l_detail_subdir.configure(text=export_directory() or ".")
        app.l_detail_preview.configure(text=app.co_preview_selector_orig.get())
        app.l_detail_pipeline.configure(text=tool_summary())
    except (NameError, TclError):
        pass
    update_magick_command()

def crop_tool_hide_show():
    """Show only the widgets needed by the selected crop mode."""
    app.preview_orig_display["pending"] = None
    match app.img_crop.get():
        case 1:
            app.f_clickL_crop.grid()
            app.f_clickR_crop.grid()
            app.frame_crop_2.grid_remove()
            app.frame_crop_3.grid_remove()
            app.frame_crop_gravity.grid_remove()
        case 2:
            app.f_clickL_crop.grid_remove()
            app.f_clickR_crop.grid_remove()
            app.frame_crop_2.grid()
            app.frame_crop_3.grid_remove()
            app.frame_crop_gravity.grid_remove()
        case 3:
            app.f_clickL_crop.grid_remove()
            app.f_clickR_crop.grid_remove()
            app.frame_crop_2.grid_remove()
            app.frame_crop_3.grid()
            app.frame_crop_gravity.grid()
    preview_orig()
    schedule_live_preview()

def text_tool_hide_show():
    """hide not necessary things, or show if the are needed"""
    if app.img_text_inout.get():
        # Outside
        app.l_text_xy_x.grid_remove()
        app.l_text_xy_y.grid_remove()
        app.e_text_x.grid_remove()
        app.e_text_y.grid_remove()
        app.rb_text_NW.grid_remove()
        app.rb_text_N.grid_remove()
        app.rb_text_NE.grid_remove()
        app.rb_text_W.grid()
        app.rb_text_C.grid()
        app.rb_text_E.grid()
        app.rb_text_SW.grid_remove()
        app.rb_text_S.grid_remove()
        app.rb_text_SE.grid_remove()
        app.cb_text_gravity.grid_remove()
        app.cb_text_arrow.grid_remove()
        app.frame_text_rotate.grid_remove()
    else:
        # Inside
        app.l_text_xy_x.grid()
        app.l_text_xy_y.grid()
        app.e_text_x.grid()
        app.e_text_y.grid()
        app.cb_text_gravity.grid()
        app.cb_text_arrow.grid()
        if app.img_text_gravity_onoff.get():
            # Gravity on
            app.rb_text_NW.grid()
            app.rb_text_N.grid()
            app.rb_text_NE.grid()
            app.rb_text_W.grid()
            app.rb_text_C.grid()
            app.rb_text_E.grid()
            app.rb_text_SW.grid()
            app.rb_text_S.grid()
            app.rb_text_SE.grid()
            app.l_text_xy_x.configure(text=_("dx"))
            app.l_text_xy_y.configure(text=_("dy"))
        else:
            # Gravity off
            app.rb_text_NW.grid_remove()
            app.rb_text_N.grid_remove()
            app.rb_text_NE.grid_remove()
            app.rb_text_W.grid_remove()
            app.rb_text_C.grid_remove()
            app.rb_text_E.grid_remove()
            app.rb_text_SW.grid_remove()
            app.rb_text_S.grid_remove()
            app.rb_text_SE.grid_remove()
            app.l_text_xy_x.configure(text=_("x"))
            app.l_text_xy_y.configure(text=_("y"))
        app.frame_text_rotate.grid()
