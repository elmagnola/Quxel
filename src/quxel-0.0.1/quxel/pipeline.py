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

Tool pipelines, single-file export and batch processing.
"""

import logging
import os
import ttkbootstrap as ttk
import common
import convert_common
import magick
from state import app, _
from export_bar import path_to_file_out
from ui_utils import log_activity


def apply_all_button():
    """Process one file or every image in the current directory."""
    from preview import preview_orig  # deferred: preview uses pipeline
    i = 0
    if not os.path.isfile(app.file_in_path.get()):
        logging.debug("No file selected")
        return

    app.progress_files.set(_("Processing"))
    app.root.update_idletasks()

    if app.file_dir_selector.get() == 0:
        files_list = [app.file_in_path.get()]
    else:
        dirname = os.path.dirname(app.file_in_path.get())
        files_list = [
            os.path.join(dirname, name)
            for name in common.list_of_images(dirname, app.OS, app.PILLOW)
        ]

    file_list_len = len(files_list)
    errors = []
    for file_in in files_list:
        try:
            export_one_file(file_in)
        except Exception as error_detail:
            logging.error("Processing %s failed: %s", file_in, error_detail)
            errors.append(os.path.basename(file_in) + ": " + str(error_detail))
        i = i + 1
        app.progress_files.set(str(i) + " " + _("of") + " " + str(file_list_len))
        app.progressbar_var.set(i / file_list_len * 100)
        app.root.update_idletasks()

    preview_orig()
    app.progress_files.set(_("done") if not errors else _("Finished with errors"))
    app.progressbar_var.set(0)
    app.root.update_idletasks()
    log_activity("Run all: %d file(s), %d error(s)" % (file_list_len, len(errors)))
    if errors:
        ttk.Messagebox.show_error("\n".join(errors[:8]), title=_("Processing errors"))

def write_result(file_in, file_out, exif=None):
    """Run every enabled tool on file_in and write the picture to file_out.

    Shared by the export buttons and the live preview, so what the Result pane
    shows is exactly what an export would produce.
    """
    if exif is None:
        exif = app.img_exif_on.get()
    clone = None
    cmd = ""
    if app.img_compose_on.get():
        clone = convert_common.make_clone(file_in, app.PILLOW)
        if clone is not None:
            clone = convert_common.compose(
                clone,
                app.img_compose_file.get(),
                app.img_compose_right.get(),
                app.img_compose_autoresize.get(),
                app.img_compose_color.get(),
                app.img_compose_gravity.get(),
                app.PILLOW,
            )
    elif app.img_custom_on.get() and not app.PILLOW:
        cmd = app.t_custom.get("1.0", "end-1c").strip()
        if not cmd:
            raise RuntimeError(
                "Custom command is empty - enter ImageMagick options or disable Custom"
            )
    else:
        clone = convert_common.make_clone(file_in, app.PILLOW, app.img_vignette_color.get())
        if clone is not None:
            if app.img_autoorient_on.get():
                clone = convert_common.auto_orient(clone, app.PILLOW)
            if app.img_crop_on.get():
                clone = convert_common.crop(
                    file_in,
                    clone,
                    app.img_crop.get(),
                    app.img_crop_gravity.get(),
                    convert_crop_entries(),
                    app.PILLOW,
                )
            if app.img_mirror_on.get():
                clone = convert_common.mirror(
                    clone, app.img_mirror_flip.get(), app.img_mirror_flop.get(), app.PILLOW
                )
            if app.img_bw_on.get() == 3:
                clone = convert_common.threshold(clone, app.e_threshold.get(), app.PILLOW)
            elif app.img_bw_on.get():
                clone = convert_common.bw(clone, app.img_bw.get(), app.e_bw_sepia.get(), app.PILLOW)
            if app.img_contrast_on.get():
                clone = convert_common.contrast(
                    clone,
                    app.img_contrast.get(),
                    app.co_contrast_selection.get(),
                    app.e1_contrast.get(),
                    app.e2_contrast.get(),
                    app.PILLOW,
                )
            if app.img_normalize_on.get():
                clone = convert_common.normalize(
                    clone, app.img_normalize.get(), app.co_normalize_channel.get(), app.PILLOW
                )
            if app.img_enhance_on.get():
                clone = convert_common.enhance(
                    clone,
                    app.var_enhance_mode.get(),
                    app.var_enhance_v1.get(),
                    app.var_enhance_v2.get(),
                    app.PILLOW,
                )
            if app.img_vignette_on.get():
                clone = convert_common.vignette(
                    clone,
                    app.e_vignette_dx.get(),
                    app.e_vignette_dy.get(),
                    app.e_vignette_radius.get(),
                    app.e_vignette_sigma.get(),
                    app.PILLOW,
                )
            if app.img_rotate_on.get():
                clone = convert_common.rotate(
                    clone,
                    app.img_rotate.get(),
                    app.img_rotate_color.get(),
                    app.e_rotate_own.get(),
                    app.PILLOW,
                )
            if app.img_border_on.get():
                clone = convert_common.border(
                    clone,
                    app.img_border_color.get(),
                    app.e_border_we.get(),
                    app.e_border_ns.get(),
                    app.PILLOW,
                )
            if app.img_resize_on.get():
                clone = convert_common.resize(
                    clone,
                    common.resize_geometry(
                        app.img_resize.get(),
                        common.empty(app.e1_resize_x.get()),
                        common.empty(app.e1_resize_y.get()),
                        common.empty(app.e2_resize.get()),
                    ),
                    app.PILLOW,
                )
            if app.img_text_on.get():
                clone = convert_common.text(
                    clone, convert_text_collection_data(), app.PILLOW
                )
            if app.img_logo_on.get():
                coordinates = (
                    common.empty(app.e_logo_dx.get()),
                    common.empty(app.e_logo_dy.get()),
                    common.empty(app.e_logo_width.get()),
                    common.empty(app.e_logo_height.get()),
                    app.img_logo_gravity.get(),
                )
                clone = convert_common.pip(
                    clone,
                    app.file_logo_path.get(),
                    coordinates,
                    clone.width,
                    clone.height,
                    app.PILLOW,
                )
    if app.img_custom_on.get() and not app.PILLOW:
        result = magick.magick(cmd, file_in, file_out, app.OS)
        if result != "OK":
            raise RuntimeError(result or "ImageMagick command failed")
    else:
        convert_common.save_close_clone(clone, file_out, exif, app.PILLOW)

def export_one_file(file_in):
    """Export one file: run the enabled pipeline and preview the result."""
    from preview import preview_new  # deferred: preview uses pipeline
    file_out = path_to_file_out(file_in=file_in)
    write_result(file_in, file_out)
    preview_new(file_out)

def report_export_failure(error_detail):
    """Surface a failed export instead of letting Tk swallow the traceback."""
    logging.error("Export failed: %s", error_detail)
    log_activity("Export failed: %s" % error_detail)
    app.progress_files.set(_("Error"))
    ttk.Messagebox.show_error(str(error_detail), title=_("Export failed"))

def convert_button_common(operation_func, color=None):
    """common part for other convert_*_button functions"""
    from preview import preview_new  # deferred: preview uses pipeline
    app.progress_files.set(_("Processing"))
    app.root.update_idletasks()
    try:
        clone = convert_common.make_clone(app.file_in_path.get(), app.PILLOW, color)
        if clone is None:
            app.progress_files.set(_("No image to process"))
            return
        clone = operation_func(clone)
        file_out = path_to_file_out()
        convert_common.save_close_clone(clone, file_out, app.img_exif_on.get(), app.PILLOW)
    except Exception as error_detail:
        report_export_failure(error_detail)
        return
    log_activity("Exported %s" % file_out)
    preview_new(file_out)

    app.progress_files.set(_("done"))
    app.progressbar_var.set(0)
    app.root.update_idletasks()

def convert_contrast_button():
    """contrast button"""

    def contrast_operation(clone):
        return convert_common.contrast(
            clone,
            app.img_contrast.get(),
            app.co_contrast_selection.get(),
            app.e1_contrast.get(),
            app.e2_contrast.get(),
            app.PILLOW,
        )

    convert_button_common(contrast_operation)

def convert_bw_button():
    """black-white, sepia or threshold button"""

    def bw_operation(clone):
        if app.img_bw.get() == 3:
            return convert_common.threshold(clone, app.e_threshold.get(), app.PILLOW)
        return convert_common.bw(clone, app.img_bw.get(), app.e_bw_sepia.get(), app.PILLOW)

    convert_button_common(bw_operation)

def convert_enhance_button():
    """sharpen / blur / saturation / gamma / brightness button"""

    def enhance_operation(clone):
        return convert_common.enhance(
            clone,
            app.var_enhance_mode.get(),
            app.var_enhance_v1.get(),
            app.var_enhance_v2.get(),
            app.PILLOW,
        )

    convert_button_common(enhance_operation)

def convert_autoorient_button():
    """apply EXIF orientation"""

    def orient_operation(clone):
        return convert_common.auto_orient(clone, app.PILLOW)

    convert_button_common(orient_operation)

def convert_normalize_button():
    """normalize button"""

    def normalize_operation(clone):
        return convert_common.normalize(
            clone, app.img_normalize.get(), app.co_normalize_channel.get(), app.PILLOW
        )

    convert_button_common(normalize_operation)

def convert_rotate_button():
    """Rotate button"""

    def rotate_operation(clone):
        return convert_common.rotate(
            clone, app.img_rotate.get(), app.img_rotate_color.get(), app.e_rotate_own.get(), app.PILLOW
        )

    convert_button_common(rotate_operation)

def convert_mirror_button():
    """Mirror button"""

    def mirror_operation(clone):
        return convert_common.mirror(
            clone, app.img_mirror_flip.get(), app.img_mirror_flop.get(), app.PILLOW
        )

    convert_button_common(mirror_operation)

def convert_resize_button():
    """Resize button"""
    from preview import preview_new  # deferred: preview uses pipeline
    app.progress_files.set(_("Processing"))
    app.root.update_idletasks()

    resize_command = common.resize_geometry(
        app.img_resize.get(),
        common.empty(app.e1_resize_x.get()),
        common.empty(app.e1_resize_y.get()),
        common.empty(app.e2_resize.get()),
    )
    file_out = path_to_file_out()
    try:
        clone = convert_common.make_clone(app.file_in_path.get(), app.PILLOW)
        if clone is None:
            app.progress_files.set(_("No image to process"))
            return
        clone = convert_common.resize(clone, resize_command, app.PILLOW)
        convert_common.save_close_clone(clone, file_out, app.img_exif_on.get(), app.PILLOW)
    except Exception as error_detail:
        report_export_failure(error_detail)
        return
    log_activity("Exported %s" % file_out)
    preview_new(file_out)
    app.progress_files.set(_("done"))

def convert_border_button():
    """Border button"""

    def border_operation(clone):
        return convert_common.border(
            clone, app.img_border_color.get(), app.e_border_we.get(), app.e_border_ns.get(), app.PILLOW
        )

    convert_button_common(border_operation)

def convert_vignette_button():
    """Vignette button"""

    def vignette_operation(clone):
        return convert_common.vignette(
            clone,
            app.e_vignette_dx.get(),
            app.e_vignette_dy.get(),
            app.e_vignette_radius.get(),
            app.e_vignette_sigma.get(),
            app.PILLOW,
        )

    convert_button_common(vignette_operation, app.img_vignette_color.get())

def convert_compose_button():
    """Compose button"""

    def compose_operation(clone):
        return convert_common.compose(
            clone,
            app.img_compose_file.get(),
            app.img_compose_right.get(),
            app.img_compose_autoresize.get(),
            app.img_compose_color.get(),
            app.img_compose_gravity.get(),
            app.PILLOW,
        )

    convert_button_common(compose_operation)

def crop_read():
    """Read size of picture and load into crop widget"""
    if app.file_in_path.get() is not None:
        if os.path.isfile(app.file_in_path.get()):
            image_size_xy = convert_common.get_image_size(app.file_in_path.get(), app.PILLOW)
            if image_size_xy != (0, 0):
                width = image_size_xy[0]
                height = image_size_xy[1]
                app.e1_crop_1.delete(0, "end")
                app.e1_crop_1.insert(0, "0")
                app.e2_crop_1.delete(0, "end")
                app.e2_crop_1.insert(0, "0")
                app.e3_crop_1.delete(0, "end")
                app.e3_crop_1.insert(0, width)
                app.e4_crop_1.delete(0, "end")
                app.e4_crop_1.insert(0, height)
                app.e1_crop_2.delete(0, "end")
                app.e1_crop_2.insert(0, "0")
                app.e2_crop_2.delete(0, "end")
                app.e2_crop_2.insert(0, "0")
                app.e3_crop_2.delete(0, "end")
                app.e3_crop_2.insert(0, width)
                app.e4_crop_2.delete(0, "end")
                app.e4_crop_2.insert(0, height)
                app.e1_crop_3.delete(0, "end")
                app.e1_crop_3.insert(0, "0")
                app.e2_crop_3.delete(0, "end")
                app.e2_crop_3.insert(0, "0")
                app.e3_crop_3.delete(0, "end")
                app.e3_crop_3.insert(0, width)
                app.e4_crop_3.delete(0, "end")
                app.e4_crop_3.insert(0, height)
                app.img_crop_gravity.set("C")
                from preview import enabled_tool_count, live_preview_refresh, preview_orig  # deferred: preview uses pipeline
                app.preview_orig_display["pending"] = None
                preview_orig()
                if app.live_preview.get() and enabled_tool_count():
                    live_preview_refresh()

def convert_crop_entries():
    """dictionary with values for convert_crop function"""
    dict_return = {}
    dict_return["one_x1"] = common.empty(app.e1_crop_1.get())
    dict_return["one_y1"] = common.empty(app.e2_crop_1.get())
    dict_return["one_x2"] = common.empty(app.e3_crop_1.get())
    dict_return["one_y2"] = common.empty(app.e4_crop_1.get())
    dict_return["two_x1"] = common.empty(app.e1_crop_2.get())
    dict_return["two_y1"] = common.empty(app.e2_crop_2.get())
    dict_return["two_width"] = common.empty(app.e3_crop_2.get())
    dict_return["two_height"] = common.empty(app.e4_crop_2.get())
    dict_return["three_dx"] = common.empty(app.e1_crop_3.get())
    dict_return["three_dy"] = common.empty(app.e2_crop_3.get())
    dict_return["three_width"] = common.empty(app.e3_crop_3.get())
    dict_return["three_height"] = common.empty(app.e4_crop_3.get())
    return dict_return

def convert_crop_button():
    """Crop button"""

    def crop_operation(clone):
        return convert_common.crop(
            app.file_in_path.get(),
            clone,
            app.img_crop.get(),
            app.img_crop_gravity.get(),
            convert_crop_entries(),
            app.PILLOW,
        )

    convert_button_common(crop_operation)

def convert_text_collection_data():
    """collect text data for conversion"""
    return (
        "dummy",
        app.img_text_inout.get(),
        app.e_text_angle.get(),
        app.img_text_rotate.get(),
        app.img_text_color.get(),
        app.img_text_font.get(),
        app.e_text_size.get(),
        app.img_text_gravity_onoff.get(),
        app.img_text_gravity.get(),
        app.img_text_box.get(),
        app.img_text_box_color.get(),
        app.e_text_x.get(),
        app.e_text_y.get(),
        app.e_text.get(),
        app.img_text_arrow.get(),
    )

def convert_text_button():
    """add text"""

    def text_operation(clone):
        return convert_common.text(clone, convert_text_collection_data(), app.PILLOW)

    convert_button_common(text_operation)

def fonts():
    """preparing font names for ImageMagick or Pillow and load into listbox"""
    result = convert_common.fonts_list(app.PILLOW)
    app.co_text_font["values"] = result
    return result

def font_selected(event):
    """callback via bind for font selection"""
    app.img_text_font.set(app.co_text_font.get())

def compose_autoresize():
    """If autoresize is on, turn off next row with options"""
    if app.img_compose_autoresize.get():
        app.frame_compose_autoresize.grid_remove()
    else:
        app.frame_compose_autoresize.grid()
        compose_autoresize_gravity()

def compose_autoresize_gravity():
    """Select N, C, S or W, C, E gravity for compose"""
    if app.img_compose_right.get():
        app.rb_compose_W.grid_remove()
        app.rb_compose_E.grid_remove()
        app.rb_compose_N.grid()
        app.rb_compose_S.grid()
    else:
        app.rb_compose_N.grid_remove()
        app.rb_compose_S.grid_remove()
        app.rb_compose_W.grid()
        app.rb_compose_E.grid()

def convert_logo_button():
    """Logo button"""
    from preview import preview_new  # deferred: preview uses pipeline
    app.progress_files.set(_("Processing"))
    app.root.update_idletasks()
    coordinates = (
        common.empty(app.e_logo_dx.get()),
        common.empty(app.e_logo_dy.get()),
        common.empty(app.e_logo_width.get()),
        common.empty(app.e_logo_height.get()),
        app.img_logo_gravity.get(),
    )
    try:
        clone = convert_common.make_clone(app.file_in_path.get(), app.PILLOW)
        if clone is None:
            app.progress_files.set(_("No image to process"))
            return
        clone = convert_common.pip(
            clone, app.file_logo_path.get(), coordinates, clone.width, clone.height, app.PILLOW
        )
        file_out = path_to_file_out()
        convert_common.save_close_clone(clone, file_out, app.img_exif_on.get(), app.PILLOW)
    except Exception as error_detail:
        report_export_failure(error_detail)
        return
    log_activity("Exported %s" % file_out)
    preview_new(file_out)
    app.progress_files.set(_("done"))
