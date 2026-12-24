# Quxel agent notes

- Python 3.10+ Tk/ttkbootstrap GUI for ImageMagick/Wand with a Pillow fallback.
- Run with `python3 -m quxel` from this directory; `quxel/__init__.py` puts the
  `quxel/` directory on `sys.path`, so sibling modules are imported by plain name
  (e.g. `import common`, `from state import app`).
- All Tk variables, widgets and transient state live on `app` (`quxel/state.py`,
  `__slots__`); do not introduce module-level mutable globals.
- GUI construction happens at startup in this order:
  `gui_shell.create_root()` → `state.init_variables()` →
  `gui_shell.build_shell()` → `gui_cards.build_cards()` →
  `gui_stage.build_stage()` → `startup.run()`.
- Settings: `~/.config/quxel/settings.conf` (configurable via
  `XDG_CONFIG_HOME`); log: `~/.cache/quxel/quxel.log` (`XDG_CACHE_HOME`).
- Headless GUI smoke test: `timeout 10 xvfb-run -a python3 -m quxel` (exit 124
  means the event loop stayed alive without error).
- See `PROGRAM_GUIDE.md` for the full module map and how to add a conversion.
