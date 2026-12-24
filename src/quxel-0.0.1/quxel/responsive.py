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

Responsive layout, preview and theming helpers for the Tk/ttkbootstrap GUI.
"""

import itertools
import os
import tkinter as tk

import ttkbootstrap as ttk
from ttkbootstrap.constants import (
    EW,
    HORIZONTAL,
    LEFT,
    NS,
    NSEW,
    X,
    VERTICAL,
)

_SWATCHES = []
_SWATCH_IDS = itertools.count()


def apply_dpi_scaling(root):
    """Scale Tk widgets to the physical display DPI (KDE/HiDPI friendly)."""
    override = os.environ.get("QUXEL_TK_SCALING") or os.environ.get("TK_SCALING")
    scaling = 0.0
    if override:
        try:
            scaling = float(override)
        except ValueError:
            scaling = 0.0
    if scaling <= 0:
        try:
            width_px = root.winfo_screenwidth()
            width_mm = root.winfo_screenmmwidth()
            if width_px > 0 and width_mm > 0:
                dpi = width_px / (width_mm / 25.4)
                if 20 <= dpi <= 400:
                    scaling = min(max(dpi / 72.0, 1.0), 2.5)
        except (tk.TclError, ZeroDivisionError):
            scaling = 0.0
    if scaling > 0:
        root.tk.call("tk", "scaling", scaling)
    return scaling


def fit_preview_size(image_w, image_h, avail_w, avail_h, margin=8):
    """Longest-side limit so an image fits into avail_w x avail_h preserving aspect."""
    usable_w = max(1, avail_w - margin)
    usable_h = max(1, avail_h - margin)
    if image_w <= 0 or image_h <= 0:
        return max(120, min(usable_w, usable_h))
    scale = min(usable_w / image_w, usable_h / image_h)
    longest = max(image_w, image_h) * scale
    return int(min(4000, max(120, round(longest))))


def event_to_image_coords(event, disp_w, disp_h, image_w, image_h, offset_x=0, offset_y=0):
    """Map a canvas click to original-image pixel coordinates."""
    if disp_w <= 0 or disp_h <= 0:
        return (0, 0)
    x = int((event.x - offset_x) * image_w / disp_w)
    y = int((event.y - offset_y) * image_h / disp_h)
    return (max(0, min(image_w, x)), max(0, min(image_h, y)))


class FlowFrame(ttk.Frame):
    """Wrap child widgets into rows whenever the available width shrinks."""

    def __init__(self, master, pad_x=4, pad_y=2, **kwargs):
        super().__init__(master, **kwargs)
        self._pad_x = pad_x
        self._pad_y = pad_y
        self._items = []
        self._last_width = 0
        self.bind("<Configure>", self._on_configure)

    def add(self, widget, visible=True):
        """Register a widget to participate in wrapping layout."""
        self._items.append([widget, visible])
        self._relayout(max(self._last_width, 1))

    def set_visible(self, widget, visible):
        """Show or hide a registered widget and reflow."""
        for item in self._items:
            if item[0] is widget:
                item[1] = visible
                break
        self._relayout(max(self._last_width, 1))

    def filter_visible(self, predicate):
        """Show only widgets accepted by predicate(widget) and reflow."""
        for item in self._items:
            item[1] = bool(predicate(item[0]))
        self._relayout(max(self._last_width, 1))

    def _on_configure(self, event):
        # A hidden tab reports width 1; keep _last_width untouched so the
        # first real Configure after the tab is shown always triggers a reflow.
        if event.width <= 1 or abs(event.width - self._last_width) < 6:
            return
        self._last_width = event.width
        self._relayout(event.width)

    def _relayout(self, width):
        x = self._pad_x
        y = self._pad_y
        row_height = 0
        for widget, visible in self._items:
            if not visible:
                widget.place_forget()
                continue
            req_w = widget.winfo_reqwidth()
            req_h = widget.winfo_reqheight()
            if req_w <= 1:
                req_w = 60
            if req_h <= 1:
                req_h = 24
            if x + req_w + self._pad_x > width and x > self._pad_x:
                x = self._pad_x
                y += row_height + self._pad_y
                row_height = 0
            widget.place(x=x, y=y)
            x += req_w + self._pad_x
            row_height = max(row_height, req_h)
        self.configure(height=max(1, y + row_height + self._pad_y))


class ColorSwatch(ttk.Label):
    """Theme-resilient color preview backed by an individual ttk style."""

    def __init__(self, master, background="#FFFFFF", foreground=None, text="  ", width=None, **kwargs):
        self.style_name = "QuxelSwatch%d.TLabel" % next(_SWATCH_IDS)
        self.background = background or "#FFFFFF"
        self.foreground = foreground
        if width is not None:
            kwargs["width"] = width
        super().__init__(master, text=text, style=self.style_name, **kwargs)
        _SWATCHES.append(self)
        self.apply()

    def set_background(self, color):
        self.background = color or "#FFFFFF"
        self.apply()

    def set_foreground(self, color):
        self.foreground = color
        self.apply()

    def apply(self):
        options = {"background": self.background, "relief": "solid", "borderwidth": 1}
        if self.foreground is not None:
            options["foreground"] = self.foreground
        ttk.Style().configure(self.style_name, **options)

    def configure(self, **kwargs):
        """Intercept bg/fg so existing color callers work with ttk styles."""
        if "bg" in kwargs or "background" in kwargs:
            self.set_background(kwargs.pop("bg", kwargs.pop("background", None)))
        if "fg" in kwargs or "foreground" in kwargs:
            self.set_foreground(kwargs.pop("fg", kwargs.pop("foreground", None)))
        if kwargs:
            super().configure(**kwargs)
        return self


def sync_window_background(root, style):
    """Paint the root window with the active theme background.

    ttkbootstrap picks the toplevel paint method from the Tk class name
    (_infer_family), so a window created with a custom className - quxel sets
    one for its desktop entry - falls through to Tk's default #d9d9d9. That
    light grey then shows in the padding around packed frames as a bright
    outline. Set it explicitly, here and after every theme switch.
    """
    try:
        root.configure(background=style.colors.bg)
    except Exception:
        pass


def refresh_swatches():
    """Re-apply custom swatch colors after a ttkbootstrap theme switch."""
    for swatch in _SWATCHES:
        swatch.apply()


class PreviewCanvas(ttk.Frame):
    """Canvas that fills its pane and only shows scrollbars when content overflows."""

    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.canvas = tk.Canvas(self, highlightthickness=0, bd=0)
        self.x_scroll = ttk.Scrollbar(self, orient=HORIZONTAL, command=self.canvas.xview)
        self.y_scroll = ttk.Scrollbar(self, orient=VERTICAL, command=self.canvas.yview)
        self.canvas.configure(xscrollcommand=self._xview, yscrollcommand=self._yview)
        self.canvas.grid(row=0, column=0, sticky=NSEW)
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)
        self._x_hidden = True
        self._y_hidden = True

    def _xview(self, first, last):
        self.x_scroll.set(first, last)
        hidden = float(first) <= 0.0 and float(last) >= 1.0
        if hidden != self._x_hidden:
            self._x_hidden = hidden
            if hidden:
                self.x_scroll.grid_remove()
            else:
                self.x_scroll.grid(row=1, column=0, sticky=EW)

    def _yview(self, first, last):
        self.y_scroll.set(first, last)
        hidden = float(first) <= 0.0 and float(last) >= 1.0
        if hidden != self._y_hidden:
            self._y_hidden = hidden
            if hidden:
                self.y_scroll.grid_remove()
            else:
                self.y_scroll.grid(row=0, column=1, sticky=NS)

    def set_content(self, image, width, height, center=False):
        """Draw the image at the top, horizontally centered; scrollbars handle overflow."""
        self.canvas.delete("all")
        self.canvas.configure(scrollregion=(0, 0, max(width, 1), max(height, 1)))
        avail_w = self.canvas.winfo_width()
        x = max(0, (avail_w - width) // 2) if avail_w > 1 else 0
        item = self.canvas.create_image(x, 4, image=image, anchor="nw")
        return (x, 4, item)


class CollapsibleSection(ttk.Frame):
    """Labeled section whose content can be collapsed to a single header row."""

    def __init__(self, master, title, expanded=False, **kwargs):
        super().__init__(master, **kwargs)
        self.expanded = expanded
        self.header = ttk.Frame(self)
        self.header.pack(fill=X)
        self.toggle = ttk.Button(
            self.header,
            text=("\u25be " if expanded else "\u25b8 ") + title,
            bootstyle="secondary-link",
            command=self.toggle_section,
        )
        self.toggle.pack(side=LEFT, fill=X, expand=1)
        self.content = ttk.Frame(self)
        if expanded:
            self.content.pack(fill=X)

    def toggle_section(self):
        self.set_expanded(not self.expanded)

    def set_expanded(self, expanded):
        self.expanded = expanded
        label = self.toggle.cget("text")
        title = label[2:] if len(label) > 2 else label
        self.toggle.configure(text=("\u25be " if expanded else "\u25b8 ") + title)
        if expanded:
            self.content.pack(fill=X)
        else:
            self.content.pack_forget()
