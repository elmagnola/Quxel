# Contributing

## Run from source

```bash
cd src/quxel-0.0.1
python3 -m quxel
```

Headless smoke test: `timeout 10 xvfb-run -a python3 -m quxel` (exit 124 means
the window stayed alive without error).

## Code

Module map and how to add a conversion: [PROGRAM_GUIDE.md](PROGRAM_GUIDE.md).
Tk variables, widgets and transient state live on `app` (`quxel/state.py`); do
not add module-level mutable globals.

## Localisation

Catalogs are `src/quxel-0.0.1/quxel/locale/<lang>/LC_MESSAGES/quxel.po`.
Refresh the template with `scripts/4_generate_pot.sh`, then:

```bash
cd src/quxel-0.0.1/quxel/locale
mkdir -p hu/LC_MESSAGES
cp quxel.pot hu/LC_MESSAGES/quxel.po
# edit quxel.po, then compile it
msgfmt hu/LC_MESSAGES/quxel.po -o hu/LC_MESSAGES/quxel.mo
```

Existing languages: Bulgarian, English, German, Indonesian, Italian, Polish and
Turkish.
