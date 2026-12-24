# -*- coding: utf-8 -*-
# pylint: disable=too-many-branches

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


- export_path - resolve the destination file for an export
- export_filename - expand the export name pattern
"""

import logging
import os

module_logger = logging.getLogger(__name__)

COLLISION_SUFFIX = "_out"


def export_filename(source_name, name_pattern, extension):
    """Expand the export name pattern ({name} = source stem) and add extension."""
    stem = os.path.splitext(os.path.basename(source_name))[0]
    pattern = (name_pattern or "").strip() or "{name}"
    name = os.path.basename(pattern.replace("{name}", stem))
    if not os.path.splitext(name)[1]:
        name += extension
    return name


def export_path(file_in, out_dir, filename):
    """Full path for the exported file; creates out_dir when needed."""
    if not file_in or not os.path.isfile(file_in):
        return None
    out_dir = out_dir or os.path.dirname(file_in)
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError:
        module_logger.error("Cannot create output directory: %s", out_dir)
        return None
    path = os.path.join(out_dir, filename)
    if os.path.abspath(path) == os.path.abspath(file_in):
        # An export must never overwrite the picture it was made from.
        stem, extension = os.path.splitext(filename)
        path = os.path.join(out_dir, stem + COLLISION_SUFFIX + extension)
    return path


