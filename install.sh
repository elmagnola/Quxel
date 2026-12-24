#!/usr/bin/env bash
# Build the local Arch package from src/quxel-0.0.1 and install it.
# The package installs the quxel launcher, the desktop entry and the icon, so
# quxel shows up in the application menu.
set -euo pipefail

cd "$(dirname "$(readlink -f "$0")")"

if (( EUID == 0 )); then
    echo "run as a normal user; sudo is only used for pacman -U" >&2
    exit 1
fi

if ! command -v makepkg >/dev/null; then
    echo "makepkg not found; install base-devel, or use the pip install from source (see README.md)" >&2
    exit 1
fi

pkgfile=$(makepkg --packagelist)
makepkg --force --cleanbuild --noconfirm

if [[ ! -f $pkgfile ]]; then
    echo "makepkg did not produce $pkgfile" >&2
    exit 1
fi

sudo pacman -U --noconfirm "$pkgfile"
