# Changelog

Quxel is a fork of [FotoKilof](https://github.com/TeaM-TL/FotoKilof); see the
upstream repository for releases before v0.0.1.

## v0.0.1

Initial public release of **Quxel**, a Tk/ttkbootstrap GUI for ImageMagick/Wand with a Pillow fallback.

- **Import and export workflow**: in-app file browser, drag and drop, clipboard input, folder navigation, destination folder/name pattern/format, resolved output path, and protection against overwriting the source image.
- **Live preview** in the Result pane: enabled tools are applied to the source image and rendered in the chosen format while parameters are edited, before any export; the `Live` toggle is persisted in the settings.
- **Animated GIFs** loop in the Original and Result previews and are first-class input and export formats, with frame delays and looping preserved across edits.
- **Tools**: resize, crop, text annotation, border, rotation, mirror, black-white/sepia, contrast, color normalize, enhance, vignette, logo overlay, compose, custom ImageMagick commands, EXIF auto-orient and threshold.
- **Crop reworked**: drag a rectangle on the Original preview (or click two corners, right-click for the second corner); all three crop modes can be selected with the mouse, the overlay tracks edits, and a selection refreshes the live Result pane immediately. Gravity offsets apply on both axes.
- **Numeric entries** step by one unit with the mouse wheel while focused and hovered; decimal fields keep their precision, signed fields allow negatives, and other widgets keep normal scrolling.
- **Static previews** (Original/Result/logo/compose) are rendered as alpha-preserving PNG, so transparent pixels show the preview background like animated GIF previews do.
- **Copy magick**: an equivalent ImageMagick command line for the enabled tools, shown in the Command tab and copied to the clipboard from the Export bar.
- **GIF & Web quick actions** for curated animated-GIF pipelines and JPG/WebP web export presets.
- Settings in `~/.config/quxel/settings.conf`, log in `~/.cache/quxel/quxel.log`, application icon and desktop entry.
