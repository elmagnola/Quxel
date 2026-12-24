# -*- coding: utf-8 -*-
# pylint: disable=bare-except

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

module to run ImageMagick:
- magick - picture conversion
- command_preview - display the exact command that will be executed
"""

import logging
import shlex
import subprocess

module_logger = logging.getLogger(__name__)


def build_command(cmd, file_in, file_out, operating_system):
    """Build an argv list (no shell) so paths with spaces/quotes stay safe."""
    executable = "magick.exe" if operating_system == "Windows" else "magick"
    try:
        options = shlex.split(cmd)
    except ValueError:
        options = cmd.split()
    return [executable, file_in, *options, file_out]


def command_preview(cmd, file_in, file_out, operating_system):
    """Human-readable command line for the custom command editor."""
    argv = build_command(cmd, file_in or "<input>", file_out or "<output>", operating_system)
    return shlex.join(argv)


def run_argv(argv):
    """Execute a fully built ImageMagick argv list; returns 'OK' or an error message."""
    module_logger.info("Execute: %s", shlex.join(argv))
    try:
        result_sub = subprocess.run(
            argv, capture_output=True, text=True, check=False
        )
    except OSError as error:
        module_logger.error("Failed to start ImageMagick: %s", error)
        return str(error)
    if result_sub.returncode == 0:
        return "OK"
    message = result_sub.stderr.strip() or result_sub.stdout.strip() or "ImageMagick failed"
    module_logger.error("Command: %s\nImageMagick error: %s", shlex.join(argv), message)
    return message


def magick(cmd, file_in, file_out, operating_system):
    """
    Run ImageMagick on file_in with custom options cmd, writing file_out.
    Returns "OK" on success, an error message on failure, or None if cmd is empty.
    """
    if not cmd or not cmd.strip() or not file_in or not file_out:
        module_logger.warning("magick: missing command or filename")
        return None

    argv = build_command(cmd, file_in, file_out, operating_system)
    module_logger.info("Execute: %s", shlex.join(argv))
    try:
        result_sub = subprocess.run(
            argv,
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError as error:
        module_logger.error("Failed to start ImageMagick: %s", error)
        return str(error)

    if result_sub.returncode == 0:
        return "OK"
    message = result_sub.stderr.strip() or result_sub.stdout.strip() or "ImageMagick failed"
    module_logger.error("Command: %s\nImageMagick error: %s", shlex.join(argv), message)
    return message


