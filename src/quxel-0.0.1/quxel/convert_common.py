# -*- coding: utf-8 -*-
# pylint: disable=bare-except

"""
Copyright (c) 2024-2026 Tomasz Łuczak, TeaM-TL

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
- fonts_list - fonts list
- display_image - display image
- get_image_size - identify picture: width and height
- preview - preview image
- make_clone
- save_close_clone
- rotate
- mirror
- resize
- border
- nornalize
- bw
- contrast
- crop
- text
- compose
"""

import logging
import os.path
import os
import time
from PIL import Image as PIL_Image

try:
    from wand.image import Image as Wand_Image
    from wand.display import display

    WAND_TEXT = "Wand found"
except:
    WAND_TEXT = "ImageMagick or Wand-py not found"

import convert_pillow
import convert_wand
import convert_effects

import common

module_logger = logging.getLogger(__name__)
module_logger.info(WAND_TEXT)


# ------------------------------------ Common
def run_operation(clone, operation, set_pillow):
    """Apply operation to every frame of clone, preserving animation timing.

    Wand Image methods and Pillow Image.copy() operate on one frame only, so
    animated sources must be processed frame by frame and reassembled.
    """
    if clone is None:
        return None
    if set_pillow:
        if isinstance(clone, convert_pillow.PillowFrames):
            # Operations that decline to run (e.g. unsupported sepia) return
            # None; keep the original frame so the animation stays intact.
            frames = [operation(frame) or frame for frame in clone.images]
            return convert_pillow.PillowFrames(frames, clone.durations, clone.loop)
        return operation(clone) or clone
    if len(clone.sequence) <= 1:
        return operation(clone) or clone
    result = Wand_Image()
    try:
        from wand.image import library as wand_library

        # Read iterations through libmagick: Image.loop raises a stale pending
        # exception when the source wand is itself a freshly assembled result.
        loop = int(wand_library.MagickGetImageIterations(clone.wand))
        for frame in clone.sequence:
            with frame.clone() as single:
                piece = operation(single) or single
                for out_frame in piece.sequence:
                    out_frame.delay = frame.delay
                    out_frame.dispose = frame.dispose
                    result.sequence.append(out_frame)
        # Appending to an empty wand leaves an ignored iterator error behind;
        # clear it so later property reads do not raise.
        result.get_exception()
        result.loop = loop
        return result
    except Exception:
        result.close()
        raise


def display_image(file_to_display, set_pillow):
    """display image"""
    module_logger.info(" Display file: %s", file_to_display)
    start_time = time.time()
    result = None
    if file_to_display:
        if os.path.isfile(file_to_display):
            try:
                if set_pillow:
                    with PIL_Image.open(file_to_display) as image:
                        image.show()
                else:
                    x11 = os.getenv("DISPLAY")
                    with Wand_Image(filename=file_to_display) as image:
                        display(image, server_name=x11)
                result = "OK"
            except:
                module_logger.error(
                    "Display_image: Error display file: %s", file_to_display
                )
        else:
            module_logger.error("Display_image: file not found: %s", file_to_display)
    else:
        module_logger.error("Display_image: file is None")
    module_logger.info("Display_image: %ss", str(time.time() - start_time))

    return result


def get_image_size(file_in, is_pillow):
    """
    identify width and height of picture
    input: file name
    output: size (width, height)
    """
    start_time = time.time()
    size = (0, 0)
    if file_in:
        if os.path.isfile(file_in):
            try:
                if is_pillow:
                    with PIL_Image.open(file_in) as image:
                        size = image.size
                else:
                    with Wand_Image(filename=file_in) as image:
                        size = image.size
            except:
                module_logger.error("get_image_size: error read file: %s", file_in)
        else:
            module_logger.error("get_image_size: file not found: %s", file_in)
    else:
        module_logger.error("get_image_size: file is None")

    module_logger.info("get_image_size: %ss", str(time.time() - start_time))
    return size


# ------------------------------------ Common
def fonts_list(set_pillow):
    """list of available fonts"""
    start_time = time.time()
    if set_pillow:
        result = convert_pillow.fonts_list()
    else:
        result = convert_wand.fonts_list()
    module_logger.info("Get fonts list: %ss", str(time.time() - start_time))
    return result


def make_clone(file_to_clone, set_pillow, color=None):
    """open picture and make clone for processing"""
    start_time = time.time()
    if set_pillow:
        result = convert_pillow.make_clone(file_to_clone, color)
    else:
        result = convert_wand.make_clone(file_to_clone, color)
    module_logger.info("Make clone: %ss", str(time.time() - start_time))
    return result


def save_close_clone(clone, file_out, exif_on, set_pillow):
    """save_close_clone"""
    if clone:
        start_time = time.time()
        if set_pillow:
            convert_pillow.save_close_clone(clone, file_out, exif_on)
        else:
            convert_wand.save_close_clone(clone, file_out, exif_on)
        module_logger.info("Save clone: %ss", str(time.time() - start_time))


# ------------------------------------ Converters
def _apply(name, clone, frame_op, set_pillow):
    """Run a single-frame operation across every frame of clone."""
    start_time = time.time()
    result = run_operation(clone, frame_op, set_pillow)
    module_logger.info("%s: %ss", name, str(time.time() - start_time))
    return result


def pip(clone, logo, logo_data, image_height, image_width, set_pillow):
    """put picture on picture (logo)"""
    op = (
        lambda frame: convert_pillow.pip(frame, logo, logo_data, image_height, image_width)
        if set_pillow
        else convert_wand.pip(frame, logo, logo_data, image_height, image_width)
    )
    return _apply("PIP", clone, op, set_pillow)


def rotate(clone, angle, color, angle_own, set_pillow):
    """rotate"""
    if angle == 0:
        angle = common.empty(angle_own)
        if angle == 0:
            color = None
    else:
        color = None
    op = (
        lambda frame: convert_pillow.rotate(frame, angle, color)
        if set_pillow
        else convert_wand.rotate(frame, angle, color)
    )
    return _apply("Rotate", clone, op, set_pillow)


def mirror(clone, flip, flop, set_pillow):
    """mirror: flip and flop"""
    op = (
        lambda frame: convert_pillow.mirror(frame, flip, flop)
        if set_pillow
        else convert_wand.mirror(frame, flip, flop)
    )
    return _apply("Mirror", clone, op, set_pillow)


def border(clone, color, x, y, set_pillow):
    """add border"""
    op = (
        lambda frame: convert_pillow.border(frame, color, x, y)
        if set_pillow
        else convert_wand.border(frame, color, x, y)
    )
    return _apply("Border", clone, op, set_pillow)


def text(clone, convert_data, set_pillow):
    """add text"""
    op = (
        lambda frame: convert_pillow.text(frame, convert_data)
        if set_pillow
        else convert_wand.text(frame, convert_data)
    )
    return _apply("Text", clone, op, set_pillow)


def bw(clone, bw_variant, sepia, set_pillow):
    """black and white or sepia"""
    op = (
        lambda frame: convert_pillow.bw(frame, bw_variant, sepia)
        if set_pillow
        else convert_wand.bw(frame, bw_variant, sepia)
    )
    return _apply("Black-white/sepia", clone, op, set_pillow)


def resize(clone, command, set_pillow):
    """resize picture"""
    op = (
        lambda frame: convert_pillow.resize(frame, command)
        if set_pillow
        else convert_wand.resize(frame, command)
    )
    return _apply("Resize", clone, op, set_pillow)


def normalize(clone, normalize_variant, channel, set_pillow):
    """normalize levels of colors"""
    op = (
        lambda frame: convert_pillow.normalize(frame, normalize_variant, channel)
        if set_pillow
        else convert_wand.normalize(frame, normalize_variant, channel)
    )
    return _apply("Normalize", clone, op, set_pillow)


def contrast(clone, contrast_variant, selection, black, white, set_pillow):
    """contrast or contrast stretching"""
    if black == "" or black is None:
        black = 0
    if white == "" or white is None:
        white = 0
    op = (
        lambda frame: convert_pillow.contrast(frame, contrast_variant, selection, black, white)
        if set_pillow
        else convert_wand.contrast(frame, contrast_variant, selection, black, white)
    )
    return _apply("Contrast", clone, op, set_pillow)


def crop(file_in, clone, crop_variant, gravity, entries, set_pillow):
    """Crop to the resolved rectangle, applied to every frame."""
    rect = common.resolve_crop_rect(
        crop_variant, entries, get_image_size(file_in, set_pillow), gravity
    )
    if rect is None:
        return clone
    op = (
        lambda frame: convert_pillow.crop(frame, rect)
        if set_pillow
        else convert_wand.crop(frame, rect)
    )
    return _apply("Crop", clone, op, set_pillow)


def vignette(clone, dx, dy, radius, sigma, set_pillow):
    """add vignette (Wand/ImageMagick only)"""
    if set_pillow:
        module_logger.info("Vignette doesn't work with Pillow yet")
        return clone
    return _apply(
        "Vignette",
        clone,
        lambda frame: convert_wand.vignette(frame, dx, dy, radius, sigma),
        set_pillow,
    )


def compose(clone, compose_file, right, autoresize, color, gravity, set_pillow):
    """join two pictures"""
    op = (
        lambda frame: convert_pillow.compose(frame, compose_file, right, autoresize, color, gravity)
        if set_pillow
        else convert_wand.compose(frame, compose_file, right, autoresize, color, gravity)
    )
    return _apply("Compose", clone, op, set_pillow)


# ------------------------------------ Additional effects
def auto_orient(clone, set_pillow):
    """apply EXIF orientation"""
    return _apply(
        "Auto-orient", clone, lambda frame: convert_effects.auto_orient(frame, set_pillow), set_pillow
    )


def threshold(clone, percent, set_pillow):
    """black/white threshold"""
    return _apply(
        "Threshold", clone, lambda frame: convert_effects.threshold(frame, percent, set_pillow), set_pillow
    )


def enhance(clone, mode, value1, value2, set_pillow):
    """sharpen, blur, saturate, gamma or brightness"""
    return _apply(
        "Enhance (%s)" % mode,
        clone,
        lambda frame: convert_effects.enhance(frame, mode, value1, value2, set_pillow),
        set_pillow,
    )


# ------------------------------------ Preview
def preview(file_logo, size, set_pillow, coord=""):
    """preview"""
    start_time = time.time()

    if set_pillow:
        result = convert_pillow.preview(file_logo, size, coord)
    else:
        result = convert_wand.preview(file_logo, size, coord)
    if result is None:
        result = {
            "filename": None,
            "size": "0",
            "width": "0",
            "height": "0",
            "preview_width": "0",
            "preview_height": "0",
        }
    module_logger.info("preview: %s s", str(time.time() - start_time))
    return result


