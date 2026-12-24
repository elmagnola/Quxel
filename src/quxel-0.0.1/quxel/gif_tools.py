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

Animated GIF and web-export pipelines driven by the ImageMagick CLI.
Every pipeline starts with -coalesce so per-frame edits see full canvases,
then re-packs with -layers Optimize (or OptimizePlus for ping-pong).
"""

import logging
import os
import subprocess

import magick

module_logger = logging.getLogger(__name__)

GIF_ACTIONS = (
    "trim_side_margins",
    "mirror_lr",
    "flip_ud",
    "speed_loop",
    "reverse",
    "pingpong",
    "shrink",
    "optimize",
    "split_frames",
    "inspect",
)

GIF_ACTION_LABELS = {
    "trim_side_margins": "Trim side blank margins",
    "mirror_lr": "Mirror L/R (flop)",
    "flip_ud": "Flip U/D (flip)",
    "speed_loop": "Delay + infinite loop",
    "reverse": "Reverse playback",
    "pingpong": "Ping-pong loop",
    "shrink": "Shrink palette + fuzz",
    "optimize": "Optimize frames",
    "split_frames": "Split to PNG frames",
    "inspect": "Inspect animation",
}

GIF_RESIZE_MODES = ("resize", "sample", "shrink_only", "cover")
WEB_PRESETS = (
    "jpg_web",
    "jpg_progressive",
    "webp_quality",
    "webp_lossless",
    "transparent_white",
    "strip_metadata",
)


def executable(operating_system):
    return "magick.exe" if operating_system == "Windows" else "magick"


def first_frame_background(file_in, operating_system):
    """Read the corner pixel of frame 0: magick input.gif[0] -format '%[pixel:u.p{0,0}]' info:"""
    argv = [
        executable(operating_system),
        file_in + "[0]",
        "-format",
        "%[pixel:u.p{0,0}]",
        "info:",
    ]
    result = subprocess.run(argv, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "Cannot read first frame background")
    return result.stdout.strip() or "none"


def inspect(file_in, operating_system):
    """Return a concise summary of dimensions, colors, frame count and delay."""
    argv = [
        executable(operating_system),
        "identify",
        "-format",
        "%w x %h | %[colors] colors | %Tcs delay | frames=%n\n",
        file_in,
    ]
    result = subprocess.run(argv, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        return result.stderr.strip() or "identify failed"
    lines = [line for line in result.stdout.splitlines() if line.strip()]
    return lines[0] if lines else "No frames found"


def _num(text, default):
    try:
        return float(text)
    except (TypeError, ValueError):
        return default


def run_gif_action(action, file_in, file_out, param1="", param2="", operating_system="UNIX"):
    """Run one of the curated animated-GIF pipelines."""
    exe = executable(operating_system)
    if action == "inspect":
        return inspect(file_in, operating_system)
    if action == "split_frames":
        frame_pattern = os.path.join(os.path.dirname(file_out), "frame_%03d.png")
        argv = [exe, file_in, "-coalesce", frame_pattern]
        return magick.run_argv(argv)
    if action == "trim_side_margins":
        bg = first_frame_background(file_in, operating_system)
        argv = [
            exe, file_in, "-coalesce",
            "-background", bg,
            "-define", "trim:edges=east,west",
            "-trim",
            "-layers", "TrimBounds",
            "-coalesce",
            "-layers", "Optimize",
            file_out,
        ]
    elif action == "mirror_lr":
        argv = [exe, file_in, "-coalesce", "-flop", "-layers", "Optimize", file_out]
    elif action == "flip_ud":
        argv = [exe, file_in, "-coalesce", "-flip", "-layers", "Optimize", file_out]
    elif action == "speed_loop":
        delay = int(_num(param1, 5))
        argv = [
            exe, file_in, "-coalesce",
            "-set", "delay", str(delay),
            "-loop", "0",
            "-layers", "Optimize",
            file_out,
        ]
    elif action == "reverse":
        argv = [
            exe, file_in, "-coalesce", "-reverse", "-loop", "0",
            "-layers", "Optimize", file_out,
        ]
    elif action == "pingpong":
        argv = [
            exe, file_in, "-coalesce", "-duplicate", "1,-2-1", "-loop", "0",
            "-layers", "OptimizePlus", file_out,
        ]
    elif action == "shrink":
        fuzz = _num(param1, 5)
        colors = int(_num(param2, 64))
        argv = [
            exe, file_in, "-coalesce",
            "-fuzz", "%g%%" % fuzz,
            "-colors", str(colors),
            "-layers", "Optimize",
            file_out,
        ]
    elif action == "optimize":
        argv = [exe, file_in, "-coalesce", "-layers", "Optimize", file_out]
    else:
        return "Unknown GIF action: %s" % action
    module_logger.info("GIF action %s on %s", action, file_in)
    return magick.run_argv(argv)


def run_gif_resize(mode, geometry, file_in, file_out, operating_system="UNIX"):
    """Resize an animation (coalesce -> resize/sample -> optimize)."""
    exe = executable(operating_system)
    geom = (geometry or "50%").strip()
    if mode == "sample":
        options = ["-sample", geom]
    elif mode == "shrink_only":
        options = ["-resize", geom + ">"]
    elif mode == "cover":
        parts = geom.lower().replace("*", "x").replace(",", "x").split("x")
        width = parts[0] if parts else "800"
        height = parts[1] if len(parts) > 1 else width
        box = width + "x" + height
        options = ["-resize", box + "^", "-gravity", "center", "-extent", box]
    else:
        options = ["-resize", geom]
    argv = [exe, file_in, "-coalesce", *options, "-layers", "Optimize", file_out]
    return magick.run_argv(argv)


def run_web_preset(preset, value, file_in, file_out, operating_system="UNIX"):
    """Apply a curated web-export flag set; returns (result, forced_extension)."""
    exe = executable(operating_system)
    if preset == "jpg_web":
        limit = (value or "300KB").strip()
        argv = [exe, file_in, "-auto-orient", "-strip", "-define", "jpeg:extent=" + limit, file_out]
        return magick.run_argv(argv), ".jpg"
    if preset == "jpg_progressive":
        quality = (value or "85").strip()
        argv = [
            exe, file_in, "-strip", "-quality", quality,
            "-sampling-factor", "4:2:0", "-interlace", "Plane", file_out,
        ]
        return magick.run_argv(argv), ".jpg"
    if preset == "webp_quality":
        quality = (value or "85").strip()
        argv = [exe, file_in, "-strip", "-quality", quality, file_out]
        return magick.run_argv(argv), ".webp"
    if preset == "webp_lossless":
        argv = [exe, file_in, "-strip", "-define", "webp:lossless=true", file_out]
        return magick.run_argv(argv), ".webp"
    if preset == "transparent_white":
        fuzz = _num(value, 5)
        argv = [
            exe, file_in, "-fuzz", "%g%%" % fuzz, "-transparent", "white", file_out,
        ]
        return magick.run_argv(argv), ".png"
    if preset == "strip_metadata":
        argv = [exe, file_in, "-strip", file_out]
        return magick.run_argv(argv), None
    return "Unknown web preset: %s" % preset, None
