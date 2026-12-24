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

In-app image picker replacing tk's askopenfilename: path bar, place
shortcuts, type filter (animated GIFs included), a details column and a
live thumbnail of the highlighted file.
"""

import datetime
import logging
import os

from tkinter import TclError
from PIL import Image as PIL_Image, ImageTk
import ttkbootstrap as ttk
from ttkbootstrap.constants import (
    BOTH,
    END,
    HORIZONTAL,
    LEFT,
    RIGHT,
    W,
    X,
    Y,
)

import common

module_logger = logging.getLogger(__name__)

THUMBNAIL_SIZE = (260, 260)

# (key, label, suffixes) - None means "every file"
FILTERS = (
    ("images", "Images", None),
    ("jpg", "JPEG", (".jpg", ".jpeg")),
    ("png", "PNG", (".png",)),
    ("gif", "GIF", (".gif",)),
    ("tiff", "TIFF", (".tif", ".tiff")),
    ("webp", "WebP", (".webp",)),
    ("all", "All files", None),
)


def _places(directory):
    """Shortcut entries offered in the places combobox."""
    home = os.path.expanduser("~")
    candidates = (
        ("Home", home),
        ("Pictures", os.path.join(home, "Pictures")),
        ("Desktop", os.path.join(home, "Desktop")),
        ("Downloads", os.path.join(home, "Downloads")),
        ("Current folder", directory),
        ("Root", os.sep),
    )
    return [(label, path) for label, path in candidates if path and os.path.isdir(path)]


def _human_time(timestamp):
    return datetime.datetime.fromtimestamp(timestamp).strftime("%Y-%m-%d %H:%M")


class FileBrowser(ttk.Toplevel):
    """Modal image picker; `result` holds the accepted path or an empty string."""

    def __init__(self, master, initial_dir="", title=None, initial_file="", pillow=0):
        super().__init__(master)
        self.withdraw()
        self.title(title or _("Select image"))
        self.transient(master)
        self.minsize(820, 520)
        self.geometry("960x600")
        self.result = ""
        self._pillow = pillow
        self._photo = None
        self._directory = ""
        self._entries = {}

        self._build_widgets()
        self.bind("<Escape>", lambda _event: self._cancel())
        self.bind("<Return>", lambda _event: self._accept())
        self.protocol("WM_DELETE_WINDOW", self._cancel)

        start_dir = initial_dir if initial_dir and os.path.isdir(initial_dir) else os.getcwd()
        self._set_directory(start_dir)
        if initial_file and os.path.isfile(initial_file):
            self._select_name(os.path.basename(initial_file))
        self.deiconify()
        self.grab_set()
        self.tree.focus_set()

    # ---------------------------------------------------------------- layout
    def _build_widgets(self):
        top = ttk.Frame(self)
        top.pack(fill=X, padx=10, pady=(10, 6))
        self.b_up = ttk.Button(
            top, text="\u2191 Up", width=6, bootstyle="secondary-outline", command=self._go_up
        )
        self.b_up.pack(side=LEFT, padx=(0, 6))
        self.co_places = ttk.Combobox(top, state="readonly", width=16)
        self.co_places.pack(side=LEFT, padx=(0, 6))
        self.co_places.bind("<<ComboboxSelected>>", self._on_place_selected)
        self.e_path = ttk.Entry(top)
        self.e_path.pack(side=LEFT, fill=X, expand=1, padx=(0, 6))
        self.e_path.bind("<Return>", self._on_path_entered)
        self.co_filter = ttk.Combobox(
            top, state="readonly", width=10, values=[label for _key, label, _s in FILTERS]
        )
        self.co_filter.current(0)
        self.co_filter.pack(side=LEFT, padx=(0, 6))
        self.co_filter.bind("<<ComboboxSelected>>", lambda _event: self._populate())
        self.cb_hidden = ttk.Checkbutton(
            top, text=_("Hidden"), bootstyle="round-toggle", command=self._populate
        )
        self.cb_hidden.pack(side=LEFT)

        middle = ttk.Panedwindow(self, orient=HORIZONTAL)
        middle.pack(fill=BOTH, expand=1, padx=10, pady=2)

        list_frame = ttk.Frame(middle)
        self.tree = ttk.Treeview(
            list_frame, columns=("size", "modified"), show="tree headings", selectmode="browse"
        )
        self.tree.heading("#0", text=_("Name"), anchor=W)
        self.tree.heading("size", text=_("Size"), anchor=W)
        self.tree.heading("modified", text=_("Modified"), anchor=W)
        self.tree.column("#0", width=280, stretch=True)
        self.tree.column("size", width=90, anchor=W, stretch=False)
        self.tree.column("modified", width=130, anchor=W, stretch=False)
        tree_scroll = ttk.Scrollbar(list_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=tree_scroll.set)
        self.tree.pack(side=LEFT, fill=BOTH, expand=1)
        tree_scroll.pack(side=RIGHT, fill=Y)
        self.tree.bind("<<TreeviewSelect>>", self._on_selection)
        self.tree.bind("<Double-1>", self._on_activate)
        self.tree.bind("<BackSpace>", lambda _event: self._go_up())
        middle.add(list_frame, weight=3)

        preview_frame = ttk.Labelframe(middle, text=_("Preview"))
        self.l_thumb = ttk.Label(preview_frame, anchor="center")
        self.l_thumb.pack(fill=BOTH, expand=1, padx=8, pady=8)
        self.l_info = ttk.Label(
            preview_frame, text=_("Select a file"), justify=LEFT, anchor=W, wraplength=250
        )
        self.l_info.pack(fill=X, padx=8, pady=(0, 8))
        middle.add(preview_frame, weight=1)

        bottom = ttk.Frame(self)
        bottom.pack(fill=X, padx=10, pady=(6, 10))
        ttk.Label(bottom, text=_("File name")).pack(side=LEFT, padx=(0, 6))
        self.e_name = ttk.Entry(bottom)
        self.e_name.pack(side=LEFT, fill=X, expand=1)
        self.b_open = ttk.Button(bottom, text=_("Open"), bootstyle="success", command=self._accept)
        self.b_open.pack(side=RIGHT, padx=(8, 0))
        self.b_cancel = ttk.Button(
            bottom, text=_("Cancel"), bootstyle="secondary-outline", command=self._cancel
        )
        self.b_cancel.pack(side=RIGHT)

    # ------------------------------------------------------------ navigation
    def _set_directory(self, path):
        path = os.path.abspath(os.path.expanduser(path))
        if not os.path.isdir(path):
            path = os.path.dirname(path) or os.sep
        self._directory = path
        self.e_path.delete(0, END)
        self.e_path.insert(0, path)
        places = _places(path)
        self._place_paths = dict(places)
        self.co_places.configure(values=[label for label, _p in places])
        self.co_places.set("Current folder")
        self._populate()

    def _go_up(self):
        parent = os.path.dirname(self._directory.rstrip(os.sep)) or os.sep
        self._set_directory(parent)

    def _on_place_selected(self, _event=None):
        target = self._place_paths.get(self.co_places.get())
        if target:
            self._set_directory(target)

    def _on_path_entered(self, _event=None):
        self._set_directory(self.e_path.get().strip())
        # Keep the dialog-wide <Return> handler from also accepting a file.
        return "break"

    def _filter_suffixes(self):
        key = FILTERS[self.co_filter.current()][0]
        if key == "images":
            return tuple(common.image_extensions(self._pillow))
        if key == "all":
            return None
        return FILTERS[self.co_filter.current()][2]

    def _populate(self):
        self.tree.delete(*self.tree.get_children())
        self._entries = {}
        suffixes = self._filter_suffixes()
        show_hidden = bool(self.cb_hidden.instate(["selected"]))
        directories = []
        files = []
        try:
            with os.scandir(self._directory) as scan:
                for entry in scan:
                    if not show_hidden and entry.name.startswith("."):
                        continue
                    try:
                        if entry.is_dir():
                            directories.append(entry)
                        elif entry.is_file():
                            suffix = os.path.splitext(entry.name)[1].lower()
                            if suffixes is None or suffix in suffixes:
                                files.append(entry)
                    except OSError:
                        continue
        except OSError as error_detail:
            module_logger.warning("Cannot list %s: %s", self._directory, error_detail)
            self.l_info.configure(text=str(error_detail))
            return
        directories.sort(key=lambda item: item.name.casefold())
        files.sort(key=lambda item: item.name.casefold())
        for entry in directories:
            item = self.tree.insert(
                "", END, text=entry.name + "/", values=("<DIR>", ""), tags=("dir",)
            )
            self._entries[item] = entry.path
        for entry in files:
            try:
                stat = entry.stat()
            except OSError:
                continue
            item = self.tree.insert(
                "",
                END,
                text=entry.name,
                values=(common.humansize(stat.st_size), _human_time(stat.st_mtime)),
            )
            self._entries[item] = entry.path
        self._clear_preview(text=_("Select a file"))

    def _select_name(self, name):
        for item, path in self._entries.items():
            if os.path.basename(path) == name:
                self.tree.selection_set(item)
                self.tree.see(item)
                return
        self.e_name.delete(0, END)
        self.e_name.insert(0, name)

    # --------------------------------------------------------------- preview
    def _on_selection(self, _event=None):
        selection = self.tree.selection()
        if not selection:
            return
        path = self._entries.get(selection[0])
        if not path:
            return
        if os.path.isdir(path):
            self.e_name.delete(0, END)
            self.e_name.insert(0, os.path.basename(path))
            self._clear_preview(text=_("Folder - double click to open"))
            return
        self.e_name.delete(0, END)
        self.e_name.insert(0, os.path.basename(path))
        self._show_preview(path)

    def _clear_preview(self, text=""):
        self._photo = None
        self.l_thumb.configure(image="")
        self.l_info.configure(text=text)

    def _show_preview(self, path):
        try:
            stat = os.stat(path)
            with PIL_Image.open(path) as image:
                width, height = image.size
                frames = getattr(image, "n_frames", 1)
                image.thumbnail(THUMBNAIL_SIZE)
                self._photo = ImageTk.PhotoImage(image.convert("RGBA"))
        except Exception as error_detail:
            self._clear_preview(text=_("No preview: %s") % error_detail)
            return
        self.l_thumb.configure(image=self._photo)
        details = [
            "%dx%d" % (width, height),
            common.humansize(stat.st_size),
            _human_time(stat.st_mtime),
        ]
        if frames > 1:
            details.append(_("%d frames") % frames)
        self.l_info.configure(text="\n".join(details))

    # ---------------------------------------------------------------- result
    def _on_activate(self, _event=None):
        selection = self.tree.selection()
        if not selection:
            return
        path = self._entries.get(selection[0])
        if path and os.path.isdir(path):
            self._set_directory(path)
        else:
            self._accept()

    def _accept(self):
        name = self.e_name.get().strip()
        if not name:
            return
        candidate = name if os.path.isabs(name) else os.path.join(self._directory, name)
        candidate = os.path.abspath(candidate)
        if os.path.isdir(candidate):
            self._set_directory(candidate)
            return
        if not os.path.isfile(candidate):
            self.l_info.configure(text=_("No such file: %s") % name)
            return
        self.result = candidate
        self._close()

    def _cancel(self):
        self.result = ""
        self._close()

    def _close(self):
        try:
            self.grab_release()
        except TclError:
            pass
        self.destroy()


def ask_image(master, initial_dir="", title=None, initial_file="", pillow=0):
    """Show the picker and return the chosen path, or "" when cancelled."""
    browser = FileBrowser(master, initial_dir, title, initial_file, pillow)
    try:
        master.wait_window(browser)
    except TclError:
        return ""
    return browser.result


