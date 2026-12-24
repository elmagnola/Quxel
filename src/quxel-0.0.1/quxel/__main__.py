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

Entry point: configure paths, backend, logging and locale, then build the GUI.
"""

import gettext
import logging
import os
import platform
import time

from state import LOCALEDIR, app, init_variables
import gui_shell
import gui_cards
import gui_stage
import startup


def setup_environment():
    """Resolve XDG paths, ImageMagick backend, OS name, logging and locale."""
    config_home = os.environ.get("XDG_CONFIG_HOME") or os.path.join(
        os.path.expanduser("~"), ".config"
    )
    cache_home = os.environ.get("XDG_CACHE_HOME") or os.path.join(
        os.path.expanduser("~"), ".cache"
    )
    app.CONFIG_DIR = os.path.join(config_home, "quxel")
    app.FILE_INI = os.path.join(app.CONFIG_DIR, "settings.conf")
    app.LEGACY_INI = os.path.join(os.path.expanduser("~"), ".fotokilof.ini")
    app.CACHE_DIR = os.path.join(cache_home, "quxel")
    app.LOG_FILE = os.path.join(app.CACHE_DIR, "quxel.log")

    try:
        os.makedirs(app.CACHE_DIR, exist_ok=True)
    except OSError:
        app.LOG_FILE = None
    logging.basicConfig(
        filename=app.LOG_FILE,
        encoding="utf-8",
        filemode="a",
        format="%(asctime)s.%(msecs)03d :%(levelname)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        level=logging.DEBUG,
    )

    try:
        from wand.version import MAGICK_VERSION, VERSION

        backend = "Wand " + VERSION
        pillow = 0
        try:
            backend += ", IM " + MAGICK_VERSION.split(" ")[1]
        except (AttributeError, IndexError):
            backend += ", IM - missing"
            pillow = 1
    except ImportError:
        backend = "Wand - missing"
        pillow = 1
    app.IMAGEMAGICK_WAND_VERSION = backend
    app.PILLOW = pillow

    system = platform.system()
    app.OS = "Windows" if system == "Windows" else "MACOS" if system == "Darwin" else "UNIX"
    if app.OS == "Windows":
        import locale

        if os.getenv("LANG") is None:
            os.environ["LANG"] = locale.getlocale()[0]

    localedir = LOCALEDIR if os.path.isdir(LOCALEDIR) else os.path.join(os.getcwd(), "locale")
    app.localedir = localedir
    # _ is also used by helper modules that rely on builtins translation.
    gettext.install("quxel", localedir)


def main():
    """Start Quxel."""
    app.start_time = time.time()
    setup_environment()
    logging.info("Start: %s", app.start_time)
    logging.info(app.IMAGEMAGICK_WAND_VERSION)
    gui_shell.create_root()
    init_variables()
    gui_shell.build_shell()
    gui_cards.build_cards()
    gui_stage.build_stage()
    startup.run()


if __name__ == "__main__":
    main()
