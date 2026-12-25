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

Shared application state: constants, paths, Tk variables and widgets.
"""

import gettext
import os

import ttkbootstrap as ttk

import convert_effects
import gif_tools

LOCALEDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "locale")
_ = gettext.translation("quxel", LOCALEDIR, fallback=True).gettext


class App:
    """Single namespace for shared Tk variables, widgets and transient state."""

    __slots__ = (
        "CACHE_DIR", "CONFIG_DIR", "FILE_INI", "IMAGEMAGICK_WAND_VERSION",
        "LEGACY_INI", "LOG_FILE", "OS", "PALETTE_FLOWS",
        "PILLOW", "PREVIEW_LOGO", "Python_version", "TOOL_CONTROLS", "_live_signature",
        "_magick_command", "_preview_after", "b_apply_run", "b_autoorient_run",
        "b_border_color", "b_border_run", "b_bw_run", "b_compose_color",
        "b_compose_preview_run", "b_compose_run", "b_compose_select", "b_contrast_run",
        "b_crop_read", "b_crop_run", "b_crop_show", "b_custom_clear",
        "b_custom_insert", "b_custom_run", "b_enhance_run", "b_export_cli",
        "b_export_dir_browse", "b_export_open", "b_file_select", "b_file_select_first",
        "b_file_select_last", "b_file_select_next", "b_file_select_prev", "b_file_select_screenshot",
        "b_gif_action_run", "b_gif_resize_run", "b_help", "b_last_read",
        "b_last_save", "b_logo_run", "b_logo_select", "b_mirror_run",
        "b_normalize_run", "b_preview_new_run", "b_preview_orig_run", "b_resize_run",
        "b_rotate_color", "b_rotate_run", "b_text_box_color", "b_text_color",
        "b_text_run", "b_theme_toggle", "b_vignette_color", "b_vignette_run",
        "b_web_run", "c_compose_preview_pi", "c_preview_new_pi", "c_preview_orig_pi",
        "cb_autoorient", "cb_border", "cb_bw", "cb_compose",
        "cb_compose_autoresize", "cb_contrast", "cb_crop", "cb_custom",
        "cb_enhance", "cb_exif", "cb_export_same", "cb_live_preview",
        "cb_logo", "cb_mirror", "cb_mirror_flip", "cb_mirror_flop",
        "cb_normalize", "cb_resize", "cb_rotate", "cb_text",
        "cb_text_arrow", "cb_text_box", "cb_text_gravity", "cb_vignette",
        "check_version", "co_apply_type", "co_compose_preview_selector", "co_contrast_selection",
        "co_custom_snippet", "co_enhance_mode", "co_gif_action", "co_gif_resize_mode",
        "co_normalize_channel", "co_preview_selector_new", "co_preview_selector_orig", "co_text_font",
        "co_web_preset", "command_line_file", "contrast_selection", "e1_contrast",
        "e1_crop_1", "e1_crop_2", "e1_crop_3", "e1_resize_x",
        "e1_resize_y", "e2_contrast", "e2_crop_1", "e2_crop_2",
        "e2_crop_3", "e2_resize", "e3_crop_1", "e3_crop_2",
        "e3_crop_3", "e4_crop_1", "e4_crop_2", "e4_crop_3",
        "e_border_ns", "e_border_we", "e_bw_sepia", "e_enhance_v1",
        "e_enhance_v2", "e_export_dir", "e_export_name", "e_gif_geometry",
        "e_gif_param1", "e_gif_param2", "e_logo_dx", "e_logo_dy",
        "e_logo_height", "e_logo_width", "e_rotate_own", "e_text",
        "e_text_angle", "e_text_size", "e_text_x", "e_text_y",
        "e_threshold", "e_tool_filter", "e_vignette_dx", "e_vignette_dy",
        "e_vignette_radius", "e_vignette_sigma", "e_web_value", "enhance_modes",
        "export_dir", "export_flow", "export_name", "export_same_as_source",
        "f_clickL_crop", "f_clickR_crop", "file_dir_selector", "file_in_height",
        "file_in_path", "file_in_width", "file_logo_path", "flow_resize",
        "flow_rotate", "flow_text_rotate", "frame_active_tools", "frame_activity",
        "frame_autoorient", "frame_border", "frame_bw", "frame_command",
        "frame_compose", "frame_compose_autoresize", "frame_compose_main", "frame_compose_preview",
        "frame_contrast", "frame_crop", "frame_crop_2", "frame_crop_3",
        "frame_crop_buttons", "frame_crop_gravity", "frame_custom", "frame_custom_buttons",
        "frame_custom_snippet", "frame_details", "frame_enhance", "frame_export",
        "frame_export_dest", "frame_export_name", "frame_export_result", "frame_export_scope",
        "frame_file_select", "frame_gif_actions", "frame_gif_resize", "frame_logo",
        "frame_logo_gravity", "frame_logo_preview", "frame_logo_xy", "frame_mirror",
        "frame_normalize", "frame_options", "frame_palette", "frame_preview_new",
        "frame_preview_new_header", "frame_preview_orig", "frame_preview_orig_header", "frame_reference",
        "frame_resize", "frame_resize_max", "frame_resize_percent", "frame_rotate",
        "frame_rotate_color", "frame_rotate_own", "frame_save", "frame_second_col",
        "frame_sidebar", "frame_stage", "frame_text", "frame_text_gravity",
        "frame_text_rotate", "frame_third_col", "frame_vignette", "frame_web_export",
        "gif_scroll", "header_bar", "header_flow", "img_autoorient_on",
        "img_border_color", "img_border_on", "img_bw", "img_bw_on",
        "img_compose_autoresize", "img_compose_color", "img_compose_file", "img_compose_gravity",
        "img_compose_on", "img_compose_right", "img_contrast", "img_contrast_on",
        "img_crop", "img_crop_gravity", "img_crop_on", "img_custom_on",
        "img_enhance_on", "img_exif_on", "img_logo_gravity", "img_logo_on",
        "img_mirror_flip", "img_mirror_flop", "img_mirror_on", "img_normalize",
        "img_normalize_on", "img_resize", "img_resize_on", "img_rotate",
        "img_rotate_color", "img_rotate_on", "img_text_arrow", "img_text_box",
        "img_text_box_color", "img_text_color", "img_text_font", "img_text_font_dict",
        "img_text_gravity", "img_text_gravity_onoff", "img_text_inout", "img_text_on",
        "img_text_rotate", "img_vignette_color", "img_vignette_on", "l1_contrast",
        "l2_contrast", "l_border_color", "l_border_ns", "l_border_we",
        "l_bw_sepia", "l_clickL_crop", "l_clickR_crop", "l_compose_color",
        "l_crop_hint",
        "l_compose_preview", "l_custom_preview", "l_detail_bytes", "l_detail_format",
        "l_detail_output", "l_detail_path", "l_detail_pipeline", "l_detail_preview",
        "l_detail_size", "l_detail_subdir", "l_detail_tools", "l_enhance_v1",
        "l_enhance_v2", "l_exif_hint", "l_export_ext", "l_export_name",
        "l_export_path", "l_export_result", "l_file_dims", "l_file_path",
        "l_gif_info", "l_gif_param1", "l_gif_param2", "l_hint",
        "l_info_when_no_tool", "l_logo_XxY", "l_logo_dxdy", "l_logo_filename",
        "l_logo_preview", "l_logo_preview_pi", "l_normalize_channel", "l_pb",
        "l_preview_new", "l_preview_orig", "l_resize_x", "l_resize_y",
        "l_rotate_color", "l_text_color", "l_text_heght", "l_text_xy_x",
        "l_text_xy_y", "l_threshold", "l_vignette_color", "l_vignette_dx",
        "l_vignette_dy", "l_vignette_radius", "l_vignette_sigma", "live_preview",
        "localedir", "log_level", "main_paned", "normalize_channels",
        "palette_container", "panel_widgets", "pc_compose_preview", "pc_preview_new",
        "pc_preview_orig", "pi_compose_preview", "pi_logo_preview", "pi_preview_new",
        "pi_preview_orig", "preview_new_display", "preview_orig_display", "preview_paned",
        "preview_players", "preview_size_list", "progress_files", "progressbar",
        "progressbar_var", "rb1_bw", "rb1_contrast", "rb1_crop",
        "rb1_normalize", "rb2_bw", "rb2_contrast", "rb2_crop",
        "rb2_normalize", "rb3_bw", "rb3_crop", "rb_apply_dir",
        "rb_apply_file", "rb_compose_C", "rb_compose_E", "rb_compose_N",
        "rb_compose_S", "rb_compose_W", "rb_compose_bottom", "rb_compose_right",
        "rb_crop_C", "rb_crop_E", "rb_crop_N", "rb_crop_NE",
        "rb_crop_NW", "rb_crop_S", "rb_crop_SE", "rb_crop_SW",
        "rb_crop_W", "rb_logo_C", "rb_logo_E", "rb_logo_N",
        "rb_logo_NE", "rb_logo_NW", "rb_logo_S", "rb_logo_SE",
        "rb_logo_SW", "rb_logo_W", "rb_resize_1", "rb_resize_2",
        "rb_resize_3", "rb_resize_4", "rb_resize_5", "rb_rotate_180",
        "rb_rotate_270", "rb_rotate_90", "rb_rotate_own", "rb_text_C",
        "rb_text_E", "rb_text_N", "rb_text_NE", "rb_text_NW",
        "rb_text_S", "rb_text_SE", "rb_text_SW", "rb_text_W",
        "rb_text_in", "rb_text_out", "rb_text_rotate_0", "rb_text_rotate_180",
        "rb_text_rotate_270", "rb_text_rotate_90", "rb_text_rotate_own", "root",
        "root_actions", "section_gif", "stage_details", "start_time",
        "status_bar", "style", "t_activity", "t_command",
        "t_custom", "t_reference", "title_begin", "top_tabs",
        "validation", "validationfloat", "validationint", "var_enhance_mode",
        "var_enhance_v1", "var_enhance_v2", "var_gif_action", "var_gif_geometry",
        "var_gif_param1", "var_gif_param2", "var_gif_resize_mode", "var_web_preset",
        "var_web_value", "widget_actions", "widgets", "window_icon",
        "window_title",
    )

    def __init__(self):
        for slot in self.__slots__:
            setattr(self, slot, None)


app = App()


def init_variables():
    """Create the Tk variables backing every tool and export control."""
    app.preview_size_list = (
        "fit", "1:1",
        300, 350, 400, 450, 500, 550, 600, 650, 700, 800, 900, 1000,
        1200, 1400, 1600, 1800, 1920,
        "none",
    )
    app.PREVIEW_LOGO = 80 if app.OS == "Windows" else 100
    app.log_level = ttk.StringVar()  # E(rror), W(arning), M(essage)
    app.check_version = ttk.IntVar()  # allow to check new version
    app.export_same_as_source = ttk.IntVar()  # write next to the source image
    app.export_dir = ttk.StringVar()  # destination folder when not next to source
    app.export_name = ttk.StringVar(value="{name}")  # export file name pattern
    app.live_preview = ttk.IntVar(value=1)  # render enabled tools into Result pane
    app.file_dir_selector = ttk.IntVar()
    app.file_in_path = ttk.StringVar()  # fullpath original picture
    app.file_in_width = ttk.IntVar()  # width original picture
    app.file_in_height = ttk.IntVar()  # height original picture
    app.img_logo_on = ttk.IntVar()  # Logo
    app.file_logo_path = ttk.StringVar()  # fullpath logo file
    app.img_logo_gravity = ttk.StringVar()
    app.img_resize_on = ttk.IntVar()  # Resize
    app.img_resize = ttk.IntVar()  # (1, 2, 3, 4, 5)
    app.img_text_on = ttk.IntVar()  # Text
    app.img_text_gravity = ttk.StringVar()
    app.img_text_gravity_onoff = ttk.IntVar()
    app.img_text_font = ttk.StringVar()
    app.img_text_font_dict = {}  # dict with available fonts, from fonts()
    app.img_text_color = ttk.StringVar()
    app.img_text_box = ttk.IntVar()
    app.img_text_box_color = ttk.StringVar()
    app.img_text_inout = ttk.IntVar()  # Text inside or outside picture
    app.img_text_rotate = ttk.IntVar()
    app.img_text_arrow = ttk.IntVar()
    app.img_rotate_on = ttk.IntVar()  # Rotate
    app.img_rotate = ttk.IntVar()
    app.img_rotate_color = ttk.StringVar()
    app.img_crop_on = ttk.IntVar()  # Crop
    app.img_crop = ttk.IntVar()  # (1, 2, 3)
    app.img_crop_gravity = ttk.StringVar()
    app.img_border_on = ttk.IntVar()  # Border
    app.img_border_color = ttk.StringVar()
    app.img_normalize_on = ttk.IntVar()  # Normalize
    app.img_normalize = ttk.IntVar()  # (1,2,3)
    app.normalize_channels = (
        "None",
        "Red",
        "Green",
        "Blue",
        "Alpha",
        "Gray",
        "Cyan",
        "Magenta",
        "Yellow",
        "Black",
        "Opacity",
        "Index",
        "RGB",
        "RGBA",
        "CMYK",
        "CMYKA",
    )
    app.img_bw_on = ttk.IntVar()  # Black-white
    app.img_bw = ttk.IntVar()
    app.img_contrast_on = ttk.IntVar()  # Contrast
    app.img_contrast = ttk.IntVar()  # (1, 2)
    app.img_mirror_on = ttk.IntVar()  # Mirror
    app.img_mirror_flip = ttk.IntVar()  # (0, 1)
    app.img_mirror_flop = ttk.IntVar()  # (0, 1)
    app.contrast_selection = ("+5", "+4", "+3", "+2", "+1", "-1", "-2", "-3", "-4", "-5")
    app.img_custom_on = ttk.IntVar()  # Custom
    app.img_autoorient_on = ttk.IntVar()  # EXIF auto-orient
    app.img_enhance_on = ttk.IntVar()  # Sharpen / blur / saturate / gamma / brightness
    app.enhance_modes = convert_effects.ENHANCE_MODES
    app.var_enhance_mode = ttk.StringVar(value="unsharp")
    app.var_enhance_v1 = ttk.StringVar(value="1.0")
    app.var_enhance_v2 = ttk.StringVar(value="1.0")
    app.e_threshold = ttk.StringVar(value="50")
    app.img_exif_on = ttk.IntVar()
    app.img_vignette_on = ttk.IntVar()
    app.img_vignette_color = ttk.StringVar()
    app.img_compose_on = ttk.IntVar()  # Compose
    app.img_compose_file = ttk.StringVar()  # fullpath file for compose
    app.img_compose_right = ttk.IntVar()
    app.img_compose_autoresize = ttk.IntVar()
    app.img_compose_color = ttk.StringVar()
    app.img_compose_gravity = ttk.StringVar()
    app.var_gif_action = ttk.StringVar(value=gif_tools.GIF_ACTION_LABELS["trim_side_margins"])
    app.var_gif_param1 = ttk.StringVar(value="5")
    app.var_gif_param2 = ttk.StringVar(value="64")
    app.var_gif_resize_mode = ttk.StringVar(value="resize")
    app.var_gif_geometry = ttk.StringVar(value="50%")
    app.var_web_preset = ttk.StringVar(value="jpg_web")
    app.var_web_value = ttk.StringVar(value="300KB")
    app.progressbar_var = ttk.IntVar()
    app.progress_files = ttk.StringVar()
