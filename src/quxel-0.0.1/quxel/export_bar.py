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

Export destination, filename and ImageMagick command line generation.
"""

import logging
import os
import subprocess
from tkinter import filedialog, TclError
from ttkbootstrap.constants import DISABLED, END, NORMAL
import common
import convert
import convert_common
import gui
import magick
import magick_cli
from state import app, _
from ui_utils import log_activity, shorten_path


# Last generated command line, kept for the clipboard button.
app._magick_command = ""

def extension_from_file():
    """set extension in ComboBox same as opened file"""
    extension = os.path.splitext(app.file_in_path.get())[1].lower()
    try:
        app.co_apply_type.current(
            common.file_extension_patterns_output(app.PILLOW).index(extension)
        )
    except:
        logging.warning("extension_from_file: wrong extension")
        app.co_apply_type.current(
            common.file_extension_patterns_output(app.PILLOW).index(".jpg")
        )

def export_directory(file_in=None):
    """Folder results go to: the source folder or the configured one."""
    source_dir = os.path.dirname(file_in or app.file_in_path.get())
    if app.export_same_as_source.get() or not app.export_dir.get().strip():
        return source_dir
    folder = os.path.expanduser(app.export_dir.get().strip())
    # A relative destination stays relative to the picture it comes from.
    if not os.path.isabs(folder):
        folder = os.path.join(source_dir, folder)
    return folder

def path_to_file_out(extension=None, file_in=None):
    """Full path the next export writes to, None without a source image."""
    source = file_in or app.file_in_path.get()
    if not source:
        return None
    return convert.export_path(
        source,
        export_directory(source),
        convert.export_filename(source, app.export_name.get(), extension or app.co_apply_type.get()),
    )

def update_export_path_label(event=None):
    """Show the exact destination of the next export in the export bar."""
    try:
        path = path_to_file_out()
    except (NameError, TclError, TypeError):
        return
    try:
        if not path:
            app.l_export_path.configure(text=_("Open an image to see where it will be saved"))
        else:
            app.l_export_path.configure(text="\u2192 " + shorten_path(path))
    except (NameError, TclError):
        pass
    update_magick_command()

def pipeline_magick_argv():
    """ImageMagick command line equivalent to the enabled tools."""
    from pipeline import convert_crop_entries, convert_text_collection_data  # deferred: pipeline uses export_bar
    file_in = app.file_in_path.get() or "<input>"
    file_out = path_to_file_out() or "<output>"
    if app.img_custom_on.get() and not app.PILLOW:
        custom = app.t_custom.get("1.0", "end-1c").strip()
        if custom:
            return magick.build_command(custom, file_in, file_out, app.OS)
    image_size = (app.file_in_width.get(), app.file_in_height.get())
    options = []
    if app.img_compose_on.get():
        compose_file = app.img_compose_file.get()
        compose_size = (
            convert_common.get_image_size(compose_file, app.PILLOW)
            if compose_file
            else (0, 0)
        )
        options += magick_cli.compose_options(
            compose_file,
            app.img_compose_right.get(),
            app.img_compose_autoresize.get(),
            app.img_compose_color.get(),
            app.img_compose_gravity.get(),
            compose_size,
            image_size,
        )
    else:
        if app.img_autoorient_on.get():
            options += magick_cli.auto_orient_options()
        if app.img_crop_on.get():
            options += magick_cli.crop_options(
                app.img_crop.get(),
                convert_crop_entries(),
                app.img_crop_gravity.get(),
                image_size,
            )
        if app.img_mirror_on.get():
            options += magick_cli.mirror_options(
                app.img_mirror_flip.get(), app.img_mirror_flop.get()
            )
        if app.img_bw_on.get() == 3:
            options += magick_cli.threshold_options(app.e_threshold.get())
        elif app.img_bw_on.get():
            options += magick_cli.bw_options(app.img_bw.get(), app.e_bw_sepia.get())
        if app.img_contrast_on.get():
            options += magick_cli.contrast_options(
                app.img_contrast.get(),
                app.co_contrast_selection.get(),
                app.e1_contrast.get(),
                app.e2_contrast.get(),
            )
        if app.img_normalize_on.get():
            options += magick_cli.normalize_options(
                app.img_normalize.get(), app.co_normalize_channel.get()
            )
        if app.img_enhance_on.get():
            options += magick_cli.enhance_options(
                app.var_enhance_mode.get(), app.var_enhance_v1.get(), app.var_enhance_v2.get()
            )
        if app.img_vignette_on.get():
            options += magick_cli.vignette_options(
                app.e_vignette_dx.get(),
                app.e_vignette_dy.get(),
                app.e_vignette_radius.get(),
                app.e_vignette_sigma.get(),
            )
        if app.img_rotate_on.get():
            options += magick_cli.rotate_options(
                app.img_rotate.get() or app.e_rotate_own.get(), app.img_rotate_color.get()
            )
        if app.img_border_on.get():
            options += magick_cli.border_options(
                app.img_border_color.get(), app.e_border_we.get(), app.e_border_ns.get()
            )
        if app.img_resize_on.get():
            options += magick_cli.resize_options(
                common.resize_geometry(
                    app.img_resize.get(),
                    common.empty(app.e1_resize_x.get()),
                    common.empty(app.e1_resize_y.get()),
                    common.empty(app.e2_resize.get()),
                )
            )
        if app.img_text_on.get():
            options += magick_cli.text_options(
                convert_text_collection_data(), image_size
            )
        if app.img_logo_on.get():
            options += magick_cli.logo_options(
                app.file_logo_path.get(),
                (
                    common.empty(app.e_logo_dx.get()),
                    common.empty(app.e_logo_dy.get()),
                    common.empty(app.e_logo_width.get()),
                    common.empty(app.e_logo_height.get()),
                    app.img_logo_gravity.get(),
                ),
                image_size,
            )
    if not app.img_exif_on.get():
        options += ["-strip"]
    return magick_cli.build(file_in, file_out, options, app.OS)

def update_magick_command():
    """Regenerate the equivalent command and show it in the Command tab."""
    try:
        app._magick_command = magick_cli.display(pipeline_magick_argv())
    except Exception as error_detail:
        logging.error("Cannot build magick command: %s", error_detail)
        app._magick_command = ""
    try:
        app.t_command.configure(state=NORMAL)
        app.t_command.delete("1.0", END)
        app.t_command.insert("1.0", app._magick_command or _("No image selected"))
        app.t_command.configure(state=DISABLED)
    except (NameError, TclError):
        pass
    return app._magick_command

def copy_magick_command():
    """Copy the equivalent ImageMagick command line to the clipboard."""
    command = update_magick_command()
    if not command:
        app.progress_files.set(_("Nothing to copy"))
        return
    gui.copy_text_to_clipboard(app.root, command)
    log_activity("Copied CLI: %s" % shorten_path(command, 90))
    app.progress_files.set(_("Command copied"))

def open_export_folder():
    """Reveal the export folder in the system file manager."""
    folder = export_directory()
    if not folder or not os.path.isdir(folder):
        return
    opener = {"Windows": "explorer", "MACOS": "open"}.get(app.OS, "xdg-open")
    try:
        subprocess.Popen([opener, folder])
    except OSError as error_detail:
        log_activity("Cannot open %s: %s" % (folder, error_detail))

def export_same_as_source_toggled():
    """Grey out the folder entry while exports stay next to the source."""
    if app.export_same_as_source.get():
        app.e_export_dir.configure(state=DISABLED)
        app.b_export_dir_browse.configure(state=DISABLED)
    else:
        app.e_export_dir.configure(state=NORMAL)
        app.b_export_dir_browse.configure(state=NORMAL)
    update_export_path_label()

def export_dir_browse():
    """Pick the export folder with the system directory dialog."""
    folder = filedialog.askdirectory(
        initialdir=export_directory(), title=_("Select export folder")
    )
    if folder:
        app.export_dir.set(folder)
        app.export_same_as_source.set(0)
        export_same_as_source_toggled()
