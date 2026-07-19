# ytd-mac

Aplicación local para descargar videos con audio en MP4 o extraer el audio en MP3, creada exclusivamente para macOS con Apple Silicon.

## Descargar

La forma más sencilla de instalarla es descargar el archivo DMG desde [Releases](https://github.com/oraculoweb/ytd-mac/releases/latest).

1. Abre `ytd-mac-1.0.0-macos-arm64.dmg`.
2. Arrastra `ytd-mac.app` a `Aplicaciones`.
3. La primera vez, haz clic derecho sobre la aplicación y elige **Abrir**.

La aplicación no está notarizada porque este proyecto no utiliza una membresía de pago de Apple Developer. Por eso macOS puede mostrar una advertencia de seguridad en el primer inicio.

## Funciones

- Video con audio en un único archivo MP4.
- Extracción opcional de audio en MP3.
- Carpeta de destino configurable.
- FFmpeg, Deno, Python y yt-dlp incluidos: el usuario no necesita instalarlos.
- Comprobación de nuevas versiones desde GitHub Releases.
- Compilación nativa para Apple Silicon (`arm64`), sin Rosetta.

## Uso responsable

Descarga únicamente contenido propio, de dominio público o para el que tengas autorización. El usuario es responsable de respetar los derechos de autor y las condiciones de los servicios utilizados.

## Desarrollo

Requisitos para compilar:

- Mac con Apple Silicon.
- macOS 12 o posterior.
- Python 3.10 o posterior con Tkinter.
- Xcode Command Line Tools.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
./scripts/build_macos.sh
```

El DMG se genera en `release/`.

## Proyecto original

Este proyecto deriva de [CarlesFor/descargar-videos-yt](https://github.com/CarlesFor/descargar-videos-yt), creado por CarlesFor y publicado bajo licencia MIT.

Se conserva el copyright y la licencia originales. Las modificaciones, el empaquetado autónomo y la adaptación exclusiva para macOS son mantenidos por Juan Tello (`oraculoweb`).

## Componentes de terceros

La aplicación incluye yt-dlp, FFmpeg y otros componentes. Consulta [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) y [FFMPEG_BUILD.md](FFMPEG_BUILD.md).
Los textos legales completos que acompañan a FFmpeg y LAME están en [`licenses/`](licenses/).

## Licencia

El código derivado conserva la [licencia MIT](LICENSE) del proyecto original.
