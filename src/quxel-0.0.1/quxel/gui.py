# -*- coding: utf-8 -*-
"""
Copyright (c) 2019-2025 Tomasz Łuczak, TeaM-TL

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

function for GUI:
- copy_to_clipboard - copy result into clipboard (only Windows)
- copy_text_to_clipboard - put a string (the magick command) on the clipboard
- window_icon - PhotoImage for the window/taskbar icon
- only_numbers - validate only natural values
- only_integer - validate integer values
"""

from io import BytesIO
import logging
import os
import platform
import re
from PIL import Image

if platform.system() != "Windows":
    import subprocess

if platform.system() in ("Linux", "Darwin", "Windows"):
    import pyperclipimg

    USE_PYPERCLIP = 1
else:
    USE_PYPERCLIP = 0

module_logger = logging.getLogger(__name__)


def copy_to_clipboard(file_in):
    """
    Copy results into clipboard for Windows
    https://stackoverflow.com/questions/34322132/copy-image-to-clipboard
    Copy results into clipboard for Macos
    https://stackoverflow.com/questions/54008175/copy-an-image-to-macos-clipboard-using-python?rq=4
    debug needed!
    """
    if USE_PYPERCLIP:
        try:
            pyperclipimg.copy(file_in)
        except:
            module_logger.debug(
                "Failed copying result into clipboard: %s. Probably file type not supported by pillow",
                file_in,
            )
    else:
        # e.g. FreeBSD
        with Image.open(file_in) as image:
            image_buffer = BytesIO()
            image.save(image_buffer, format="png")
            try:
                output = subprocess.Popen(
                    ("xclip", "-selection", "clipboard", "-t", "image/png", "-i"),
                    stdin=subprocess.PIPE,
                )
                # write image to stdin
                output.stdin.write(image_buffer.getvalue())
                output.stdin.close()
            except:
                module_logger.debug(
                    "Failed copying result into clipboard under Unix: %s. Did you install xclip?",
                    file_in,
                )


def window_icon(icon_path, size=64):
    """PhotoImage for the window and taskbar icon, None when unavailable."""
    if not icon_path or not os.path.isfile(icon_path):
        module_logger.warning("Window icon not found: %s", icon_path)
        return None
    try:
        from PIL import ImageTk

        with Image.open(icon_path) as image:
            image = image.convert("RGBA")
            image.thumbnail((size, size))
            return ImageTk.PhotoImage(image)
    except Exception as error_detail:
        module_logger.warning("Cannot load window icon %s: %s", icon_path, error_detail)
        return None


def copy_text_to_clipboard(widget, text):
    """Put text on the clipboard (owned by this app until it exits)."""
    try:
        widget.clipboard_clear()
        widget.clipboard_append(text)
        widget.update_idletasks()
    except Exception as error_detail:
        module_logger.warning("Cannot copy text to clipboard: %s", error_detail)


def only_numbers(char):
    """Validation entry widgets: only digits"""
    return char.isdigit()


def only_integer(char):
    """Validation entry widgets: optional sign and up to 6 digits"""
    return bool(re.match(r"^-?[0-9]{0,6}$", str(char)))


def only_float(char):
    """Validation entry widgets: optional sign and decimal number"""
    return bool(re.match(r"^-?[0-9]{0,6}([.][0-9]{0,4})?$", str(char)))


