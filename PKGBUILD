# Local-install PKGBUILD for the quxel working tree.
# Builds src/quxel-0.0.1 into a scratch copy under $srcdir, so uncommitted
# changes are picked up. `makepkg -f` in this directory works as is; ./install.sh
# additionally installs the result with pacman -U.

# makepkg's default srcdir is $startdir/src, which is this repo's own source
# directory. BUILDDIR is read after the PKGBUILD is sourced, so moving it here
# keeps the build tree in .makepkg/ without any special command line.
BUILDDIR="$startdir/.makepkg"

pkgname=quxel
pkgver=$(sed -n 's/^__version__ = "\(.*\)"/\1/p' "$startdir/src/quxel-0.0.1/quxel/version.py")
pkgrel=1
pkgdesc="Nice GUI for ImageMagick and Pillow"
arch=(any)
url="https://github.com/TeaM-TL/Quxel"
license=(MIT)
# Bundled tkdnd binaries ship for several architectures; stripping them fails.
options=(!strip)
depends=(
  'python'
  'tk'
  'python-darkdetect'
  'python-findsystemfontsfilename'
  'python-pillow'
  'python-pyperclipimg'
  'python-requests'
  'python-ttkbootstrap'
  'python-wand'
)
optdepends=(
  'imagemagick: ImageMagick custom commands and GIF/Web presets'
  'xclip: clipboard screenshots on X11'
  'wl-clipboard: clipboard screenshots on Wayland'
)
makedepends=(
  'gettext'
  'python-build'
  'python-installer'
  'python-setuptools'
  'python-wheel'
)
# tkinterdnd2 ships drag and drop and is not packaged in the repos. The wheel
# next to this PKGBUILD is used when present, otherwise makepkg downloads it.
source=(
  "tkinterdnd2-0.7.0-py3-none-any.whl::https://files.pythonhosted.org/packages/eb/13/73054a55222b55604846d78c2e5e0c84bbe9f35bc7d6d9697a289c905b3a/tkinterdnd2-0.7.0-py3-none-any.whl"
)
sha256sums=(
  'f93d4f5ad439648ba1673f15db3e271cdd08f075c87f43553ffcdde4e634a717'
)
noextract=("tkinterdnd2-0.7.0-py3-none-any.whl")

_quxel_src="$startdir/src/quxel-0.0.1"

prepare() {
  # Never let makepkg build inside the repo's source tree.
  if [[ $srcdir == "$startdir/src"* ]]; then
    error "srcdir overlaps the quxel source tree; BUILDDIR must not be the PKGBUILD directory"
    exit 1
  fi

  local dst="$srcdir/${pkgname}-${pkgver}"
  mkdir -p "$dst"
  # Only the inputs needed for the PEP 517 build; never .git, build/, dist/,
  # screenshots or prior package artifacts.
  cp -a "$_quxel_src"/pyproject.toml "$_quxel_src"/MANIFEST.in "$_quxel_src"/LICENSE \
        "$_quxel_src"/*.md "$_quxel_src"/quxel.desktop "$_quxel_src"/quxel "$dst"/
  find "$dst" -name '__pycache__' -type d -prune -exec rm -rf {} +
  find "$dst" -name '*.py[co]' -delete

  # __main__.py loads the catalogs next to the package via gettext, and
  # MANIFEST.in pulls *.mo from the tree into the wheel.
  local po
  for po in "$dst"/quxel/locale/??/LC_MESSAGES/quxel.po; do
    msgfmt "$po" -o "${po%.po}.mo"
  done
}

build() {
  cd "$srcdir/${pkgname}-${pkgver}"
  python3 -m build --wheel --no-isolation
}

package() {
  local src="$srcdir/${pkgname}-${pkgver}"

  cd "$src"
  python3 -m installer --destdir="$pkgdir" dist/*.whl

  # Launch with -m so __main__.py runs directly instead of relying on the
  # generated gui-script wrapper.
  install -d "$pkgdir/usr/bin"
  cat > "$pkgdir/usr/bin/quxel" <<'EOF'
#!/bin/sh
exec python3 -m quxel "$@"
EOF
  chmod 755 "$pkgdir/usr/bin/quxel"

  # tkinterdnd2 (tkdnd) ships drag and drop; unpack the wheel next to quxel so
  # drops work out of the box.
  local purelib
  purelib=$(python3 -c "import sysconfig; print(sysconfig.get_path('purelib'))")
  mkdir -p "$pkgdir$purelib"
  python3 - "$srcdir"/tkinterdnd2-*.whl "$pkgdir$purelib" <<'PYEOF'
import os, shutil, sys, zipfile
with zipfile.ZipFile(sys.argv[1]) as wheel:
    wheel.extractall(sys.argv[2])
# Only the Linux builds of tkdnd are of any use in this package.
tkdnd = os.path.join(sys.argv[2], "tkinterdnd2", "tkdnd")
for name in os.listdir(tkdnd):
    if not name.startswith("linux"):
        shutil.rmtree(os.path.join(tkdnd, name))
PYEOF

  # Start menu entry plus the icon it points at.
  install -Dm644 "$src/quxel.desktop" "$pkgdir/usr/share/applications/quxel.desktop"
  install -Dm644 "$src/quxel/icons/quxel-icon.svg" \
    "$pkgdir/usr/share/icons/hicolor/scalable/apps/quxel.svg"
  install -Dm644 "$src/quxel/icons/quxel-icon.png" \
    "$pkgdir/usr/share/icons/hicolor/512x512/apps/quxel.png"

  install -Dm644 "$src/README.md" "$pkgdir/usr/share/doc/$pkgname/README.md"
  install -Dm644 "$src/CHANGES.md" "$pkgdir/usr/share/doc/$pkgname/CHANGES.md"
}

post_install() {
  gtk-update-icon-cache -q -t -f usr/share/icons/hicolor 2>/dev/null || true
  update-desktop-database -q usr/share/applications 2>/dev/null || true
}

post_upgrade() {
  post_install
}

post_remove() {
  post_install
}
