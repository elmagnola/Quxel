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

Custom ImageMagick snippets, animated GIF and web presets.
"""

import os
import ttkbootstrap as ttk
from ttkbootstrap.constants import END
import gif_tools
import magick
from state import app, _
from export_bar import path_to_file_out
from preview import preview_new
from ui_utils import log_activity


CUSTOM_SNIPPETS = {
    "Auto-orient + strip + 300KB JPG": "-auto-orient -strip -define jpeg:extent=300KB",
    "Progressive JPG q85": "-strip -quality 85 -sampling-factor 4:2:0 -interlace Plane",
    "WebP q85": "-strip -quality 85",
    "Lossless WebP": "-strip -define webp:lossless=true",
    "Sample 200% (pixel art)": "-sample 200%",
    "Resize 800x600> (shrink only)": "-resize 800x600>",
    "Cover 800x600": "-resize 800x600^ -gravity center -extent 800x600",
    "Transparent white (fuzz 5%)": "-fuzz 5% -transparent white",
    "Modulate 110,120,100": "-modulate 110,120,100",
    "Grayscale": "-colorspace Gray",
    "Negate (invert)": "-negate",
    "GIF coalesce + optimize": "-coalesce -layers Optimize",
    "GIF mirror L/R": "-coalesce -flop -layers Optimize",
    "GIF shrink palette": "-coalesce -fuzz 5% -colors 64 -layers Optimize",
    "GIF delay 5 + loop": "-coalesce -set delay 5 -loop 0 -layers Optimize",
    "GIF ping-pong": "-coalesce -duplicate 1,-2-1 -loop 0 -layers OptimizePlus",
    "Gaussian blur 0x8": "-gaussian-blur 0x8",
    "Unsharp mask": "-unsharp 0x1+1+0.05",
    "Sharpen": "-sharpen 0x1",
    "Auto-orient": "-auto-orient",
    "Monochrome": "-monochrome",
    "Resize 50%": "-resize 50%",
    "Rotate 90": "-rotate 90",
    "Strip metadata": "-strip",
    "Solarize 50%": "-solarize 50%",
    "Sepia tone": "-sepia-tone 80%",
    "Deskew": "-deskew 40%",
    "Oil paint": "-oil 40",
    "Charcoal": "-charcoal 2",
    "Threshold 50%": "-threshold 50%",
}


GIF_LABEL_TO_ACTION = {
    gif_tools.GIF_ACTION_LABELS[key]: key for key in gif_tools.GIF_ACTIONS
}

def convert_custom_clear():
    """clear custom widget"""
    app.t_custom.delete(1.0, END)

def selected_gif_action():
    return GIF_LABEL_TO_ACTION.get(app.var_gif_action.get(), gif_tools.GIF_ACTIONS[0])

def update_gif_action_params(event=None):
    """Show only the parameter fields relevant to the chosen GIF action."""
    action = selected_gif_action()
    labels = {
        "speed_loop": (_("Delay (1/100s)"), None),
        "shrink": (_("Fuzz %"), _("Colors")),
    }.get(action, (None, None))
    app.l_gif_param1.configure(text=labels[0] or "")
    if labels[0]:
        app.e_gif_param1.grid()
    else:
        app.e_gif_param1.grid_remove()
    app.l_gif_param2.configure(text=labels[1] or "")
    if labels[1]:
        app.e_gif_param2.grid()
        app.l_gif_param2.grid()
    else:
        app.e_gif_param2.grid_remove()
        app.l_gif_param2.grid_remove()

def gif_action_button():
    """Run the selected animated-GIF pipeline."""
    if not os.path.isfile(app.file_in_path.get()):
        ttk.Messagebox.show_error(_("Open an image first"), title=_("GIF & Web"))
        return
    action = selected_gif_action()
    app.progress_files.set(_("Processing"))
    app.root.update_idletasks()
    out_file = path_to_file_out(".gif")
    result = gif_tools.run_gif_action(
        action,
        app.file_in_path.get(),
        out_file,
        app.e_gif_param1.get(),
        app.e_gif_param2.get(),
        app.OS,
    )
    if action == "inspect":
        app.l_gif_info.configure(text=result)
        log_activity("Inspect: %s" % result)
        app.progress_files.set(_("Ready"))
        return
    if result == "OK":
        log_activity("GIF %s -> %s" % (action, os.path.basename(out_file)))
        preview_new(out_file)
        app.progress_files.set(_("done"))
    else:
        app.progress_files.set(_("Error"))
        ttk.Messagebox.show_error(result, title=_("GIF & Web"))

def gif_resize_button():
    """Resize/coalesce an animated GIF."""
    if not os.path.isfile(app.file_in_path.get()):
        ttk.Messagebox.show_error(_("Open an image first"), title=_("GIF & Web"))
        return
    app.progress_files.set(_("Processing"))
    app.root.update_idletasks()
    out_file = path_to_file_out(".gif")
    result = gif_tools.run_gif_resize(
        app.co_gif_resize_mode.get(),
        app.e_gif_geometry.get(),
        app.file_in_path.get(),
        out_file,
        app.OS,
    )
    if result == "OK":
        log_activity("GIF resize %s -> %s" % (app.e_gif_geometry.get(), os.path.basename(out_file)))
        preview_new(out_file)
        app.progress_files.set(_("done"))
    else:
        app.progress_files.set(_("Error"))
        ttk.Messagebox.show_error(result, title=_("GIF & Web"))

def web_preset_button():
    """Apply a curated web-export flag preset."""
    if not os.path.isfile(app.file_in_path.get()):
        ttk.Messagebox.show_error(_("Open an image first"), title=_("GIF & Web"))
        return
    app.progress_files.set(_("Processing"))
    app.root.update_idletasks()
    preset = app.co_web_preset.get()
    # Determine forced extension without creating any files yet.
    forced_ext = {
        "jpg_web": ".jpg",
        "jpg_progressive": ".jpg",
        "webp_quality": ".webp",
        "webp_lossless": ".webp",
        "transparent_white": ".png",
    }.get(preset, app.co_apply_type.get())
    out_file = path_to_file_out(forced_ext)
    result, _ext = gif_tools.run_web_preset(
        preset, app.e_web_value.get(), app.file_in_path.get(), out_file, app.OS
    )
    if result == "OK":
        log_activity("Web %s -> %s" % (preset, os.path.basename(out_file)))
        preview_new(out_file)
        app.progress_files.set(_("done"))
    else:
        app.progress_files.set(_("Error"))
        ttk.Messagebox.show_error(result, title=_("GIF & Web"))

def update_custom_preview(event=None):
    """Show the exact ImageMagick command that will run."""
    cmd = app.t_custom.get("1.0", "end-1c").replace("\n", " ")
    source = app.file_in_path.get() or "<input>"
    out_file = path_to_file_out() or "<output>"
    app.l_custom_preview.configure(text=magick.command_preview(cmd, source, out_file, app.OS))

def insert_custom_snippet(event=None):
    """Append a preset ImageMagick option to the custom command editor."""
    snippet = CUSTOM_SNIPPETS.get(app.co_custom_snippet.get())
    if snippet:
        current = app.t_custom.get("1.0", "end-1c").strip()
        app.t_custom.delete("1.0", "end")
        app.t_custom.insert("1.0", (current + " " + snippet).strip())
        update_custom_preview()

def convert_custom_button():
    """execute custom command"""
    app.progress_files.set(_("Processing"))
    app.root.update_idletasks()
    out_file = path_to_file_out()
    cmd = app.t_custom.get("1.0", "end-1c")
    result = magick.magick(cmd, app.file_in_path.get(), out_file, app.OS)
    if result == "OK":
        log_activity("Custom: %s -> %s" % (cmd.strip()[:80], os.path.basename(out_file)))
        preview_new(out_file)
        app.progress_files.set(_("done"))
    else:
        log_activity("Custom failed: %s" % (result or "ImageMagick failed"))
        app.progress_files.set(_("Error"))
        ttk.Messagebox.show_error(result or "ImageMagick failed", title=_("Custom command"))
