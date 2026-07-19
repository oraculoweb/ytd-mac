#!/bin/zsh
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
VERSION="${YTD_MAC_VERSION:-1.0.0}"
FFMPEG_VERSION="8.1.2"
FFMPEG_ARCHIVE="ffmpeg-${FFMPEG_VERSION}.tar.xz"
FFMPEG_URL="https://ffmpeg.org/releases/${FFMPEG_ARCHIVE}"
LAME_VERSION="3.101"
LAME_ARCHIVE="lame-${LAME_VERSION}.tar.gz"
LAME_URL="https://downloads.sourceforge.net/project/lame/lame/${LAME_VERSION}/${LAME_ARCHIVE}"
DENO_VERSION="2.8.1"
DENO_ARCHIVE="deno-aarch64-apple-darwin.zip"
DENO_URL="https://github.com/denoland/deno/releases/download/v${DENO_VERSION}/${DENO_ARCHIVE}"
DENO_SHA256="8154e2de0ee8c1cae31fa88e078724aaef0295fab9fd2ad6f8520389cee908f6"
BUILD_ROOT="$ROOT/.build"
FFMPEG_SOURCE="$BUILD_ROOT/ffmpeg-${FFMPEG_VERSION}"
FFMPEG_PREFIX="$BUILD_ROOT/ffmpeg-prefix"
LAME_SOURCE="$BUILD_ROOT/lame-${LAME_VERSION}"
LAME_PREFIX="$BUILD_ROOT/lame-prefix"
FFMPEG_BINARY="$ROOT/vendor/ffmpeg/ffmpeg"
DENO_BINARY="$ROOT/vendor/deno/deno"
RELEASE_DIR="$ROOT/release"

mkdir -p "$BUILD_ROOT" "$ROOT/vendor/ffmpeg" "$ROOT/vendor/deno" "$RELEASE_DIR"

if [[ ! -f "$BUILD_ROOT/$DENO_ARCHIVE" ]]; then
  curl --fail --location "$DENO_URL" --output "$BUILD_ROOT/$DENO_ARCHIVE"
fi

ACTUAL_DENO_SHA256="$(shasum -a 256 "$BUILD_ROOT/$DENO_ARCHIVE" | awk '{print $1}')"
if [[ "$ACTUAL_DENO_SHA256" != "$DENO_SHA256" ]]; then
  echo "La suma SHA-256 de Deno no coincide." >&2
  exit 1
fi

if [[ ! -x "$DENO_BINARY" ]]; then
  unzip -o -q "$BUILD_ROOT/$DENO_ARCHIVE" -d "$ROOT/vendor/deno"
  chmod +x "$DENO_BINARY"
fi

if [[ ! -f "$BUILD_ROOT/$LAME_ARCHIVE" ]]; then
  curl --fail --location "$LAME_URL" --output "$BUILD_ROOT/$LAME_ARCHIVE"
fi

if [[ ! -f "$LAME_PREFIX/lib/libmp3lame.a" ]]; then
  rm -rf "$LAME_SOURCE" "$LAME_PREFIX"
  tar -xf "$BUILD_ROOT/$LAME_ARCHIVE" -C "$BUILD_ROOT"
  (
    cd "$LAME_SOURCE"
    ./configure \
      --prefix="$LAME_PREFIX" \
      --disable-shared \
      --enable-static \
      --disable-decoder \
      --disable-frontend
    make -j"$(sysctl -n hw.ncpu)"
    make install
  )
fi

if [[ ! -x "$FFMPEG_BINARY" ]] || ! "$FFMPEG_BINARY" -hide_banner -encoders 2>/dev/null | grep -q "libmp3lame"; then
  if [[ ! -f "$BUILD_ROOT/$FFMPEG_ARCHIVE" ]]; then
    curl --fail --location "$FFMPEG_URL" --output "$BUILD_ROOT/$FFMPEG_ARCHIVE"
  fi
  rm -rf "$FFMPEG_SOURCE" "$FFMPEG_PREFIX"
  tar -xf "$BUILD_ROOT/$FFMPEG_ARCHIVE" -C "$BUILD_ROOT"
  (
    cd "$FFMPEG_SOURCE"
    ./configure \
      --prefix="$FFMPEG_PREFIX" \
      --arch=arm64 \
      --cc=clang \
      --disable-autodetect \
      --disable-debug \
      --disable-doc \
      --disable-ffplay \
      --disable-ffprobe \
      --disable-gpl \
      --disable-nonfree \
      --extra-cflags="-I$LAME_PREFIX/include" \
      --extra-ldflags="-L$LAME_PREFIX/lib" \
      --enable-libmp3lame \
      --enable-static \
      --disable-shared
    make -j"$(sysctl -n hw.ncpu)"
  )
  cp "$FFMPEG_SOURCE/ffmpeg" "$FFMPEG_BINARY"
  chmod +x "$FFMPEG_BINARY"
fi

cp "$BUILD_ROOT/$FFMPEG_ARCHIVE" "$RELEASE_DIR/ffmpeg-${FFMPEG_VERSION}-source.tar.xz"
cp "$BUILD_ROOT/$LAME_ARCHIVE" "$RELEASE_DIR/lame-${LAME_VERSION}-source.tar.gz"

cd "$ROOT"
YTD_MAC_VERSION="$VERSION" .venv/bin/pyinstaller --noconfirm --clean ytd-mac.spec
codesign --force --deep --sign - "$ROOT/dist/ytd-mac.app"

STAGING="$BUILD_ROOT/dmg"
rm -rf "$STAGING"
mkdir -p "$STAGING"
ditto "$ROOT/dist/ytd-mac.app" "$STAGING/ytd-mac.app"
ln -s /Applications "$STAGING/Applications"
cp "$ROOT/README.md" "$STAGING/LEEME.txt"
cp "$ROOT/THIRD_PARTY_NOTICES.md" "$STAGING/AVISOS_DE_TERCEROS.txt"
cp "$ROOT/FFMPEG_BUILD.md" "$STAGING/COMPILACION_FFMPEG.txt"
cp -R "$ROOT/licenses" "$STAGING/licencias"

DMG="$RELEASE_DIR/ytd-mac-${VERSION}-macos-arm64.dmg"
rm -f "$DMG"
hdiutil create \
  -volname "ytd-mac ${VERSION}" \
  -srcfolder "$STAGING" \
  -ov \
  -format UDZO \
  "$DMG"

echo "Creado: $DMG"
