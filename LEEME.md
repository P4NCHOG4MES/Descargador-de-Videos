# Descargador de Videos

Aplicación web local (Flask + yt-dlp). Pegas la URL de un video, la analiza y lo descargas como **video (MP4)** o como **audio (MP3)**.

## Requisitos
- Python 3.9 o superior.
- Conexión a internet.
- **ffmpeg** (incluye ffprobe; opcional, recomendado): con él se obtiene la mejor calidad de video y el audio en MP3. Sin él la app funciona igual, pero descarga el mejor MP4 que ya trae audio incluido y el audio en su formato original.
- **Deno** (https://deno.com, recomendado para YouTube): yt-dlp lo usa para resolver los retos de YouTube.

## Instalación
Desde la carpeta del proyecto:

    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt

En Linux/macOS el segundo comando es `source .venv/bin/activate`.

## Uso
1. Ejecuta `python app.py`.
2. Abre http://127.0.0.1:5000 en el navegador.
3. Pega la URL, pulsa **Analizar** y elige **Descargar video** o **Descargar audio**.

Los archivos se descargan por el navegador; el servidor no los conserva.

## Estructura
- `app.py`: servidor y descarga con yt-dlp.
- `templates/index.html`: página.
- `static/script.js` y `static/style.css`: lógica y estilos de la página.
- `error_log.txt`: se crea solo y guarda los errores.

## Solución de problemas
- **Falla el análisis o la descarga, o aparece `HTTP Error 403: Forbidden` (sobre todo en YouTube):** los sitios cambian a menudo y la versión estable de yt-dlp puede quedar desactualizada. Instala la versión *nightly*:

      python -m pip install -U --pre "yt-dlp[default]"

  Si el 403 ocurre al 0 %, falta Deno (ver Requisitos). Reinicia la app después de actualizar.
- **"Ese enlace es una imagen, no un video":** la URL apunta a una imagen. Usa el enlace de la página del video.

- **El video sale en calidad baja:** instala ffmpeg y asegúrate de que esté en el PATH (`ffmpeg -version` debe funcionar).
- **Otros errores:** el mensaje aparece en la página y el detalle queda en `error_log.txt`.

## Aviso
Descarga solo contenido propio, libre o con permiso, y respeta los términos de uso de cada sitio.
