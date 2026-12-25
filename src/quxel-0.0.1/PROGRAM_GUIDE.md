# quxel guide

## Architecture

`quxel/__main__.py` is only the bootstrap (XDG paths, backend detection, logging,
locale) and calls into the GUI modules in order. Every module uses the shared
`app` namespace from `quxel/state.py` for Tk variables, widget references and
transient state; there are no module-level mutable globals elsewhere.

| File | Role |
| --- | --- |
| `quxel/state.py` | `App` slots, `app` instance, `init_variables()` and `_()` translation |
| `quxel/__main__.py` | bootstrap and startup order |
| `quxel/startup.py` | final initialization (theme, settings, first image) and `root.mainloop()` |
| `quxel/gui_shell.py` | root window, tabbed File/Export bar, status bar, sidebar shell |
| `quxel/gui_cards.py` | tool cards, GIF/Web quick actions and the categorized tool palette |
| `quxel/gui_stage.py` | preview panes, details/activity/flags/command docks, bindings, tooltips, DnD |
| `quxel/tool_panel.py` | palette toggles, active-card visibility and the details dock |
| `quxel/preview.py` | original/result/logo/compose previews and the live preview |
| `quxel/pipeline.py` | tool execution, `write_result()`, single-file and batch export |
| `quxel/export_bar.py` | export path resolution and equivalent ImageMagick command line |
| `quxel/quick_actions.py` | custom command snippets, animated GIF and web presets |
| `quxel/files.py` | opening, browsing and dropping images, clipboard screenshot |
| `quxel/settings.py` | settings load/save wrappers, license dialog, shutdown |
| `quxel/ui_utils.py` | small shared helpers (activity log, color dialog, debounce) |
| `quxel/file_browser.py` | in-app image picker (`ask_image`) |
| `quxel/preview_anim.py` | looping GIF previews (`GifPlayer`) |
| `quxel/dnd.py` | optional drag and drop via tkinterdnd2 |
| `quxel/responsive.py` | DPI scaling, FlowFrame, PreviewCanvas, ColorSwatch, CollapsibleSection |
| `quxel/convert*.py` | conversion backends (wand / pillow) and shared helpers |
| `quxel/convert.py` | export destination and file name resolution |
| `quxel/gif_tools.py`, `quxel/magick.py`, `quxel/magick_cli.py` | ImageMagick CLI pipelines |
| `quxel/ini_read.py`, `quxel/ini_save.py` | settings file (`~/.config/quxel/settings.conf`) |

Cross-module imports are top-level where the dependency graph is acyclic; the
few mutually dependent callbacks use a function-local import marked
`# deferred: ...` to avoid import cycles.

## How to add a new conversion

- `convert_wand.py` / `convert_pillow.py` / `convert_common.py`: add the operation.
- `quxel/pipeline.py`: add the call inside `write_result()` so *Run all* and the
  live preview include it, and add `convert_XYZ_button()` for one-click export.
- `quxel/magick_cli.py` and `pipeline_magick_argv()` in `quxel/export_bar.py`:
  emit the equivalent CLI flags.
- `quxel/tool_panel.py`: include the parameters in `tool_summary()`.
- `quxel/gui_cards.py`: add the card widgets and register them in `TOOL_SPECS`.
- `quxel/state.py`: declare the new `img_XYZ_on` / widget slots in `App.__slots__`
  and create Tk variables in `init_variables()`.
- `quxel/gui_tooltips.py`: add a tooltip entry.
- `quxel/settings.py`, `quxel/ini_read.py`: read and write the saved values.

## Export

`path_to_file_out()` in `quxel/export_bar.py` is the single place that decides
where a result is written: it combines `export_same_as_source` / `export_dir`
with the `export_name` pattern and the format combobox, then
`convert.export_path()` creates the folder and guards against overwriting the
source image.

## Animations and crop

`convert_common.run_operation()` applies every tool to each frame of an animated
image (Wand coalesces frames on load; Pillow decodes them into `PillowFrames`)
and preserves per-frame delays and the loop count. `save_close_clone()` chooses
the output format from the file extension and collapses to one frame when the
target is a still format. Both `write_result()` (export and live preview) and
the per-tool Execute buttons go through this path.

`common.resolve_crop_rect()` is the single source of truth for crop geometry
used by the preview overlay, both conversion backends and
`magick_cli.crop_options()`. Crop selection on the Original preview is a
left-button drag (rubber band) or two clicks; right-click sets the second
corner for the old workflow. Every mode (corners, origin+size, gravity+offset)
can be filled by dragging, entries are normalized/clamped, and a selection
immediately refreshes both the overlay and the live Result preview.

## Localisation

See `CONTRIBUTING.md`; `scripts/4_generate_pot.sh` refreshes `quxel/locale/quxel.pot`.
