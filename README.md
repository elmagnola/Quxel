![Screenshot](screenshots/demo.png)

# Quxel - GUI for ImageMagick

Tk/ttkbootstrap GUI for ImageMagick, with a Pillow fallback when ImageMagick or
Wand are unavailable. Forked from [FotoKilof](https://github.com/TeaM-TL/FotoKilof)
and tuned for quick edits of animated GIFs.

## Features

- **Tools**: crop, auto-orient, mirror, scale/resize, rotate, black&white /
  sepia / threshold, contrast, colors normalize, enhance (sharpen, blur,
  saturation, gamma, brightness), vignette, text, border, logo, compose, custom
  ImageMagick command, keep EXIF.
- **Live preview**: the enabled tools are rendered into the Result pane while
  you edit; nothing is written until you export.
- Alpha transparent layers render nicely, and UI elements resize with the window.
- **Export bar**: destination folder, name pattern, output format, `This file` /
  `Whole folder`, and `Copy magick` for the equivalent ImageMagick command line.
- **GIF & Web quick actions**: trim margins, mirror/flip, delay and loop,
  reverse, ping-pong, palette shrink, resize, JPG/WebP web presets.
- **Formats**: JPG, PNG, TIFF, WEBP, GIF (animated), BMP and DNG input;
  HEIC/HEIF/AVIF with ImageMagick.
- **Input**: file browser, drag and drop, clipboard, folder navigation with
  Home / PgUp / PgDn / End.
- Dark and light theme (F2), help (F1).

## Install

Needs Python 3.10+, Tk, ImageMagick, and the Python dependencies listed in
`pyproject.toml`.

### Arch Linux

```bash
./install.sh
```

Builds the local package from `src/quxel-0.0.1` with `makepkg` and installs it
with `pacman -U`. The package adds the `quxel` launcher, the desktop entry and
the icon, so Quxel appears in the application menu, and bundles `tkinterdnd2`
for drag and drop.

### From source (any OS)

```bash
cd src/quxel-0.0.1
python3 -m pip install .
```

Optional: `xclip` (X11) or `wl-clipboard` (Wayland) for clipboard input.

## Run

```bash
quxel
```

Settings are stored in `~/.config/quxel/settings.conf`, the log in
`~/.cache/quxel/quxel.log`.

## Credits

Forked from [FotoKilof](https://github.com/TeaM-TL/FotoKilof) by Tomasz Łuczak
(MIT). See [CHANGES.md](CHANGES.md) for what changed.
