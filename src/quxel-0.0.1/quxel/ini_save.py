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

Saving the configuration: the GUI hands over one dictionary per section,
keyed exactly like the INI entries that ini_read expects back.
"""

import configparser
import logging
import os

module_logger = logging.getLogger(__name__)


def save(file_ini, sections):
    """Write [(section_name, {key: value}), ...] into the config file."""
    config = configparser.ConfigParser()
    for section, values in sections:
        config.add_section(section)
        for key, value in values.items():
            config.set(section, str(key), str(value))
    try:
        os.makedirs(os.path.dirname(file_ini), exist_ok=True)
        with open(file_ini, "w", encoding="utf-8", buffering=1) as configfile:
            config.write(configfile)
    except OSError:
        module_logger.error("ini_save: cannot save config file: %s", file_ini)


