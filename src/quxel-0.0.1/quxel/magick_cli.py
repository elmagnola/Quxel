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

Translate the enabled GUI tools into an equivalent ImageMagick command line,
so a pipeline prepared in quxel can be pasted into a terminal or a script.

Every function returns a list of argv tokens for the `magick` executable and
mirrors what convert_wand does (the ImageMagick backed path of the pipeline).
Text, logo and compose are approximations: the exact rendering there relies on
Wand's drawing API (font metrics, rotated baselines), which has no one to one
CLI spelling - the emitted options produce the same picture up to those
details.
"""

import logging
import shlex

import common

module_logger = logging.getLogger(__name__)

GRAVITY = {
    "NW": "NorthWest",
    "N": "North",
    "NE": "NorthEast",
    "W": "West",
    "C": "Center",
    "E": "East",
    "SW": "SouthWest",
    "S": "South",
    "SE": "SouthEast",
}

# A rough line box for the "text outside the picture" strip; the real height
# comes from Wand's font metrics.
TEXT_LINE_FACTOR = 1.35


def _number(value, default=0.0):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _plain(value):
    """Format a float without a trailing .0, so 5.0 becomes 5."""
    number = _number(value)
    if number == int(number):
        return str(int(number))
    return ("%.4f" % number).rstrip("0").rstrip(".")


def _gravity_name(name):
    """'north_west' / 'NW' / 'Center' -> ImageMagick spelling."""
    if name in GRAVITY:
        return GRAVITY[name]
    parts = str(name).replace("-", "_").split("_")
    return "".join(part.capitalize() for part in parts if part) or "NorthWest"


def executable(operating_system):
    return "magick.exe" if operating_system == "Windows" else "magick"


def build(file_in, file_out, options, operating_system="UNIX"):
    """Full argv: magick <input> <options...> <output>."""
    return [executable(operating_system), file_in or "<input>", *options, file_out or "<output>"]


def display(argv):
    """Shell-quoted one-liner for the clipboard."""
    return shlex.join(argv)


# ---------------------------------------------------------------- operations
def auto_orient_options():
    return ["-auto-orient"]


def crop_options(variant, entries, gravity, image_size):
    """Crop mirrors convert_common.crop, including the entry validation."""
    rect = common.resolve_crop_rect(variant, entries, image_size, gravity)
    if rect is None:
        return []
    left, top, right, bottom = rect
    return ["-crop", "%dx%d+%d+%d" % (right - left, bottom - top, left, top), "+repage"]


def resize_options(geometry):
    return ["-resize", str(geometry)] if geometry else []


def rotate_options(angle, color):
    return ["-background", color or "#FFFFFF", "-rotate", _plain(angle)]


def mirror_options(flip, flop):
    options = []
    if flip:
        options.append("-flip")
    if flop:
        options.append("-flop")
    return options


def border_options(color, we, ns):
    return ["-bordercolor", color or "#FFFFFF", "-border", "%sx%s" % (we, ns)]


def bw_options(variant, sepia):
    if variant == 1:
        return ["-colorspace", "Gray"]
    if variant == 2:
        return ["-sepia-tone", _plain(sepia) + "%"]
    return []


def threshold_options(percent):
    return ["-threshold", _plain(percent) + "%"]


def normalize_options(variant, channel):
    if variant == 1:
        if channel and channel != "None":
            return ["-alpha", "on", "-channel", channel, "-normalize", "+channel"]
        return ["-normalize"]
    return ["-auto-level"]


def contrast_options(variant, selection, black, white):
    """Contrast mirrors convert_wand.contrast.

    convert_wand feeds wand fractions of the pixel count; -contrast-stretch
    accepts percentages, which keeps the command independent of the image size
    the pipeline reaches at that point.
    """
    if variant == 1:
        black_point = _number(black)
        white_point = _number(white)
        # convert_wand zeroes a black point above 1 and drops a white point
        # above 1; below that both are fractions of the pixel count.
        if black_point > 1:
            black_point = 0.0
        if white_point > 1:
            white_point = black_point
        tokens = []
        for point in (black_point, white_point):
            if 0 < point <= 1:
                tokens.append(_plain(point * 100) + "%")
            else:
                tokens.append(_plain(point))
        return ["-contrast-stretch", "x".join(tokens)]
    steps = int(_number(selection))
    if not steps:
        return []
    return [("-contrast" if steps > 0 else "+contrast")] * abs(steps)


def enhance_options(mode, value1, value2):
    first = _number(value1)
    second = _number(value2)
    if mode == "unsharp":
        radius = max(0.0, first)
        sigma = second if second > 0 else max(radius, 1.0)
        return ["-unsharp", "%sx%s+1+0" % (_plain(radius), _plain(sigma))]
    if mode == "sharpen":
        return ["-sharpen", "%sx%s" % (_plain(max(0.0, first)), _plain(max(0.0, second)))]
    if mode == "blur":
        radius = max(0.0, first)
        sigma = second if second > 0 else radius
        return ["-gaussian-blur", "%sx%s" % (_plain(radius), _plain(sigma))]
    if mode == "saturate":
        return ["-modulate", "100,%s,100" % _plain(max(0.0, first if first else 100.0))]
    if mode == "gamma":
        return ["-gamma", _plain(max(0.1, min(5.0, first or 1.0)))]
    if mode == "brightness":
        return ["-modulate", "%s,100,100" % _plain(max(0.0, first if first else 100.0))]
    return []


def vignette_options(dx, dy, radius, sigma):
    """-vignette takes radius x sigma plus the inward x/y offsets."""
    return [
        "-vignette",
        "%sx%s+%s+%s" % (_plain(radius), _plain(sigma), _plain(dx), _plain(dy)),
    ]


def text_options(convert_data, image_size):
    """Approximation of convert_wand.text (font metrics are not reproduced)."""
    in_out = convert_data[1]
    own_angle = convert_data[2]
    angle = convert_data[3]
    text_color = convert_data[4]
    font = convert_data[5]
    text_size = int(_number(convert_data[6]))
    gravity_onoff = convert_data[7]
    gravity = convert_data[8]
    box = convert_data[9]
    box_color = convert_data[10]
    text_x = int(common.empty(convert_data[11]))
    text_y = int(common.empty(convert_data[12]))
    text_string = convert_data[13]
    image_width, image_height = image_size

    if not text_string:
        return []
    options = []
    gravity_common, new_x, new_y = common.gravitation(
        gravity, text_x, text_y, image_width, image_height
    )
    draw_gravity = gravity_common[1]
    if in_out == 0:
        if gravity_onoff == 0:
            draw_gravity = None
        if angle == -1:
            angle = common.empty(own_angle)
    else:
        background_color = box_color if box else "#FFFFFF"
        angle = 0
        new_x = 0
        new_y = 0
    if font:
        options += ["-font", font]
    if text_size:
        options += ["-pointsize", str(text_size)]
    options += ["-fill", text_color or "#000000"]
    if box and not in_out:
        options += ["-undercolor", box_color]
    if in_out:
        # Outside: grow the canvas by one text line and annotate it.
        line_height = max(1, int(text_size * TEXT_LINE_FACTOR))
        options += [
            "-background",
            background_color,
            "-gravity",
            _gravity_name(draw_gravity),
            "-splice",
            "0x%d" % line_height,
        ]
        options += ["-annotate", "+0+0", text_string]
    else:
        if draw_gravity:
            options += ["-gravity", _gravity_name(draw_gravity)]
        annotate = "+%d+%d" % (int(new_x), int(new_y))
        if angle:
            annotate = "%sx%s" % (_plain(angle), _plain(angle)) + annotate
        options += ["-annotate", annotate, text_string]
    return options


def logo_options(logo_path, coordinates, image_size):
    """Composite the logo at the coordinates crop_gravity resolves."""
    offset_x, offset_y, logo_width, logo_height, gravity = coordinates
    if not logo_path:
        return []
    left, top, _right, _bottom = common.crop_gravity(
        (offset_x, offset_y, logo_width, logo_height, gravity),
        image_size[0],
        image_size[1],
    )
    resize = ""
    if logo_width and logo_height:
        resize = " -resize %sx%s!" % (logo_width, logo_height)
    return [
        "(",
        logo_path,
        *shlex.split(resize),
        ")",
        "-gravity",
        "NorthWest",
        "-geometry",
        "+%d+%d" % (int(left), int(top)),
        "-composite",
    ]


def compose_options(compose_file, right, autoresize, color, gravity, compose_size, clone_size):
    """Join two pictures: -append/+append for autoresize, gravity padding otherwise."""
    if not compose_file:
        return []
    if autoresize:
        clone_width, clone_height = clone_size
        compose_width, compose_height = compose_size
        if right:
            factor = clone_height / compose_height if compose_height else 1
        else:
            factor = clone_width / compose_width if compose_width else 1
        resize = "%dx%d!" % (
            max(1, int(compose_width * factor)),
            max(1, int(compose_height * factor)),
        )
        return [
            "(",
            compose_file,
            "-resize",
            resize,
            ")",
            "+append" if right else "-append",
        ]
    return [
        compose_file,
        "-background",
        color or "#FFFFFF",
        "-gravity",
        _gravity_name(gravity if gravity else "C"),
        "+append" if right else "-append",
    ]


