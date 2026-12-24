#!/bin/bash
echo "refresh pot file"

cd "$(dirname "$0")/../src/quxel-0.0.1/quxel" || exit 1
xgettext -d quxel -o locale/quxel.pot *.py
