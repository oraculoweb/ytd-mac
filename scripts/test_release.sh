#!/bin/zsh
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
APP="$ROOT/dist/ytd-mac.app"
URL="${1:-https://youtube.com/shorts/RDr-jQLwrqg}"
TEST_ROOT="$(mktemp -d /private/tmp/ytd-mac-release-test.XXXXXX)"
EXECUTABLE="$APP/Contents/MacOS/ytd-mac"

test -x "$EXECUTABLE"
file "$EXECUTABLE" | grep -q "arm64"
codesign --verify --deep --strict "$APP"

"$EXECUTABLE" --yt-dlp-worker \
  --no-playlist \
  --ffmpeg-location "$APP/Contents/Frameworks/ffmpeg" \
  --js-runtimes "deno:$APP/Contents/Frameworks/deno" \
  -f "bv*[ext=mp4][vcodec^=avc1]+ba[ext=m4a][acodec^=mp4a]/b[ext=mp4]" \
  --merge-output-format mp4 \
  -o "$TEST_ROOT/video.%(ext)s" \
  "$URL"

"$EXECUTABLE" --yt-dlp-worker \
  --no-playlist \
  --ffmpeg-location "$APP/Contents/Frameworks/ffmpeg" \
  --js-runtimes "deno:$APP/Contents/Frameworks/deno" \
  -x \
  --audio-format mp3 \
  -o "$TEST_ROOT/audio.%(ext)s" \
  "$URL"

test -f "$TEST_ROOT/video.mp4"
test -f "$TEST_ROOT/audio.mp3"
test "$(find "$TEST_ROOT" -type f | wc -l | tr -d ' ')" = "2"

"$APP/Contents/Frameworks/ffmpeg" -hide_banner -i "$TEST_ROOT/video.mp4" -f null -
file "$TEST_ROOT/audio.mp3" | grep -q "Audio"

echo "Prueba autónoma completada en $TEST_ROOT"
