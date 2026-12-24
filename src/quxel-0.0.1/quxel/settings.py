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

Settings persistence, license dialog and shutdown.
"""

import logging
import os
import sys
import ttkbootstrap as ttk
import ini_read
import ini_save
import version
from state import app, _
from ui_utils import log_activity


def config_file_to_read():
    """Settings live in ~/.config/quxel; the pre-6.0 file is read once."""
    if os.path.isfile(app.FILE_INI):
        return app.FILE_INI
    if os.path.isfile(app.LEGACY_INI):
        logging.info("Migrating settings from %s", app.LEGACY_INI)
        return app.LEGACY_INI
    return app.FILE_INI

def load_settings():
    """Read config INI file"""
    ini_path = config_file_to_read()
    # main
    ini_entries = ini_read.main(ini_path, app.preview_size_list)
    app.file_in_path.set(ini_entries["file_in_path"])
    app.file_dir_selector.set(ini_entries["file_dir_selector"])
    app.live_preview.set(ini_entries["live_preview"])
    app.export_same_as_source.set(ini_entries["export_same_as_source"])
    app.export_dir.set(ini_entries["export_dir"])
    app.export_name.set(ini_entries["export_name"])
    app.img_exif_on.set(ini_entries["img_exif_on"])
    app.co_preview_selector_orig.current(
        app.preview_size_list.index(ini_entries["preview_orig"])
    )
    app.co_preview_selector_new.current(app.preview_size_list.index(ini_entries["preview_new"]))
    app.log_level.set(ini_entries["log_level"])
    match app.log_level.get():
        case "E":
            logging.getLogger().setLevel(logging.ERROR)
        case "W":
            logging.getLogger().setLevel(logging.WARNING)
        case "I":
            logging.getLogger().setLevel(logging.INFO)
        case _:
            logging.getLogger().setLevel(logging.DEBUG)
    app.img_custom_on.set(ini_entries["img_custom_on"])
    app.t_custom.delete("1.0", "end")
    app.t_custom.insert("1.0", ini_entries["custom_cmd"])
    app.check_version.set(ini_entries["check_version"])
    # resize
    ini_entries = ini_read.resize(ini_path)
    app.img_resize_on.set(ini_entries["img_resize_on"])
    app.img_resize.set(ini_entries["img_resize"])
    app.e1_resize_x.delete(0, "end")
    app.e1_resize_x.insert(0, ini_entries["resize_size_pixel_x"])
    app.e1_resize_y.delete(0, "end")
    app.e1_resize_y.insert(0, ini_entries["resize_size_pixel_y"])
    app.e2_resize.delete(0, "end")
    app.e2_resize.insert(0, ini_entries["resize_size_percent"])
    # text
    ini_entries = ini_read.text(ini_path, app.img_text_font_dict, app.OS)
    app.img_text_on.set(ini_entries["img_text_on"])
    app.img_text_inout.set(ini_entries["img_text_inout"])
    app.img_text_font.set(ini_entries["text_font"])
    app.img_text_color.set(ini_entries["text_color"])
    app.img_text_gravity.set(ini_entries["img_text_gravity"])
    app.img_text_gravity_onoff.set(ini_entries["img_text_gravity_onoff"])
    app.img_text_box.set(ini_entries["text_box"])
    app.img_text_box_color.set(ini_entries["text_box_color"])
    app.img_text_arrow.set(ini_entries["text_arrow"])
    app.l_text_color.configure(fg=app.img_text_color.get(), bg=app.img_text_box_color.get())
    app.img_text_rotate.set(ini_entries["text_rotate"])
    app.e_text.delete(0, "end")
    app.e_text.insert(0, ini_entries["text_text"])
    app.e_text_size.delete(0, "end")
    app.e_text_size.insert(0, ini_entries["text_size"])
    app.e_text_x.delete(0, "end")
    app.e_text_x.insert(0, ini_entries["text_x"])
    app.e_text_y.delete(0, "end")
    app.e_text_y.insert(0, ini_entries["text_y"])
    app.e_text_angle.delete(0, "end")
    app.e_text_angle.insert(0, ini_entries["text_rotate_own"])
    # rotate
    ini_entries = ini_read.rotate(ini_path)
    app.img_rotate_on.set(ini_entries["img_rotate_on"])
    app.img_rotate.set(ini_entries["img_rotate"])
    app.e_rotate_own.delete(0, "end")
    app.e_rotate_own.insert(0, ini_entries["img_rotate_own"])
    app.img_rotate_color.set(ini_entries["img_rotate_color"])
    app.l_rotate_color.configure(bg=app.img_rotate_color.get())
    # crop
    ini_entries = ini_read.crop(ini_path)
    app.img_crop_on.set(ini_entries["img_crop_on"])
    app.img_crop.set(ini_entries["img_crop"])
    app.img_crop_gravity.set(ini_entries["img_crop_gravity"])
    app.e1_crop_1.delete(0, "end")
    app.e1_crop_1.insert(0, ini_entries["crop_1_x1"])
    app.e2_crop_1.delete(0, "end")
    app.e2_crop_1.insert(0, ini_entries["crop_1_y1"])
    app.e3_crop_1.delete(0, "end")
    app.e3_crop_1.insert(0, ini_entries["crop_1_x2"])
    app.e4_crop_1.delete(0, "end")
    app.e4_crop_1.insert(0, ini_entries["crop_1_y2"])
    app.e1_crop_2.delete(0, "end")
    app.e1_crop_2.insert(0, ini_entries["crop_2_x1"])
    app.e2_crop_2.delete(0, "end")
    app.e2_crop_2.insert(0, ini_entries["crop_2_y1"])
    app.e3_crop_2.delete(0, "end")
    app.e3_crop_2.insert(0, ini_entries["crop_2_width"])
    app.e4_crop_2.delete(0, "end")
    app.e4_crop_2.insert(0, ini_entries["crop_2_height"])
    app.e1_crop_3.delete(0, "end")
    app.e1_crop_3.insert(0, ini_entries["crop_3_dx"])
    app.e2_crop_3.delete(0, "end")
    app.e2_crop_3.insert(0, ini_entries["crop_3_dy"])
    app.e3_crop_3.delete(0, "end")
    app.e3_crop_3.insert(0, ini_entries["crop_3_width"])
    app.e4_crop_3.delete(0, "end")
    app.e4_crop_3.insert(0, ini_entries["crop_3_height"])
    # border
    ini_entries = ini_read.border(ini_path)
    app.img_border_on.set(ini_entries["img_border_on"])
    app.img_border_color.set(ini_entries["img_border_color"])
    app.l_border_color.configure(bg=app.img_border_color.get())
    app.e_border_ns.delete(0, "end")
    app.e_border_ns.insert(0, ini_entries["img_border_size_x"])
    app.e_border_we.delete(0, "end")
    app.e_border_we.insert(0, ini_entries["img_border_size_y"])
    # vignette
    ini_entries = ini_read.vignette(ini_path)
    app.img_vignette_on.set(ini_entries["on"])
    app.img_vignette_color.set(ini_entries["color"])
    app.l_vignette_color.configure(bg=app.img_vignette_color.get())
    app.e_vignette_dx.delete(0, "end")
    app.e_vignette_dx.insert(0, ini_entries["dx"])
    app.e_vignette_dy.delete(0, "end")
    app.e_vignette_dy.insert(0, ini_entries["dy"])
    app.e_vignette_radius.delete(0, "end")
    app.e_vignette_radius.insert(0, ini_entries["radius"])
    app.e_vignette_sigma.delete(0, "end")
    app.e_vignette_sigma.insert(0, ini_entries["sigma"])
    # color
    ini_entries = ini_read.colors(ini_path)
    app.img_bw_on.set(ini_entries["color_on"])
    app.img_bw.set(ini_entries["black_white"])
    app.e_bw_sepia.delete(0, "end")
    app.e_bw_sepia.insert(0, ini_entries["sepia"])
    app.e_threshold.delete(0, "end")
    app.e_threshold.insert(0, ini_entries["threshold"])
    # normalize
    ini_entries = ini_read.normalize(ini_path, app.normalize_channels)
    app.img_normalize_on.set(ini_entries["normalize_on"])
    app.img_normalize.set(ini_entries["normalize"])
    app.co_normalize_channel.current(app.normalize_channels.index(ini_entries["channel"]))
    # contrast
    ini_entries = ini_read.contrast(ini_path, app.contrast_selection)
    app.img_contrast_on.set(ini_entries["contrast_on"])
    app.img_contrast.set(ini_entries["contrast"])
    app.co_contrast_selection.current(
        app.contrast_selection.index(ini_entries["contrast_selection"])
    )
    app.e1_contrast.delete(0, "end")
    app.e1_contrast.insert(0, ini_entries["contrast_stretch_1"])
    app.e2_contrast.delete(0, "end")
    app.e2_contrast.insert(0, ini_entries["contrast_stretch_2"])
    # logo
    ini_entries = ini_read.logo(ini_path)
    app.img_logo_on.set(ini_entries["img_logo_on"])
    app.file_logo_path.set(ini_entries["logo_logo"])
    app.img_logo_gravity.set(ini_entries["img_logo_gravity"])
    app.e_logo_width.delete(0, "end")
    app.e_logo_width.insert(0, ini_entries["logo_width"])
    app.e_logo_height.delete(0, "end")
    app.e_logo_height.insert(0, ini_entries["logo_height"])
    app.e_logo_dx.delete(0, "end")
    app.e_logo_dx.insert(0, ini_entries["logo_dx"])
    app.e_logo_dy.delete(0, "end")
    app.e_logo_dy.insert(0, ini_entries["logo_dy"])
    # mirror
    ini_entries = ini_read.mirror(ini_path)
    app.img_mirror_on.set(ini_entries["img_mirror_on"])
    app.img_mirror_flip.set(ini_entries["img_mirror_flip"])
    app.img_mirror_flop.set(ini_entries["img_mirror_flop"])
    # compose
    ini_entries = ini_read.compose(ini_path, app.preview_size_list)
    app.img_compose_on.set(ini_entries["compose_on"])
    app.img_compose_file.set(ini_entries["compose_filename"])
    app.img_compose_right.set(ini_entries["compose_right"])
    app.img_compose_autoresize.set(ini_entries["compose_autoresize"])
    app.img_compose_color.set(ini_entries["compose_color"])
    app.img_compose_gravity.set(ini_entries["compose_gravity"])
    app.co_compose_preview_selector.current(app.preview_size_list.index(ini_entries["preview"]))
    # effects
    ini_entries = ini_read.effects(ini_path, app.enhance_modes)
    app.img_autoorient_on.set(ini_entries["auto_orient_on"])
    app.img_enhance_on.set(ini_entries["enhance_on"])
    app.var_enhance_mode.set(ini_entries["enhance_mode"])
    app.var_enhance_v1.set(ini_entries["enhance_v1"])
    app.var_enhance_v2.set(ini_entries["enhance_v2"])

def save_settings():
    """Write every current setting into the config file."""
    sections = [
        (
            "Main",
            {
                "path": app.file_in_path.get(),
                "file_dir": app.file_dir_selector.get(),
                "exif": app.img_exif_on.get(),
                "custom": app.img_custom_on.get(),
                "preview_orig": app.co_preview_selector_orig.get(),
                "preview_new": app.co_preview_selector_new.get(),
                "log_level": app.log_level.get(),
                "check_version": app.check_version.get(),
                "live_preview": app.live_preview.get(),
                "custom_cmd": app.t_custom.get("1.0", "end-1c"),
            },
        ),
        (
            "Export",
            {
                "same_as_source": app.export_same_as_source.get(),
                "dir": app.export_dir.get(),
                "name": app.export_name.get(),
            },
        ),
        (
            "Resize",
            {
                "on": app.img_resize_on.get(),
                "resize": app.img_resize.get(),
                "size_pixel_x": app.e1_resize_x.get(),
                "size_pixel_y": app.e1_resize_y.get(),
                "size_percent": app.e2_resize.get(),
            },
        ),
        (
            "Text",
            {
                "on": app.img_text_on.get(),
                "inout": app.img_text_inout.get(),
                "text": app.e_text.get(),
                "gravity": app.img_text_gravity.get(),
                "gravity_onoff": app.img_text_gravity_onoff.get(),
                "font": app.img_text_font.get(),
                "size": app.e_text_size.get(),
                "color": app.img_text_color.get(),
                "box": app.img_text_box.get(),
                "box_color": app.img_text_box_color.get(),
                "x": app.e_text_x.get(),
                "y": app.e_text_y.get(),
                "text_rotate": app.img_text_rotate.get(),
                "text_rotate_own": app.e_text_angle.get(),
                "text_arrow": app.img_text_arrow.get(),
            },
        ),
        (
            "Rotate",
            {
                "on": app.img_rotate_on.get(),
                "rotate": app.img_rotate.get(),
                "own": app.e_rotate_own.get(),
                "color": app.img_rotate_color.get(),
            },
        ),
        (
            "Crop",
            {
                "on": app.img_crop_on.get(),
                "crop": app.img_crop.get(),
                "1_x1": app.e1_crop_1.get(),
                "1_y1": app.e2_crop_1.get(),
                "1_x2": app.e3_crop_1.get(),
                "1_y2": app.e4_crop_1.get(),
                "2_x1": app.e1_crop_2.get(),
                "2_y1": app.e2_crop_2.get(),
                "2_width": app.e3_crop_2.get(),
                "2_height": app.e4_crop_2.get(),
                "3_dx": app.e1_crop_3.get(),
                "3_dy": app.e2_crop_3.get(),
                "3_width": app.e3_crop_3.get(),
                "3_height": app.e4_crop_3.get(),
                "gravity": app.img_crop_gravity.get(),
            },
        ),
        (
            "Border",
            {
                "on": app.img_border_on.get(),
                "color": app.img_border_color.get(),
                "size_x": app.e_border_ns.get(),
                "size_y": app.e_border_we.get(),
            },
        ),
        (
            "Color",
            {
                "on": app.img_bw_on.get(),
                "black-white": app.img_bw.get(),
                "sepia": app.e_bw_sepia.get(),
                "threshold": app.e_threshold.get(),
            },
        ),
        (
            "Normalize",
            {
                "on": app.img_normalize_on.get(),
                "normalize": app.img_normalize.get(),
                "channel": app.co_normalize_channel.get(),
            },
        ),
        (
            "Contrast",
            {
                "on": app.img_contrast_on.get(),
                "contrast": app.img_contrast.get(),
                "selection": app.co_contrast_selection.get(),
                "contrast_stretch_1": app.e1_contrast.get(),
                "contrast_stretch_2": app.e2_contrast.get(),
            },
        ),
        (
            "Mirror",
            {
                "on": app.img_mirror_on.get(),
                "flip": app.img_mirror_flip.get(),
                "flop": app.img_mirror_flop.get(),
            },
        ),
        (
            "Vignette",
            {
                "on": app.img_vignette_on.get(),
                "dx": app.e_vignette_dx.get(),
                "dy": app.e_vignette_dy.get(),
                "radius": app.e_vignette_radius.get(),
                "sigma": app.e_vignette_sigma.get(),
                "color": app.img_vignette_color.get(),
            },
        ),
        (
            "Logo",
            {
                "on": app.img_logo_on.get(),
                "logo": app.file_logo_path.get(),
                "gravity": app.img_logo_gravity.get(),
                "width": app.e_logo_width.get(),
                "height": app.e_logo_height.get(),
                "dx": app.e_logo_dx.get(),
                "dy": app.e_logo_dy.get(),
            },
        ),
        (
            "Compose",
            {
                "on": app.img_compose_on.get(),
                "filename": app.img_compose_file.get(),
                "right": app.img_compose_right.get(),
                "autoresize": app.img_compose_autoresize.get(),
                "color": app.img_compose_color.get(),
                "gravity": app.img_compose_gravity.get(),
                "preview": app.co_compose_preview_selector.get(),
            },
        ),
        (
            "Effects",
            {
                "auto_orient_on": app.img_autoorient_on.get(),
                "enhance_on": app.img_enhance_on.get(),
                "enhance_mode": app.var_enhance_mode.get(),
                "enhance_v1": app.var_enhance_v1.get(),
                "enhance_v2": app.var_enhance_v2.get(),
            },
        ),
    ]
    ini_save.save(app.FILE_INI, sections)
    log_activity("Settings saved to %s" % app.FILE_INI)

def help_info(event=None):
    """License / info window"""
    license_file = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "LICENSE")
    try:
        with open(license_file, "r", encoding="utf8") as license_fh:
            message = ""
            for line in license_fh:
                message = message + line
    except:
        logging.warning(
            "help_info: error during loading license file: %s", license_file
        )
        message = (
            "Copyright "
            + version.__copyright__
            + " "
            + version.__author__
            + " under MIT license"
        )
    ttk.Messagebox.show_info(message, title=_("License"))

def close_program():
    """close program window"""
    logging.debug("closed")
    app.root.quit()
    app.root.destroy()
    sys.exit()
