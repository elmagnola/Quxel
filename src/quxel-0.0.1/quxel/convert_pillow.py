# -*- coding: utf-8 -*-
# pylint: disable=bare-except

"""
Copyright (c) 2024-2025 Tomasz Łuczak, TeaM-TL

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

Info
- fonts_list - get list of available fonts
Common
- make_clone - open origal picture and make clone for processing
- save_close_clone - save clone into file and close clone
Converters
- pip - picture in picture, for inserting logo
- rotate - rotate picture
- mirror - mirroring picture
- border - add border to picture
- text - add text into picture
- bw - black and white or sepia
- resize - resize picture
- normalize - normalize levels
- contrast - modify contrast
- crop - crop picture
- vignete - add vignete into picture
- compose - join two pictures
- preview - preview done by Pillow
"""

import logging
import tempfile
import os
import os.path
from PIL import Image, ImageDraw, ImageOps, ImageFont

from find_system_fonts_filename import (
    get_system_fonts_filename,
    FindSystemFontsFilenameException,
)

# my modules
import common

module_logger = logging.getLogger(__name__)


ANIMATED_EXTENSIONS = {".gif", ".webp", ".apng"}


class PillowFrames:
    """An in-memory frame sequence with the animation's timing."""

    def __init__(self, images, durations=None, loop=0):
        self.images = images
        self.durations = durations or [100] * len(images)
        self.loop = loop

    @property
    def size(self):
        return self.images[0].size

    @property
    def width(self):
        return self.images[0].width

    @property
    def height(self):
        return self.images[0].height

    @property
    def mode(self):
        return self.images[0].mode

    def close(self):
        for frame in self.images:
            frame.close()


# ------------------------------------ Common
def version():
    """version of PIL"""
    return Image.__version__


def fonts_list():
    """list of available fonts"""
    try:
        fonts_filename = get_system_fonts_filename()
        module_logger.debug("Get fonts list from system")
    except FindSystemFontsFilenameException:
        # Deal with the exception
        module_logger.error("Errort to get fonts list from system")
        fonts_filename = None
    if fonts_filename is not None:
        result = []
        for item in fonts_filename:
            result.append(item)
        result.sort()
    else:
        result = "Arial"
    return result


def make_clone(file_to_clone, color=None):
    """Open picture into a single image or a PillowFrames sequence."""
    if not file_to_clone:
        return None
    try:
        with Image.open(file_to_clone) as image:
            if not getattr(image, "is_animated", False):
                return image.copy()
            images = []
            durations = []
            loop = image.info.get("loop", 0)
            for index in range(image.n_frames):
                image.seek(index)
                # Normalise palette frames so all Pillow operations work.
                images.append(image.convert("RGBA"))
                durations.append(image.info.get("duration") or 100)
            return PillowFrames(images, durations, loop)
    except Exception as error_detail:
        module_logger.debug(" Cannot identify image %s: %s", file_to_clone, error_detail)
        return None


def save_close_clone(clone, file_out, exif=0):
    """Save clone in the format implied by file_out and close it."""
    if clone is None:
        module_logger.error(" Clone for %s is None", file_out)
        return
    extension = os.path.splitext(file_out)[1].lower()
    frames = clone.images if isinstance(clone, PillowFrames) else [clone]
    try:
        module_logger.debug(" Save file: %s", file_out)
        if extension in ANIMATED_EXTENSIONS and len(frames) > 1:
            first = frames[0].convert("RGBA")
            rest = [frame.convert("RGBA") for frame in frames[1:]]
            durations = clone.durations if isinstance(clone, PillowFrames) else None
            loop = clone.loop if isinstance(clone, PillowFrames) else 0
            first.save(
                file_out,
                save_all=True,
                append_images=rest,
                duration=durations,
                loop=loop,
            )
            if first is not frames[0]:
                first.close()
            for frame in rest:
                frame.close()
        else:
            image = frames[0]
            if extension in (".jpg", ".jpeg") and image.mode not in ("RGB", "L"):
                image = image.convert("RGB")
            options = {}
            if exif and "exif" in image.info:
                options["exif"] = image.info["exif"]
            image.save(file_out, **options)
    finally:
        clone.close()


# ------------------------------------ Converters
def pip(clone, logo, logo_data, image_height, image_width):
    """put picture on picture
    clone - clone of image for processing
    logo - filename of logo
    logo_data = offset_x, offset_y, width, height, gravitation
    original image size: image_height, image_width
    """
    result = None
    if clone:
        if os.path.isfile(logo):
            position = common.crop_gravity(logo_data, image_height, image_width)
            logo_left = common.empty(position[0])
            logo_top = common.empty(position[1])
            logo_width = common.empty(logo_data[2])
            logo_height = common.empty(logo_data[3])

            with Image.open(logo) as logo_image:
                logo_size = str(logo_width) + "x" + str(logo_height)
                logo_image = resize(logo_image, logo_size)
                clone.paste(logo_image, (logo_left, logo_top))
                result = clone
    return result


def rotate(clone, angle, color):
    """rotate"""
    if clone:
        return clone.rotate(angle=angle, fillcolor=color, expand=True)
    else:
        module_logger.error(" Clone is None")
        result = None


def mirror(clone, flip, flop):
    """mirror: flip and flop"""
    if clone:
        result = clone
        if flip:
            # result = clone.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
            result = ImageOps.flip(clone)
        if flop:
            # result = result.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            result = ImageOps.mirror(result)
        module_logger.debug(" Conversion: mirror")
    else:
        module_logger.error(" Clone is None")
        result = None
    return result


def border(clone, color, x, y):
    """border: color, x, y"""
    if clone:
        result = ImageOps.expand(clone, (int(x), int(y)), color)
        module_logger.debug("Conversion: border")
    else:
        module_logger.error(" Clone is None")
        result = None
    return result


def text(clone, convert_data):
    """add text into picture"""
    if clone:
        in_out = convert_data[1]
        own = convert_data[2]
        angle = convert_data[3]
        angle = 0
        text_color = convert_data[4]
        font = convert_data[5]
        text_size = int(convert_data[6])
        gravity_onoff = convert_data[7]
        gravity = convert_data[8]
        box = convert_data[9]
        box = 0
        box_color = convert_data[10]
        text_x = int(common.empty(convert_data[11]))
        text_y = int(common.empty(convert_data[12]))
        text_string = convert_data[13]
        arrow = convert_data[14]

        image_width, image_height = clone.size
        font = ImageFont.truetype(font, text_size)

        result = clone
        if text_string:
            if in_out == 0:
                # inside
                if gravity_onoff == 0:
                    draw_gravity = "lt"
                else:
                    gravity_common, text_x, text_y = common.gravitation(
                        gravity, text_x, text_y, image_width, image_height
                    )
                    draw_gravity = gravity_common[0]
                draw_text = ImageDraw.Draw(clone)
                if arrow:
                    if gravity_onoff == 0:
                        gravity = "NW"
                    a, c, d, e, offset_x, offset_y = common.arrow_gravity(
                        gravity, text_size, text_x, text_y
                    )
                    draw_text.line([a, c], fill=text_color, width=2)
                    draw_text.line([d, c], fill=text_color, width=2)
                    draw_text.line([e, c], fill=text_color, width=2)
                else:
                    offset_x = 0
                    offset_y = 0
                draw_text.text(
                    (text_x + offset_x, text_y + offset_y),
                    text_string,
                    fill=text_color,
                    font=font,
                    anchor=draw_gravity,
                )
                result = clone
                module_logger.debug(" Conversion: text inside")
            else:
                # outside
                left, top, right, bottom = font.getbbox(text_string)
                match gravity:
                    case "W":
                        text_x = 0
                        draw_gravity = "lt"
                    case "C":
                        text_x = image_width / 2
                        draw_gravity = "mt"
                    case "E":
                        text_x = image_width
                        draw_gravity = "rt"
                    case _:
                        text_x = 0
                        draw_gravity = "lt"
                image_text = Image.new("RGB", (image_width, bottom), box_color)
                draw_outside_text = ImageDraw.Draw(image_text)
                draw_outside_text.text(
                    (text_x, top / 2),
                    text_string,
                    fill=text_color,
                    font=font,
                    anchor=draw_gravity,
                )
                image_outside = Image.new("RGB", (image_width, image_height + bottom))
                image_outside.paste(clone)
                image_outside.paste(image_text, (0, image_height))
                result = image_outside
                module_logger.debug(" Conversion: text outside")

            module_logger.debug(" Conversion: text")
    else:
        result = None
    return result


def bw(clone, bw_variant, sepia):
    """black and white or sepia"""
    if clone:
        if bw_variant == 1:
            # black-white
            result = ImageOps.grayscale(clone)
        else:
            module_logger.warning(
                "Black-white/sepia not available for PILLOW, install ImageMagick"
            )
            result = None
        module_logger.debug(" Conversion: black-white/sepia %s", str(bw_variant))
    else:
        module_logger.error(" Clone is None")
        result = None
    return result


def resize(clone, size):
    """resize picture"""
    if clone:
        image_width, image_height = clone.size
        if "x" in size:
            width, height = size.split("x")
            width = int(width)
            height = int(height)

            max_size = max(width, height)

            ratio = 1
            if width > height:
                final_width, final_height = (
                    max_size,
                    int(image_height * (max_size / image_width)),
                )
                if final_height > height:
                    ratio = height / final_height
            elif width < height:
                final_width, final_height = (
                    int(image_width * (max_size / image_height)),
                    max_size,
                )
                if final_width > width:
                    ratio = width / final_width
            else:
                final_width, final_height = (max_size, max_size)
            final_width = int(final_width * ratio)
            final_height = int(final_height * ratio)
        else:
            max_size = int(size.split("%")[0])
            final_width = max_size * image_width / 100
            final_height = max_size * image_height / 100

        result = clone.resize((int(final_width), int(final_height)))
        module_logger.debug(
            " Conversion: resize %s x %s", str(final_width), str(final_height)
        )
    else:
        module_logger.error(" Clone is None")
        result = None
    return result


def _with_rgb_op(image, operation):
    """Run an RGB-only Pillow operation while keeping any alpha channel."""
    if "A" not in image.getbands():
        return operation(image)
    alpha = image.getchannel("A")
    result = operation(image.convert("RGB"))
    result.putalpha(alpha)
    return result


def normalize(clone, normalize_variant, channel):
    """normalize levels of colors"""
    if not clone:
        module_logger.error(" Clone is None")
        return None
    if normalize_variant == 1:
        result = _with_rgb_op(clone, ImageOps.autocontrast)
    else:
        result = _with_rgb_op(clone, ImageOps.equalize)
    module_logger.debug(" Conversion: normalize %s", str(normalize_variant))
    return result


def contrast(clone, contrast_variant, selection, black, white):
    """contrast stretching"""
    if not clone:
        module_logger.error(" Clone is None")
        return None
    if int(contrast_variant) == 1:
        black = min(float(black), 100)
        white = min(float(white), 100)
        return _with_rgb_op(
            clone, lambda image: ImageOps.autocontrast(image, (black, white))
        )
    return clone


def crop(clone, coordinates):
    """
    crop picture
    entries are as dictionary
    """
    if clone:
        left = coordinates[0]
        top = coordinates[1]
        right = coordinates[2]
        bottom = coordinates[3]
        result = clone.crop((left, top, right, bottom))
    else:
        module_logger.error(" Clone is None")
        result = None
    return result


def vignette(clone, dx, dy, radius, sigma):
    """add vignette into picture
    clone - clone of image for processing
    dx, dy - offset from border
    radius - radius of Gaussian blur
    sigma - standard deviation for Gaussian blur
    color - color of corners
    """

    module_logger.warning("vigette not available for PILLOW, install ImageMagick")


def compose(clone, compose_file, right, autoresize, color, gravity):
    """join two pictures
    clone - clone of image for processing
    compose_file - file to join
    right - join on right or bottom side
    autoresize - autoresize picture or not
    color - color to fill gap if no autoresize
    gravity - position if no autoresize
    """
    result = None
    if clone:
        if os.path.exists(compose_file):
            with Image.open(compose_file) as compose_image:
                position_1, position_2, new_size, resize_factor = (
                    common.compose_calculation(
                        clone.size, compose_image.size, autoresize, right, gravity
                    )
                )
                position_x1, position_y1 = position_1
                image_new = Image.new("RGB", new_size, color)
                if not right:
                    position_1 = (position_y1, position_x1)
                image_new.paste(clone, position_1)
                if autoresize == 1 and resize_factor != 1:
                    if right:
                        result_height = clone.height
                        result_width = int(compose_image.width * resize_factor)
                    else:
                        result_width = clone.width
                        result_height = int(compose_image.height * resize_factor)
                    compose_image = compose_image.resize((result_width, result_height))
                image_new.paste(compose_image, position_2)
                result = image_new
        else:
            module_logger.warning(" Conversion: compose - missing file to compose")
    else:
        module_logger.error(" Clone is None")
        result = None
    return result


# ------------------------------------ Preview
def preview(file_in, max_size, coord=""):
    """
    preview generation by Pillow
    file_in - fullname image file
    max_size - required size of image
    coord - coordinates for crop
    --
    return:
    - filename - path to PNG file (alpha preserved)
    - file size
    - width and height
    """

    result = None
    if file_in:
        if os.path.isfile(file_in):
            filesize = common.humansize(os.path.getsize(file_in))
            clone = make_clone(file_in)
            if clone:
                if isinstance(clone, PillowFrames):
                    clone = clone.images[0].copy()
                if clone.mode not in ("RGB", "RGBA"):
                    clone = clone.convert("RGBA")
                width, height = clone.size
                if max_size:
                    if width > height:
                        size = (max_size, max(1, int(height * (max_size / width))))
                    elif width < height:
                        size = (max(1, int(width * (max_size / height))), max_size)
                    else:
                        size = (max_size, max_size)
                    clone = clone.resize(size)
                preview_width, preview_height = clone.size
                # coord is in original-image pixels; scale it to preview pixels
                if len(coord) == 4:
                    scale_x = preview_width / width
                    scale_y = preview_height / height
                    left_top = (int(coord[0] * scale_x), int(coord[1] * scale_y))
                    right_bottom = (int(coord[2] * scale_x), int(coord[3] * scale_y))
                    if left_top[0] < right_bottom[0] and left_top[1] < right_bottom[1]:
                        draw = ImageDraw.Draw(clone)
                        draw.rectangle(
                            (left_top, right_bottom), outline="#FFFF00", width=2
                        )
                file_preview = os.path.join(
                    tempfile.gettempdir(), "quxel_preview.png"
                )
                save_close_clone(clone, file_preview)
                result = {
                    "filename": common.spacja(file_preview),
                    "size": filesize,
                    "width": str(width),
                    "height": str(height),
                    "preview_width": str(preview_width),
                    "preview_height": str(preview_height),
                }
            else:
                result = None
    return result


