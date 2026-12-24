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

Animated preview support: Tk's own PhotoImage cannot be told to loop, so GIF
frames are decoded once with Pillow, scaled to the preview size and cycled on
the canvas with a single `after` timer per preview pane.
"""

import logging
import math

from PIL import Image as PIL_Image, ImageDraw, ImageTk
from tkinter import TclError

module_logger = logging.getLogger(__name__)

# Decoded frames are held as RGBA bitmaps; keep the footprint of a looping
# preview bounded instead of letting a huge GIF eat hundreds of megabytes.
ANIMATION_BYTE_BUDGET = 64 * 1024 * 1024
ANIMATION_FRAME_LIMIT = 240
MIN_FRAME_DELAY = 20
DEFAULT_FRAME_DELAY = 100

_RESAMPLE = getattr(PIL_Image, "Resampling", PIL_Image).LANCZOS


def _decode_frames(path, max_size, coord):
    """Return (frames, delays, size) for an animated file, else None."""
    try:
        image = PIL_Image.open(path)
    except Exception as error_detail:
        module_logger.debug("Cannot open %s: %s", path, error_detail)
        return None
    with image:
        if not getattr(image, "is_animated", False):
            return None
        frame_count = getattr(image, "n_frames", 1)
        if frame_count < 2:
            return None
        width, height = image.size
        if max_size:
            scale = min(1.0, max_size / max(width, height))
        else:
            scale = 1.0
        target_w = max(1, round(width * scale))
        target_h = max(1, round(height * scale))
        frame_bytes = max(1, target_w * target_h * 4)
        budget_frames = max(1, ANIMATION_BYTE_BUDGET // frame_bytes)
        limit = max(2, min(ANIMATION_FRAME_LIMIT, budget_frames))
        # Very long animations are thinned out instead of falling back to a
        # static first frame; skipped frame delays are added to the kept one.
        step = max(1, math.ceil(frame_count / limit))
        keep = set(range(0, frame_count, step))
        keep.add(frame_count - 1)
        scale_x = target_w / width
        scale_y = target_h / height
        frames = []
        delays = []
        pending_delay = 0
        for index in range(frame_count):
            image.seek(index)
            delay = image.info.get("duration") or DEFAULT_FRAME_DELAY
            pending_delay += max(MIN_FRAME_DELAY, int(delay))
            if index not in keep:
                continue
            frame = image.convert("RGBA")
            if (target_w, target_h) != (width, height):
                frame = frame.resize((target_w, target_h), _RESAMPLE)
            if len(coord) == 4:
                _draw_crop_rect(frame, coord, scale_x, scale_y)
            frames.append(ImageTk.PhotoImage(frame))
            delays.append(pending_delay)
            pending_delay = 0
    return frames, delays, (target_w, target_h)


def _draw_crop_rect(frame, coord, scale_x, scale_y):
    """Same yellow crop marker the static preview draws."""
    left_top = (int(coord[0] * scale_x), int(coord[1] * scale_y))
    right_bottom = (int(coord[2] * scale_x), int(coord[3] * scale_y))
    if left_top[0] < right_bottom[0] and left_top[1] < right_bottom[1]:
        ImageDraw.Draw(frame).rectangle((left_top, right_bottom), outline="#FFFF00", width=2)


class GifPlayer:
    """Loops an animated file on a responsive.PreviewCanvas."""

    def __init__(self, preview_canvas, name=""):
        self._preview_canvas = preview_canvas
        self.name = name
        self._after_id = None
        self._frames = []
        self._delays = []
        self._size = (0, 0)
        self._index = 0
        self._center = False
        self.origin = (0, 4)
        self._item = None

    @property
    def playing(self):
        return self._after_id is not None

    @property
    def frame_count(self):
        return len(self._frames)

    @property
    def size(self):
        """Preview dimensions of the looping frames."""
        return self._size

    def stop(self):
        """Cancel the timer and release every decoded frame."""
        if self._after_id is not None:
            try:
                self._preview_canvas.after_cancel(self._after_id)
            except TclError:
                pass
        self._after_id = None
        self._frames = []
        self._delays = []
        self._index = 0
        self._item = None

    def play(self, path, max_size, coord="", center=False):
        """Start looping path; returns False when it is not an animation."""
        self.stop()
        decoded = _decode_frames(path, max_size, coord)
        if decoded is None:
            return False
        self._frames, self._delays, self._size = decoded
        self._center = center
        self._item = None
        self._draw()
        self._schedule()
        return True

    def _draw(self):
        frame = self._frames[self._index]
        canvas = self._preview_canvas
        if self._item is not None:
            try:
                # Update the frame in place so overlays such as the crop
                # rubber band survive animation ticks.
                canvas.canvas.itemconfigure(self._item, image=frame)
                return
            except TclError:
                self._item = None
        origin_x, origin_y, self._item = canvas.set_content(
            frame,
            self._size[0],
            self._size[1],
            center=self._center,
        )
        self.origin = (origin_x, origin_y)

    def _schedule(self):
        self._after_id = self._preview_canvas.after(
            self._delays[self._index], self._tick
        )

    def _tick(self):
        self._after_id = None
        if not self._frames:
            return
        self._index = (self._index + 1) % len(self._frames)
        self._draw()
        self._schedule()


