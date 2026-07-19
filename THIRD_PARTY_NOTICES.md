# Avisos de terceros

`ytd-mac` incluye o utiliza los siguientes proyectos:

## Proyecto original

- **descargar-videos-yt**
- Autor: CarlesFor
- Repositorio: https://github.com/CarlesFor/descargar-videos-yt
- Licencia: MIT
- Se conserva el archivo `LICENSE` y el aviso de copyright original.

## yt-dlp

- Repositorio: https://github.com/yt-dlp/yt-dlp
- Licencia principal: The Unlicense
- Sus distribuciones pueden incluir componentes bajo licencias MIT, ISC y otras licencias documentadas por el proyecto.
- Licencias: https://github.com/yt-dlp/yt-dlp/blob/master/LICENSE
- Avisos adicionales: https://github.com/yt-dlp/yt-dlp/blob/master/THIRD_PARTY_LICENSES.txt

## FFmpeg

- Sitio: https://ffmpeg.org
- Versión incluida: 8.1.2
- Licencia: GNU Lesser General Public License 2.1 o posterior.
- La compilación incluida no utiliza `--enable-gpl` ni `--enable-nonfree`.
- Código fuente exacto: se adjunta `ffmpeg-8.1.2-source.tar.xz` a la Release de GitHub.
- Configuración de compilación: consulta `FFMPEG_BUILD.md`.
- Información legal: https://ffmpeg.org/legal.html

## LAME

- Sitio: https://lame.sourceforge.io
- Versión incluida: 3.101
- Licencia: GNU Lesser General Public License 2.0 o posterior.
- Se enlaza estáticamente con FFmpeg para producir archivos MP3.
- Código fuente exacto: se adjunta `lame-3.101-source.tar.gz` a la Release de GitHub.
- No se realizaron modificaciones al código fuente.

## Deno

- Repositorio: https://github.com/denoland/deno
- Versión incluida: 2.8.1 para Apple Silicon.
- Licencia: MIT.
- Se incluye como motor JavaScript recomendado por yt-dlp para compatibilidad completa con YouTube.
- Licencia completa: `licenses/Deno-LICENSE.md`.

## Python, Tk y Tcl

- Python: Python Software Foundation License.
- Tcl/Tk: licencia BSD-style de Tcl/Tk.
- Estos componentes son recopilados por PyInstaller dentro del paquete de macOS.

## certifi

- Repositorio: https://github.com/certifi/python-certifi
- Licencia: Mozilla Public License 2.0.

Este documento es informativo y no sustituye los textos completos de las licencias aplicables.
