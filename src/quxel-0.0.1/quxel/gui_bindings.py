# -*- coding: utf-8 -*-
# pylint: disable=bare-except
# pylint: disable=too-many-branches
# pylint: disable=too-many-lines
# pylint: disable=too-many-statements
# pylint: disable=invalid-name
# pylint: disable=line-too-long

"""
Copyright (c) 2025 Tomasz Łuczak, TeaM-TL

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

nice GUI for ImageMagick command common used (by me)
"""


def setup_root_bindings(root, actions):
    """
    actions -- dictionary { 'action': function }, function is a callback, called by bind
    """
    if "help_info" in actions:
        root.bind("<F1>", actions["help_info"])
    if "change_theme" in actions:
        root.bind("<F2>", actions["change_theme"])
    if "open_file_prev_key" in actions:
        root.bind("<Prior>", actions["open_file_prev_key"])
    if "open_file_next_key" in actions:
        root.bind("<Next>", actions["open_file_next_key"])
    if "open_file_first_key" in actions:
        root.bind("<Home>", actions["open_file_first_key"])
    if "open_file_last_key" in actions:
        root.bind("<End>", actions["open_file_last_key"])
    if "close_program" in actions:
        root.protocol("WM_DELETE_WINDOW", actions["close_program"])


def setup_widget_bindings(widgets, actions, os_system):
    """
    Connect event into widgets

    widgets -- dictionary { name : widget }
    actions -- dictionary { name : function }
    """
    # Crop: drag on the original preview, or click two corners.
    if "c_preview_orig_pi" in widgets:
        canvas = widgets["c_preview_orig_pi"]
        if "mouse_crop_press" in actions:
            canvas.bind("<Button-1>", actions["mouse_crop_press"])
            canvas.bind("<B1-Motion>", actions["mouse_crop_motion"])
            canvas.bind("<ButtonRelease-1>", actions["mouse_crop_release"])
        elif "mouse_crop_nw" in actions:
            canvas.bind("<Button-1>", actions["mouse_crop_nw"])
        if "mouse_crop_se" in actions:
            btn_code = "<Button-2>" if os_system == "MACOS" else "<Button-3>"
            canvas.bind(btn_code, actions["mouse_crop_se"])
    # Preview new picture
    if "preview_new_button" in actions and "c_preview_new_pi" in widgets:
        widgets["c_preview_new_pi"].bind("<Button-1>", actions["preview_new_button"])

    # Combobox
    if "preview_orig_refresh" in actions and "co_preview_selector_orig" in widgets:
        widgets["co_preview_selector_orig"].bind(
            "<<ComboboxSelected>>", actions["preview_orig_refresh"]
        )
    if "preview_new_refresh" in actions and "co_preview_selector_new" in widgets:
        widgets["co_preview_selector_new"].bind(
            "<<ComboboxSelected>>", actions["preview_new_refresh"]
        )
    if (
        "preview_compose_refresh" in actions
        and "co_compose_preview_selector" in widgets
    ):
        widgets["co_compose_preview_selector"].bind(
            "<<ComboboxSelected>>", actions["preview_compose_refresh"]
        )
    if "font_selected" in actions and "co_text_font" in widgets:
        widgets["co_text_font"].bind("<<ComboboxSelected>>", actions["font_selected"])


def wheel_direction(event):
    """Return +1 for wheel up, -1 for wheel down, 0 otherwise."""
    num = getattr(event, "num", None)
    if num == 4:
        return 1
    if num == 5:
        return -1
    delta = getattr(event, "delta", 0)
    if delta > 0:
        return 1
    if delta < 0:
        return -1
    return 0


def wheel_entry_text(raw, direction, is_float, allow_negative):
    """Next entry text after one wheel step, preserving decimal precision."""
    raw = (raw or "").strip()
    if is_float:
        try:
            current = float(raw)
        except ValueError:
            current = 0.0
        decimals = len(raw.split(".", 1)[1]) if "." in raw else 0
        step = 10 ** (-decimals) if decimals else 1
        value = current + direction * step
        if not allow_negative:
            value = max(0.0, value)
        if value == 0:
            value = 0.0
        if decimals:
            return ("%." + str(decimals) + "f") % value
        return str(int(round(value)))
    try:
        current = int(raw)
    except ValueError:
        current = 0
    value = current + direction
    if not allow_negative:
        value = max(0, value)
    return str(value)


def entry_wheel_active(widget):
    """Wheel editing requires keyboard focus and the pointer over the entry."""
    try:
        focus = widget.focus_get()
        if focus is not widget and str(focus) != str(widget):
            return False
        pointer_x, pointer_y = widget.winfo_pointerxy()
        left = widget.winfo_rootx()
        top = widget.winfo_rooty()
        return (
            left <= pointer_x < left + widget.winfo_width()
            and top <= pointer_y < top + widget.winfo_height()
        )
    except Exception:
        return False


def classify_numeric_entries(widgets, unsigned_cmd, signed_cmd, float_cmd):
    """Numeric ttk.Entry widgets from a widget map, classified by validator."""
    entries = []
    seen = set()
    for widget in widgets.values():
        if widget is None or id(widget) in seen:
            continue
        try:
            validate_command = str(widget.cget("validatecommand")).strip()
        except Exception:
            continue
        if not validate_command:
            continue
        command = validate_command.split()[0]
        if command == unsigned_cmd:
            kind = (False, False)
        elif command == signed_cmd:
            kind = (True, False)
        elif command == float_cmd:
            kind = (True, True)
        else:
            continue
        seen.add(id(widget))
        entries.append((widget, kind[0], kind[1]))
    return entries


def setup_numeric_wheel(entries, on_change=None):
    """Bind wheel up/down value stepping to numeric entry widgets."""
    for widget, allow_negative, is_float in entries:
        def handler(event, w=widget, neg=allow_negative, flt=is_float):
            if not entry_wheel_active(w):
                return None
            direction = wheel_direction(event)
            if not direction:
                return None
            text = wheel_entry_text(w.get(), direction, flt, neg)
            w.delete(0, "end")
            w.insert(0, text)
            if on_change is not None:
                on_change(w)
            return "break"

        for sequence in ("<Button-4>", "<Button-5>", "<MouseWheel>"):
            widget.bind(sequence, handler, add="+")
