# -*- coding: utf-8 -*-
# pylint: disable=bare-except

"""
Copyright (c) 2022-2026 Tomasz Łuczak, TeaM-TL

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
- preview - preview done by Wand
"""

import logging
import tempfile
import os
import os.path

try:
    from wand.drawing import Drawing
    from wand.image import Image
    from wand.version import fonts as fontsList

    WAND_TEXT = "Wand and ImageMagics found"
except:
    WAND_TEXT = "ImageMagick or Wand-py not found"

# my modules
import common

module_logger = logging.getLogger(__name__)
module_logger.info(WAND_TEXT)


# ------------------------------------ Common
def fonts_list():
    """list of available fonts"""
    return fontsList()


ANIMATED_FORMATS = {"GIF", "WEBP", "APNG", "MIFF", "TIFF"}


def make_clone(file_to_clone, color=None):
    """Open picture and make clone for processing.

    Animated images are coalesced so every frame is a full, independent canvas;
    otherwise delta frames would be transformed out of alignment.
    """
    if file_to_clone:
        with Image(filename=file_to_clone, background=color) as image:
            clone = image.clone()
            if len(clone.sequence) > 1:
                clone.coalesce()
                for frame in clone.sequence:
                    frame.dispose = "background"
            return clone
    return None


def save_close_clone(clone, file_out, exif=0):
    """Save clone in the format implied by file_out and close it."""
    if clone is None:
        module_logger.error(" Clone for %s is None", file_out)
        return
    extension = os.path.splitext(file_out)[1].lstrip(".").upper()
    target_format = (
        "JPEG" if extension in ("JPG", "JPEG") else extension
    ) if extension else clone.format
    if target_format not in ANIMATED_FORMATS and len(clone.sequence) > 1:
        with clone.sequence[0].clone() as first:
            first.format = target_format
            clone.sequence.clear()
            clone.sequence.append(first)
    for frame in clone.sequence:
        frame.format = target_format
    clone.format = target_format
    if not exif:
        clone.strip()
    with open(file_out, "wb") as file_handler:
        file_handler.write(clone.make_blob(format=target_format))
        module_logger.debug(" Save file: %s", file_out)
    clone.close()


# ------------------------------------ Converters
def pip(clone, logo, logo_data, image_height, image_width):
    """put picture on picture
    clone - clone of image for processing
    logo - filename of logo
    logo_data = offset_x, offset_y, width, height, gravitation
    original image size: image_height, image_width
    """
    if logo:
        if os.path.isfile(logo):
            with Image(filename=logo) as logo_img:
                with Drawing() as draw:
                    position = common.crop_gravity(logo_data, image_height, image_width)
                    draw.composite(
                        operator="over",
                        left=common.empty(position[0]),
                        top=common.empty(position[1]),
                        width=common.empty(logo_data[2]),
                        height=common.empty(logo_data[3]),
                        image=logo_img,
                    )
                    draw(clone)


def rotate(clone, angle, color):
    """rotate"""
    clone.rotate(angle, background=color)

    return clone


def mirror(clone, flip, flop):
    """mirror: flip and flop"""
    if flip:
        clone.flip()
    if flop:
        clone.flop()

    return clone


def border(clone, color, x, y):
    """border: color, x, y"""
    clone.border(color, common.empty(x), common.empty(y))

    return clone


def text(clone, convert_data):
    """add text into picture"""
    in_out = convert_data[1]
    own = convert_data[2]
    angle = convert_data[3]
    text_color = convert_data[4]
    font = convert_data[5]
    text_size = int(convert_data[6])
    gravity_onoff = convert_data[7]
    gravity = convert_data[8]
    box = convert_data[9]
    box_color = convert_data[10]
    text_x = int(common.empty(convert_data[11]))
    text_y = int(common.empty(convert_data[12]))
    text_string = convert_data[13]
    arrow = convert_data[14]

    image_width, image_height = clone.size

    if text_string:
        gravity_common, new_x, new_y = common.gravitation(
            gravity, text_x, text_y, image_width, image_height
        )
        draw_gravity = gravity_common[1]
        if in_out == 0:
            # inside
            if gravity_onoff == 0:
                draw_gravity = "forget"
            if angle == -1:
                angle = common.empty(own)
        else:
            # outside
            if box:
                backgroud_color = box_color
            else:
                backgroud_color = "#FFFFFF"
            angle = 0
            text_x = 0
            text_y = 0
        if arrow:
            if gravity_onoff == 0:
                gravity = "NW"

            arrow_coord_all = common.gravitation(
                gravity,
                text_x,
                text_y,
                image_width,
                image_height,
            )
            arrow_coord = (arrow_coord_all[1], arrow_coord_all[2])
            a, c, d, e, offset_x, offset_y = common.arrow_gravity(
                gravity, text_size, arrow_coord[0], arrow_coord[1]
            )
        else:
            offset_x = 0
            offset_y = 0
        text_x = int(int(text_x) + abs(offset_x))
        text_y = int(int(text_y) + abs(offset_y))
        draw = Drawing()
        if box and not in_out:
            draw.text_under_color = box_color
        draw.fill_color = text_color
        draw.font = font
        draw.font_size = common.empty(text_size)
        draw.gravity = draw_gravity
        if in_out == 0:
            # inside
            clone.annotate(
                text_string,
                draw,
                angle=common.empty(angle),
                left=common.empty(text_x),
                baseline=common.empty(text_y),
            )
            if arrow:
                if gravity_onoff == 0:
                    gravity = "NW"
                with Drawing() as draw_arrow:
                    draw_arrow.fill_color = text_color
                    draw_arrow.line(a, c)
                    draw_arrow.line(d, c)
                    draw_arrow.line(e, c)
                    draw_arrow(clone)
        else:
            # outside: stack one banner below this frame without mutating its
            # sequence (the caller processes frames individually)
            metrics = draw.get_font_metrics(clone, text_string, multiline=False)
            banner_height = int(metrics.text_height)
            with Image(
                width=image_width,
                height=banner_height,
                background=backgroud_color,
            ) as banner:
                banner.annotate(text_string, draw)
                with Image(
                    width=image_width,
                    height=image_height + banner_height,
                    background=backgroud_color,
                ) as canvas:
                    canvas.composite(clone, left=0, top=0)
                    canvas.composite(banner, left=0, top=image_height)
                    return canvas.clone()
    return clone


def bw(clone, bw_variant, sepia):
    """black and white or sepia"""
    if bw_variant == 1:
        # black-white
        clone.type = "grayscale"
    else:
        # sepia
        clone.sepia_tone(threshold=common.empty(sepia) / 100)

    return clone


def resize(clone, command):
    """resize picture"""
    clone.transform(crop="", resize=command)

    return clone


def normalize(clone, normalize_variant, channel):
    """normalize levels of colors"""
    if normalize_variant == 1:
        if channel != "None":
            clone.alpha_channel = True
            clone.normalize(channel=channel)
        else:
            clone.normalize()
    else:
        clone.auto_level()

    return clone


def contrast(clone, contrast_variant, selection, black, white):
    """normalize levels of colors"""
    if int(contrast_variant) == 1:
        black_point = float(black or 0)
        white_point = float(white or 0)
        if black_point > 1:
            black_point = 0.0
        if white_point > 1:
            white_point = black_point
        clone.contrast_stretch(black_point=black_point, white_point=white_point)
    else:
        if int(selection) != 0:
            if int(selection) > 0:
                sharpen = True
            else:
                sharpen = False
            iteration = 0
            while iteration < abs(int(selection)):
                iteration += 1
                clone.contrast(sharpen=sharpen)

    return clone


def crop(clone, coordinates):
    """Crop to the absolute rectangle (left, top, right, bottom)."""
    clone.crop(
        left=coordinates[0],
        top=coordinates[1],
        right=coordinates[2],
        bottom=coordinates[3],
    )

    return clone


def vignette(clone, dx, dy, radius, sigma):
    """add vignette into picture
    clone - clone of image for processing
    dx, dy - offset from border
    radius - radius of Gaussian blur
    sigma - standard deviation for Gaussian blur
    color - color of corners
    """
    clone.vignette(
        radius=common.empty(radius),
        sigma=common.empty(sigma),
        x=common.empty(dx),
        y=common.empty(dy),
    )

    return clone


def compose(clone, compose_file, right, autoresize, color, gravity):
    """Join one frame with compose_file, returning a single combined frame."""
    if not os.path.exists(compose_file):
        module_logger.warning(" Conversion: compose - missing file to compose")
        return clone
    with Image(filename=compose_file) as compose_image:
        position_1, position_2, new_size, resize_factor = common.compose_calculation(
            clone.size,
            compose_image.size,
            autoresize,
            right,
            gravity,
        )
        if autoresize:
            resize_value = "%dx%d" % (
                max(1, int(compose_image.width * resize_factor)),
                max(1, int(compose_image.height * resize_factor)),
            )
            compose_image.transform(crop="", resize=resize_value)
            left = position_1[0] if right else position_1[1]
            top = position_1[1] if right else position_1[0]
        else:
            left = position_1[0] if right else position_1[1]
            top = position_1[1] if right else position_1[0]
        with Image(width=new_size[0], height=new_size[1], background=color) as canvas:
            canvas.composite(clone, left=left, top=top)
            canvas.composite(compose_image, left=position_2[0], top=position_2[1])
            return canvas.clone()


# ------------------------------------ Preview
def preview(file_in, size, coord=""):
    """
    preview generation by Wand
    file_in - fullname image file
    size - required size of image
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
            width, height = clone.size
            if size:
                resize(clone, str(size) + "x" + str(size))
            preview_width, preview_height = clone.size
            # coord is in original-image pixels; scale it to preview pixels
            if len(coord) == 4:
                scale_x = preview_width / width
                scale_y = preview_height / height
                left_top = (int(coord[0] * scale_x), int(coord[1] * scale_y))
                left_bottom = (int(coord[0] * scale_x), int(coord[3] * scale_y))
                right_top = (int(coord[2] * scale_x), int(coord[1] * scale_y))
                right_bottom = (int(coord[2] * scale_x), int(coord[3] * scale_y))
                with Drawing() as draw:
                    draw.stroke_color = "#FFFF00"
                    draw.stroke_width = 2
                    draw.line(left_top, right_top)
                    draw.line(left_top, left_bottom)
                    draw.line(left_bottom, right_bottom)
                    draw.line(right_top, right_bottom)
                    draw(clone)
            file_preview = os.path.join(tempfile.gettempdir(), "quxel_preview.png")
            save_close_clone(clone, file_preview)
            result = {
                "filename": common.spacja(file_preview),
                "size": filesize,
                "width": str(width),
                "height": str(height),
                "preview_width": str(preview_width),
                "preview_height": str(preview_height),
            }
    return result


