import os, uuid, time, threading
from flask import Flask, request, jsonify, send_file
import yt_dlp

app = Flask(__name__)
DOWNLOAD_DIR = "./downloads"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

def cleanup_old_files():
    while True:
        now = time.time()
        for f in os.listdir(DOWNLOAD_DIR):
            path = os.path.join(DOWNLOAD_DIR, f)
            if os.path.isfile(path) and now - os.path.getmtime(path) > 3600:
                os.remove(path)
        time.sleep(600)

threading.Thread(target=cleanup_old_files, daemon=True).start()


@app.route("/download", methods=["POST"])
def download():
    data = request.json
    url = data.get("url", "").strip()

    if not url or "tiktok.com" not in url:
        return jsonify({"error": "URL inválida"}), 400

    file_id = str(uuid.uuid4())
    output_path = os.path.join(DOWNLOAD_DIR, f"{file_id}.%(ext)s")

    ydl_opts = {
        "outtmpl": output_path,
        "format": "bestvideo[height<=1080]+bestaudio/best[height<=1080]/best",
        "quiet": True,
        "no_warnings": True,
        "sleep_interval": 1,
        "max_sleep_interval": 3,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            title = info.get("title", "video")
            ext = info.get("ext", "mp4")

        actual_path = os.path.join(DOWNLOAD_DIR, f"{file_id}.{ext}")

        return jsonify({
            "status": "ok",
            "file_id": file_id,
            "title": title,
            "ext": ext,
            "download_url": f"/file/{file_id}.{ext}"
        })

    except yt_dlp.utils.DownloadError as e:
        return jsonify({"error": str(e)}), 500


@app.route("/file/<filename>", methods=["GET"])
def serve_file(filename):
    path = os.path.join(DOWNLOAD_DIR, filename)
    if not os.path.exists(path):
        return jsonify({"error": "Fichero no encontrado o expirado"}), 404
    return send_file(path, as_attachment=True)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
