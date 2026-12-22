import logging
import re
import shutil
import tempfile
from pathlib import Path

import yt_dlp
from flask import Flask, jsonify, render_template, request, send_file

# ---------- Configuración ----------
BASE = Path(__file__).parent
registro = logging.getLogger("descargador")
registro.setLevel(logging.ERROR)
manejador = logging.FileHandler(BASE / "error_log.txt", encoding="utf-8")
manejador.setFormatter(logging.Formatter("[%(asctime)s] %(message)s"))
registro.addHandler(manejador)
HAY_FFMPEG = bool(shutil.which("ffmpeg") and shutil.which("ffprobe"))
EXTENSIONES_IMAGEN = ("jpg", "jpeg", "png", "gif", "webp")
app = Flask(__name__)


# ---------- Utilidades ----------
def url_valida(url):
    return bool(url) and re.match(r"https?://", url) is not None


def mensaje_error(error):
    texto = str(error)
    if "HTTP Error 403" in texto:
        texto += '\nActualiza yt-dlp: python -m pip install -U --pre "yt-dlp[default]"'
    return texto


def opciones_descarga(tipo, carpeta):
    opciones = {
        "outtmpl": str(Path(carpeta) / "%(title).80s.%(ext)s"),
        "restrictfilenames": True,
        "noplaylist": True,
        "quiet": True,
        "no_color": True,
    }
    if tipo == "audio":
        opciones["format"] = "bestaudio/best"
        if HAY_FFMPEG:
            opciones["postprocessors"] = [{"key": "FFmpegExtractAudio",
                                           "preferredcodec": "mp3", "preferredquality": "192"}]
    elif HAY_FFMPEG:
        opciones.update(format="bv*+ba/b", merge_output_format="mp4")
    else:
        opciones["format"] = "b[ext=mp4]/b"
    return opciones


# ---------- Rutas ----------
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():
    url = request.form.get("url", "").strip()
    if not url_valida(url):
        return jsonify(error="Escribe una URL que empiece por http:// o https://"), 400
    try:
        with yt_dlp.YoutubeDL({"noplaylist": True, "quiet": True, "no_color": True}) as ydl:
            info = ydl.extract_info(url, download=False)
        if info.get("ext") in EXTENSIONES_IMAGEN:
            return jsonify(error="Ese enlace es una imagen, no un video."), 400
        return jsonify(title=info.get("title", "Sin título"), thumbnail=info.get("thumbnail"))
    except Exception as error:
        registro.error("Analizar '%s': %s", url, error)
        return jsonify(error=mensaje_error(error)), 500


@app.route("/download", methods=["POST"])
def download():
    url = request.form.get("url", "").strip()
    tipo = request.form.get("type")
    if not url_valida(url) or tipo not in ("audio", "video"):
        return jsonify(error="Parámetros inválidos."), 400

    carpeta = tempfile.mkdtemp(prefix="descarga_")
    try:
        with yt_dlp.YoutubeDL(opciones_descarga(tipo, carpeta)) as ydl:
            ydl.download([url])
        archivo = max(Path(carpeta).iterdir(), key=lambda p: p.stat().st_size)
        respuesta = send_file(archivo, as_attachment=True)
        respuesta.direct_passthrough = False  # sin esto call_on_close no se ejecuta
        respuesta.call_on_close(lambda: shutil.rmtree(carpeta, ignore_errors=True))
        return respuesta
    except Exception as error:
        shutil.rmtree(carpeta, ignore_errors=True)
        registro.error("Descargar '%s': %s", url, error)
        return jsonify(error=mensaje_error(error)), 500


if __name__ == "__main__":
    print("yt-dlp", yt_dlp.version.__version__, "| ffmpeg y ffprobe:", "sí" if HAY_FFMPEG else "no")
    app.run()
