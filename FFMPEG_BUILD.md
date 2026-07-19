# Compilación de FFmpeg

La aplicación distribuye FFmpeg 8.1.2 compilado para Apple Silicon desde el código fuente oficial:

https://ffmpeg.org/releases/ffmpeg-8.1.2.tar.xz

Configuración:

```text
--prefix=<directorio temporal>
--arch=arm64
--cc=clang
--disable-autodetect
--disable-debug
--disable-doc
--disable-ffplay
--disable-ffprobe
--disable-gpl
--disable-nonfree
--extra-cflags=-I<directorio temporal>/lame-prefix/include
--extra-ldflags=-L<directorio temporal>/lame-prefix/lib
--enable-libmp3lame
--enable-static
--disable-shared
```

Para producir MP3 se enlaza estáticamente LAME 3.101, compilado sin modificaciones bajo LGPL:

https://sourceforge.net/projects/lame/files/lame/3.101/lame-3.101.tar.gz

Configuración de LAME:

```text
--prefix=<directorio local>
--disable-shared
--enable-static
--disable-decoder
--disable-frontend
```

Los tarballs exactos de FFmpeg y LAME se publican como archivos adicionales de la Release.
