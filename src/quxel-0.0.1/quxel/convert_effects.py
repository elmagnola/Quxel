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

Additional conversion operations shared by the Wand and Pillow backends:
- auto_orient - apply EXIF orientation
- threshold - black/white threshold
- enhance - unsharp mask, sharpen, gaussian blur, saturation, gamma, brightness
"""

import logging

from PIL import ImageEnhance, ImageFilter, ImageOps

module_logger = logging.getLogger(__name__)

ENHANCE_MODES = ("unsharp", "sharpen", "blur", "saturate", "gamma", "brightness")


def _num(value, default=0.0):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def auto_orient(clone, set_pillow):
    """Apply EXIF orientation tag; returns the (possibly new) image."""
    if clone is None:
        return None
    if set_pillow:
        return ImageOps.exif_transpose(clone)
    clone.auto_orient()
    return clone


def threshold(clone, percent, set_pillow):
    """Convert to black/white using percent (0..100) as the cut-off."""
    if clone is None:
        return None
    level = max(0.0, min(1.0, _num(percent, 50) / 100.0))
    if set_pillow:
        gray = clone.convert("L")
        cutoff = int(round(level * 255))
        return gray.point(lambda pixel: 255 if pixel >= cutoff else 0)
    clone.threshold(threshold=level)
    return clone


def enhance(clone, mode, value1, value2, set_pillow):
    """Apply a single parametric enhancement to clone; returns the image."""
    if clone is None:
        return None
    first = _num(value1)
    second = _num(value2)
    if set_pillow:
        return _enhance_pillow(clone, mode, first, second)
    return _enhance_wand(clone, mode, first, second)


def _enhance_wand(clone, mode, first, second):
    if mode == "unsharp":
        radius = max(0.0, first)
        sigma = second if second > 0 else max(radius, 1.0)
        clone.unsharp_mask(radius=radius, sigma=sigma, amount=1.0, threshold=0.0)
    elif mode == "sharpen":
        clone.sharpen(radius=max(0.0, first), sigma=max(0.0, second))
    elif mode == "blur":
        radius = max(0.0, first)
        sigma = second if second > 0 else radius
        clone.gaussian_blur(radius=radius, sigma=sigma)
    elif mode == "saturate":
        clone.modulate(saturation=max(0.0, first if first else 100.0))
    elif mode == "gamma":
        clone.gamma(adjustment_value=max(0.1, min(5.0, first or 1.0)))
    elif mode == "brightness":
        clone.modulate(brightness=max(0.0, first if first else 100.0))
    else:
        module_logger.warning("Unknown enhance mode: %s", mode)
    return clone


def _enhance_pillow(clone, mode, first, second):
    if mode == "unsharp":
        radius = max(0.0, first)
        percent = int(round((second if second else 100.0) * 100))
        return clone.filter(ImageFilter.UnsharpMask(radius=radius, percent=percent, threshold=0))
    if mode == "sharpen":
        radius = max(0.0, first)
        if radius > 0:
            return clone.filter(ImageFilter.UnsharpMask(radius=radius, percent=100, threshold=0))
        return clone.filter(ImageFilter.SHARPEN)
    if mode == "blur":
        radius = max(0.0, first)
        return clone.filter(ImageFilter.GaussianBlur(radius=radius))
    if mode == "saturate":
        return ImageEnhance.Color(clone).enhance(max(0.0, first if first else 100.0) / 100.0)
    if mode == "gamma":
        gamma = max(0.1, min(5.0, first or 1.0))
        lut = [int(round(255 * ((i / 255.0) ** (1.0 / gamma)))) for i in range(256)]
        return clone.point(lut * len(clone.getbands()))
    if mode == "brightness":
        return ImageEnhance.Brightness(clone).enhance(max(0.0, first if first else 100.0) / 100.0)
    module_logger.warning("Unknown enhance mode: %s", mode)
    return clone
