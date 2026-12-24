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

Original, result, logo and compose preview rendering, plus live preview.
"""

import logging
import os
import tempfile
from tkinter import TclError
from ttkbootstrap.constants import NORMAL
import common
import convert_common
import dnd
import gui
import responsive
from state import app, _
from export_bar import path_to_file_out
from pipeline import write_result
from ui_utils import schedule_preview_refresh, widget_is_inside


# Display geometry of previews, used for crop clicks and adaptive height.
app.preview_orig_display = {
    "size": (0, 0),
    "image": (0, 0),
    "origin": (0, 4),
    "drag": None,
    "pending": None,
}
app.preview_new_display = {"size": (0, 0), "file": ""}
app._preview_after = {}
# Looping players for animated results, keyed by "orig" / "new".
app.preview_players = {}

# Fingerprint of the inputs the pipeline reads, so a live preview only runs
# when something that can change pixels actually changed.
app._live_signature = None

def stop_preview_player(key):
    """Halt a looping preview and release its decoded frames."""
    player = app.preview_players.get(key)
    if player is not None:
        player.stop()

def preview_max_size(selector, preview_widget, image_w, image_h):
    """Resolve preview selector into a longest-side limit (None = 1:1)."""
    if selector == "1:1":
        return None
    if selector == "fit":
        avail_w = preview_widget.canvas.winfo_width()
        avail_h = preview_widget.canvas.winfo_height()
        if avail_w <= 1 or avail_h <= 1:
            return 450
        return responsive.fit_preview_size(image_w, image_h, avail_w, avail_h)
    try:
        return int(selector)
    except (TypeError, ValueError):
        return 450

def preview_orig_clear():
    """clear every preview if doesn't choose file"""
    logging.debug("clear preview")
    stop_preview_player("orig")
    app.c_preview_orig_pi.delete("all")
    app.preview_orig_display["size"] = (0, 0)
    app.preview_orig_display["image"] = (0, 0)
    app.preview_orig_display["origin"] = (0, 4)
    app.preview_orig_display["drag"] = None
    app.preview_orig_display["pending"] = None
    # if no original, new preview should be clear too
    preview_new_clear()

def preview_compose_clear():
    """clear preview compose if doesn't choose file"""
    logging.debug("clear preview")
    app.c_compose_preview_pi.delete("all")
    app.l_compose_preview.configure(text="")

def preview_new_clear():
    """clear every preview if doesn't choose file"""
    logging.debug("clear preview")
    stop_preview_player("new")
    app.c_preview_new_pi.delete("all")
    app.preview_new_display["size"] = (0, 0)
    app.preview_new_display["file"] = ""
    try:
        app.frame_preview_new.configure(text=_("Result"))
    except (NameError, TclError):
        pass

def preview_new_refresh(event=None):
    """Refresh the Result pane: live pipeline render, else the last export."""
    if app.live_preview.get() and enabled_tool_count():
        live_preview_refresh()
        return
    filename = path_to_file_out()
    if filename and os.path.isfile(filename):
        preview_new(filename)
    else:
        preview_new_clear()

def preview_new(file_out, live=False):
    """Show file_out in the Result pane; animated files loop in place.

    live=True marks an in-memory pipeline render (see live_preview_refresh):
    it must not claim to be an exported file and must not touch the clipboard.
    """
    if (
        app.co_preview_selector_new.get() in ("none", "")
        or not file_out
        or not os.path.isfile(file_out)
    ):
        preview_new_clear()
        return
    image_w, image_h = convert_common.get_image_size(file_out, app.PILLOW)
    max_size = preview_max_size(
        app.co_preview_selector_new.get(), app.pc_preview_new, image_w, image_h
    )
    center = app.co_preview_selector_new.get() == "fit"
    stop_preview_player("new")
    player = app.preview_players.get("new")
    if player is not None and player.play(file_out, max_size, center=center):
        pw, ph = player.size
        label = "%dx%d - %s - %s" % (
            image_w,
            image_h,
            common.humansize(os.path.getsize(file_out)),
            _("%d frames") % player.frame_count,
        )
    else:
        preview_picture = convert_common.preview(file_out, max_size, app.PILLOW)
        if not preview_picture["filename"]:
            preview_new_clear()
            return
        try:
            app.pi_preview_new.configure(file=preview_picture["filename"])
        except TclError as error_detail:
            logging.error("preview_new: %s", error_detail)
        pw = int(preview_picture["preview_width"])
        ph = int(preview_picture["preview_height"])
        app.pc_preview_new.set_content(app.pi_preview_new, pw, ph, center=center)
        label = (
            preview_picture["width"]
            + "x"
            + preview_picture["height"]
            + " - "
            + preview_picture["size"]
        )
    app.preview_new_display["size"] = (pw, ph)
    app.preview_new_display["file"] = file_out
    app.l_preview_new.configure(text=label)
    if live:
        try:
            app.frame_preview_new.configure(text="%s \u2013 %s" % (_("Result"), _("live preview")))
        except (NameError, TclError):
            pass
    else:
        app._live_signature = tool_signature()
        try:
            app.frame_preview_new.configure(text="%s \u2013 %s" % (_("Result"), os.path.basename(file_out)))
            app.l_detail_output.configure(
                text="%s (%dx%d)" % (os.path.basename(file_out), image_w, image_h)
            )
            app.l_export_result.configure(text=os.path.basename(file_out))
            app.b_export_open.configure(state=NORMAL)
        except (NameError, TclError):
            pass
    fit_preview_height()
    if not live:
        gui.copy_to_clipboard(file_out)

def tool_signature():
    """Current value of every parameter shown in the active tool cards."""
    values = [
        app.file_in_path.get(),
        app.co_apply_type.get(),
        app.file_logo_path.get(),
        app.img_compose_file.get(),
    ]
    # The palette checkbuttons live outside the cards, so their state has to be
    # part of the fingerprint as well.
    values += [bool(var.get()) for var, _cb, _frame, _category in app.TOOL_CONTROLS]
    for widget in dnd.walk_widgets(app.frame_active_tools):
        try:
            widget_class = widget.winfo_class()
        except Exception:
            continue
        try:
            if widget_class in ("TEntry", "Entry", "TCombobox", "Combobox"):
                values.append(widget.get())
                continue
            name = widget.cget("textvariable") or widget.cget("variable")
        except Exception:
            continue
        if name:
            try:
                values.append(str(widget.getvar(name)))
            except Exception:
                values.append("")
    return tuple(values)

def enabled_tool_count():
    """Number of enabled tools that change pixels (Keep EXIF alone does not)."""
    return sum(
        1
        for var, _cb, _frame, _category in app.TOOL_CONTROLS
        if var is not app.img_exif_on and var.get()
    )

def live_preview_path():
    """Scratch file the live preview is rendered to; never the export target."""
    folder = app.CACHE_DIR
    if not folder or not os.path.isdir(folder) or not os.access(folder, os.W_OK):
        folder = tempfile.gettempdir()
    return os.path.join(folder, "live-preview" + app.co_apply_type.get())

def live_preview_refresh(event=None):
    """Show the enabled tools applied to the source image, without exporting.

    The pipeline writes to a scratch file, so what the Result pane shows is
    exactly what an export would produce (same format, same tools).
    """
    if app.co_preview_selector_new.get() in ("none", ""):
        return
    source = app.file_in_path.get()
    if not source or not os.path.isfile(source):
        return
    if not app.live_preview.get() or not enabled_tool_count():
        app._live_signature = None
        preview_new_refresh()
        return
    signature = tool_signature()
    if signature == app._live_signature and app.preview_new_display.get("file"):
        return
    app._live_signature = signature
    target = live_preview_path()
    try:
        write_result(source, target, exif=0)
    except Exception as error_detail:
        logging.error("Live preview failed: %s", error_detail)
        app._live_signature = None
        try:
            app.l_preview_new.configure(text=_("Preview failed: %s") % error_detail)
        except (NameError, TclError):
            pass
        return
    preview_new(target, live=True)

def schedule_live_preview(delay=280):
    """Debounce live preview recomputation while parameters are being edited."""
    if not app.live_preview.get():
        return
    schedule_preview_refresh("live", live_preview_refresh, delay)

def refresh_after_edit(widget=None):
    """Re-render previews after a tool parameter widget changed."""
    if widget is not None and not widget_is_inside(widget, app.frame_sidebar.container):
        return
    if widget is not None and any(widget is entry for entry in _crop_entry_widgets()):
        app.preview_orig_display["pending"] = None
        schedule_preview_refresh("orig", preview_orig, 180)
    schedule_live_preview()


def on_sidebar_edit(event=None):
    """Re-render previews after a tool parameter changed."""
    refresh_after_edit(getattr(event, "widget", None))

def live_preview_toggled():
    """Enable/disable the live Result render."""
    app._live_signature = None
    preview_new_refresh()

def preview_orig_button():
    """original preview"""
    convert_common.display_image(app.file_in_path.get(), app.PILLOW)

def preview_new_button(event=None):
    """Open the picture the Result pane currently shows in a viewer."""
    try:
        filename = app.preview_new_display.get("file") or path_to_file_out()
        if os.path.isfile(filename):
            convert_common.display_image(filename, app.PILLOW)
    except:
        logging.warning("No result picture to preview")

def compose_preview_button():
    """preview picture for compose"""
    try:
        convert_common.display_image(app.img_compose_file.get(), app.PILLOW)
    except:
        logging.warning("No compose picture to preview")

_CROP_DRAG_PX = 3


def _crop_entry_widgets():
    """Every crop coordinate entry, for change detection."""
    return (
        app.e1_crop_1, app.e2_crop_1, app.e3_crop_1, app.e4_crop_1,
        app.e1_crop_2, app.e2_crop_2, app.e3_crop_2, app.e4_crop_2,
        app.e1_crop_3, app.e2_crop_3, app.e3_crop_3, app.e4_crop_3,
    )


def _set_entry_value(widget, value):
    widget.delete(0, "end")
    widget.insert(0, str(int(round(value))))


def _preview_click_to_image(event):
    """Convert a canvas event into original-image pixels (None outside image).

    Uses the actual canvas scroll offset and the image origin reported by
    PreviewCanvas.set_content, so fit/1:1/scrolled previews all map exactly.
    """
    disp_w, disp_h = app.preview_orig_display["size"]
    img_w, img_h = app.preview_orig_display["image"]
    if disp_w <= 0 or disp_h <= 0 or img_w <= 0 or img_h <= 0:
        return None
    canvas = app.c_preview_orig_pi
    origin_x, origin_y = app.preview_orig_display.get("origin", (0, 4))
    x = canvas.canvasx(event.x) - origin_x
    y = canvas.canvasy(event.y) - origin_y
    if x < 0 or y < 0 or x > disp_w or y > disp_h:
        return None
    img_x = int(round(x * img_w / disp_w))
    img_y = int(round(y * img_h / disp_h))
    return (max(0, min(img_w, img_x)), max(0, min(img_h, img_y)))


def _normalize_crop_corners():
    """Keep the two-corner crop box ordered regardless of click sequence."""
    x1, y1 = common.empty(app.e1_crop_1.get()), common.empty(app.e2_crop_1.get())
    x2, y2 = common.empty(app.e3_crop_1.get()), common.empty(app.e4_crop_1.get())
    x1, x2 = sorted((x1, x2))
    y1, y2 = sorted((y1, y2))
    for entry, value in (
        (app.e1_crop_1, x1),
        (app.e2_crop_1, y1),
        (app.e3_crop_1, x2),
        (app.e4_crop_1, y2),
    ):
        _set_entry_value(entry, value)


def _ordered_rect(point_a, point_b):
    """Normalized non-empty (left, top, right, bottom) from two image points."""
    left, right = sorted((point_a[0], point_b[0]))
    top, bottom = sorted((point_a[1], point_b[1]))
    if right <= left or bottom <= top:
        return None
    return (left, top, right, bottom)


def _write_crop_first_corner(point, mode=None):
    """Store a single selected point in the entries of the active crop mode."""
    if mode is None:
        mode = int(app.img_crop.get() or 1)
    if mode == 1:
        for entry, value in (
            (app.e1_crop_1, point[0]),
            (app.e2_crop_1, point[1]),
            (app.e3_crop_1, point[0]),
            (app.e4_crop_1, point[1]),
        ):
            _set_entry_value(entry, value)
    elif mode == 2:
        _set_entry_value(app.e1_crop_2, point[0])
        _set_entry_value(app.e2_crop_2, point[1])
        _set_entry_value(app.e3_crop_2, 0)
        _set_entry_value(app.e4_crop_2, 0)
    else:
        _set_entry_value(app.e1_crop_3, point[0])
        _set_entry_value(app.e2_crop_3, point[1])
        _set_entry_value(app.e3_crop_3, 0)
        _set_entry_value(app.e4_crop_3, 0)


def _write_crop_rect(rect):
    """Write a normalized image rectangle into the active crop mode's entries."""
    if rect is None:
        return
    left, top, right, bottom = rect
    mode = int(app.img_crop.get() or 1)
    if mode == 1:
        _set_entry_value(app.e1_crop_1, left)
        _set_entry_value(app.e2_crop_1, top)
        _set_entry_value(app.e3_crop_1, right)
        _set_entry_value(app.e4_crop_1, bottom)
    elif mode == 2:
        _set_entry_value(app.e1_crop_2, left)
        _set_entry_value(app.e2_crop_2, top)
        _set_entry_value(app.e3_crop_2, right - left)
        _set_entry_value(app.e4_crop_2, bottom - top)
    else:
        img_w, img_h = app.preview_orig_display["image"]
        gravity = app.img_crop_gravity.get() or "C"
        if gravity in ("NW", "W", "SW"):
            dx = left
        elif gravity in ("NE", "E", "SE"):
            dx = img_w - right
        else:
            dx = (left + right) // 2 - img_w // 2
        if gravity in ("NW", "N", "NE"):
            dy = top
        elif gravity in ("SW", "S", "SE"):
            dy = img_h - bottom
        else:
            dy = (top + bottom) // 2 - img_h // 2
        _set_entry_value(app.e1_crop_3, dx)
        _set_entry_value(app.e2_crop_3, dy)
        _set_entry_value(app.e3_crop_3, right - left)
        _set_entry_value(app.e4_crop_3, bottom - top)


def _set_text_position(point):
    """Place text coordinates from a click on the original preview."""
    if app.img_text_on.get() and not app.img_text_gravity_onoff.get():
        _set_entry_value(app.e_text_x, point[0])
        _set_entry_value(app.e_text_y, point[1])


def _after_crop_changed():
    """Redraw the crop overlay and refresh the Result pane immediately."""
    preview_orig()
    if app.live_preview.get() and enabled_tool_count():
        live_preview_refresh()


def mouse_crop_nw(event):
    """First corner clicked on the original preview (compatibility helper)."""
    point = _preview_click_to_image(event)
    if point is None:
        return
    if app.img_crop_on.get() == 1:
        app.preview_orig_display["pending"] = point
        _write_crop_first_corner(point)
        _after_crop_changed()
    _set_text_position(point)


def mouse_crop_se(event):
    """Second corner clicked on the original preview (right-click / helper)."""
    if app.img_crop_on.get() != 1:
        return
    point = _preview_click_to_image(event)
    if point is None:
        return
    pending = app.preview_orig_display.get("pending")
    mode = int(app.img_crop.get() or 1)
    if pending is not None:
        rect = _ordered_rect(pending, point)
        if rect is not None:
            _write_crop_rect(rect)
        app.preview_orig_display["pending"] = None
    elif mode == 1:
        _set_entry_value(app.e3_crop_1, point[0])
        _set_entry_value(app.e4_crop_1, point[1])
        _normalize_crop_corners()
    elif mode == 2:
        origin_x = common.empty(app.e1_crop_2.get())
        origin_y = common.empty(app.e2_crop_2.get())
        _set_entry_value(app.e3_crop_2, max(0, point[0] - origin_x))
        _set_entry_value(app.e4_crop_2, max(0, point[1] - origin_y))
    _after_crop_changed()


def mouse_crop_press(event):
    """Start a drag selection (or the first click of a two-click box)."""
    point = _preview_click_to_image(event)
    if point is None:
        return
    _set_text_position(point)
    if app.img_crop_on.get() != 1:
        return
    canvas = app.c_preview_orig_pi
    canvas.delete("crop_rubber")
    app.preview_orig_display["drag"] = {
        "start": point,
        "start_xy": (canvas.canvasx(event.x), canvas.canvasy(event.y)),
        "rubber": None,
        "moved": False,
    }


def mouse_crop_motion(event):
    """Draw the rubber-band rectangle while dragging on the preview."""
    drag = app.preview_orig_display.get("drag")
    if not drag or app.img_crop_on.get() != 1:
        return
    point = _preview_click_to_image(event)
    if point is None:
        return
    canvas = app.c_preview_orig_pi
    x0, y0 = drag["start_xy"]
    x1, y1 = canvas.canvasx(event.x), canvas.canvasy(event.y)
    if abs(x1 - x0) >= _CROP_DRAG_PX or abs(y1 - y0) >= _CROP_DRAG_PX:
        drag["moved"] = True
    if drag["rubber"] is None:
        drag["rubber"] = canvas.create_rectangle(
            x0, y0, x1, y1, outline="#FFFF00", width=2, tags="crop_rubber"
        )
    else:
        canvas.coords(drag["rubber"], x0, y0, x1, y1)
    if drag["moved"]:
        rect = _ordered_rect(drag["start"], point)
        if rect is not None:
            _write_crop_rect(rect)


def mouse_crop_release(event):
    """Finish a drag selection, or complete the two-click box."""
    drag = app.preview_orig_display.get("drag")
    app.preview_orig_display["drag"] = None
    canvas = app.c_preview_orig_pi
    if drag and drag.get("rubber") is not None:
        canvas.delete(drag["rubber"])
    if app.img_crop_on.get() != 1:
        return
    point = _preview_click_to_image(event)
    if drag and drag.get("moved"):
        if point is not None:
            rect = _ordered_rect(drag["start"], point)
            if rect is not None:
                _write_crop_rect(rect)
        app.preview_orig_display["pending"] = None
        _after_crop_changed()
        return
    if point is None:
        return
    pending = app.preview_orig_display.get("pending")
    if pending is None:
        app.preview_orig_display["pending"] = point
        _write_crop_first_corner(point)
    else:
        rect = _ordered_rect(pending, point)
        if rect is not None:
            _write_crop_rect(rect)
        app.preview_orig_display["pending"] = None
    _after_crop_changed()

def preview_orig_refresh(event):
    """callback after selection of size preview"""
    preview_orig()

def preview_orig():
    """
    Generate preview of original picture with crop rectangle in original pixels.
    """
    if app.co_preview_selector_orig.get() in ("none", "") or not os.path.isfile(
        app.file_in_path.get()
    ):
        preview_orig_clear()
        app.progress_files.set(_("Ready"))
        return

    orig_w, orig_h = convert_common.get_image_size(app.file_in_path.get(), app.PILLOW)
    crop_rectangle = ""
    if app.img_crop_on.get() == 1 and orig_w > 0 and orig_h > 0:
        from pipeline import convert_crop_entries  # deferred: pipeline uses preview
        rect = common.resolve_crop_rect(
            app.img_crop.get(),
            convert_crop_entries(),
            (orig_w, orig_h),
            app.img_crop_gravity.get(),
        )
        if rect is not None:
            crop_rectangle = rect

    max_size = preview_max_size(
        app.co_preview_selector_orig.get(), app.pc_preview_orig, orig_w, orig_h
    )
    center = app.co_preview_selector_orig.get() == "fit"
    stop_preview_player("orig")
    player = app.preview_players.get("orig")
    if player is not None and player.play(
        app.file_in_path.get(), max_size, crop_rectangle, center=center
    ):
        pw, ph = player.size
        app.preview_orig_display["origin"] = getattr(player, "origin", (0, 4))
        label = "%dx%d - %s - %s" % (
            orig_w,
            orig_h,
            common.humansize(os.path.getsize(app.file_in_path.get())),
            _("%d frames") % player.frame_count,
        )
    else:
        preview_picture = convert_common.preview(
            app.file_in_path.get(), max_size, app.PILLOW, crop_rectangle
        )
        if not preview_picture["filename"]:
            preview_orig_clear()
            app.progress_files.set(_("Ready"))
            return

        try:
            app.pi_preview_orig.configure(file=preview_picture["filename"])
        except TclError as error_detail:
            logging.error("preview_orig: %s", error_detail)

        pw = int(preview_picture["preview_width"])
        ph = int(preview_picture["preview_height"])
        origin_x, origin_y, _item = app.pc_preview_orig.set_content(
            app.pi_preview_orig, pw, ph, center=center
        )
        app.preview_orig_display["origin"] = (origin_x, origin_y)
        label = (
            preview_picture["width"]
            + "x"
            + preview_picture["height"]
            + " - "
            + preview_picture["size"]
        )
    app.preview_orig_display["size"] = (pw, ph)
    app.preview_orig_display["image"] = (orig_w, orig_h)
    try:
        app.c_preview_orig_pi.configure(
            cursor="crosshair" if app.img_crop_on.get() == 1 else ""
        )
    except (NameError, TclError):
        pass
    app.l_preview_orig.configure(text=label)
    fit_preview_height()
    app.progress_files.set(_("Ready"))

def fit_preview_height():
    """Keep the preview panes as short as the image needs; let the dock use the rest."""
    try:
        stage_h = app.frame_stage.winfo_height()
        if stage_h <= 1:
            return
        orig_h = app.preview_orig_display["size"][1]
        new_h = app.preview_new_display["size"][1]
        desired = max(max(orig_h, new_h) + 56, int(stage_h * 0.60))
        height = min(max(240, desired), max(240, stage_h - 220))
        if abs(app.preview_paned.winfo_height() - height) > 12:
            app.preview_paned.configure(height=height)
    except (NameError, TclError, ValueError):
        pass

def on_preview_canvas_configure(event, key, callback):
    """Refit previews when their pane changes size (fit mode only)."""
    selector = (
        app.co_preview_selector_orig if key == "orig" else app.co_preview_selector_new
    ).get()
    if selector == "fit":
        schedule_preview_refresh(key, callback)

def preview_logo():
    """generating logo preview"""
    if os.path.isfile(app.file_logo_path.get()):
        app.l_logo_filename.configure(text=os.path.basename(app.file_logo_path.get()))
        preview_picture = convert_common.preview(
            app.file_logo_path.get(), app.PREVIEW_LOGO, app.PILLOW
        )

        try:
            app.pi_logo_preview.configure(file=preview_picture["filename"])
        except TclError as error_detail:
            logging.error("preview_logo: %s", error_detail)

        app.l_logo_preview.configure(
            text=preview_picture["width"] + "x" + preview_picture["height"]
        )
    else:
        logging.error("Preview_logo: Cannot load file")

def preview_logo_clear():
    """clear if no logo picture is selected"""
    app.l_logo_filename.configure(text=_("No file selected"))
    app.pi_logo_preview.configure(file="")
    app.l_logo_preview.configure(text="")

def preview_compose():
    """generating compose preview"""
    if os.path.isfile(app.img_compose_file.get()):
        # l_compose_preview.configure(text=os.path.basename(img_compose_file.get()))
        preview_picture = convert_common.preview(
            app.img_compose_file.get(), int(app.co_compose_preview_selector.get()), app.PILLOW
        )

        try:
            app.pi_compose_preview.configure(file=preview_picture["filename"])
        except TclError as error_detail:
            logging.error("preview_compose: %s", error_detail)

        app.pc_compose_preview.set_content(
            app.pi_compose_preview,
            int(preview_picture["preview_width"]),
            int(preview_picture["preview_height"]),
            center=True,
        )
        app.l_compose_preview.configure(
            text=preview_picture["width"] + "x" + preview_picture["height"]
        )
    else:
        logging.error("Preview_compose: Cannot load compose file")

def preview_compose_refresh(event):
    """callback after selection of size preview"""
    # to define file_out
    preview_compose()
