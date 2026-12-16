"""تحويل أي صيغة صوت/فيديو لصيغ يشغّلها Chromium داخل Qt (WebM / OGG) — ffmpeg مدمج عبر imageio-ffmpeg."""
import hashlib
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

SAFE_VIDEO = {".webm", ".ogv"}
SAFE_AUDIO = {".mp3", ".wav", ".ogg", ".opus", ".flac"}
VIDEO_EXT = {".mp4", ".mov", ".m4v", ".mkv", ".avi", ".flv", ".wmv", ".ts", ".3gp", ".mpg", ".mpeg", ".webm", ".ogv"}
AUDIO_EXT = {".mp3", ".wav", ".ogg", ".oga", ".opus", ".flac", ".m4a", ".aac", ".wma", ".aiff", ".aif", ".amr", ".mka"}


def ffmpeg_exe():
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return shutil.which("ffmpeg")


def kind_of(path):
    e = os.path.splitext(str(path))[1].lower()
    return "video" if e in VIDEO_EXT else "audio" if e in AUDIO_EXT else None


def needs_transcode(path):
    e = os.path.splitext(str(path))[1].lower()
    k = kind_of(path)
    return (k == "video" and e not in SAFE_VIDEO) or (k == "audio" and e not in SAFE_AUDIO)


def to_web(src, dst_dir):
    """يرجع (مسار_الناتج, رسالة_خطأ). الناتج يُخزَّن مؤقتاً ولا يُحوَّل مرتين."""
    ff = ffmpeg_exe()
    if not ff:
        return None, "ffmpeg غير متوفر — ثبّت الحزمة:  pip install imageio-ffmpeg"
    k = kind_of(src)
    h = hashlib.sha1((os.path.abspath(src) + str(os.path.getmtime(src))).encode()).hexdigest()[:10]
    dst_dir = Path(dst_dir)
    dst_dir.mkdir(parents=True, exist_ok=True)
    dst = dst_dir / f"{h}_{Path(src).stem[:30]}".replace(" ", "_")
    dst = dst.with_suffix(".webm" if k == "video" else ".mp3")
    if dst.exists() and dst.stat().st_size > 0:
        return str(dst), ""
    cmd = [ff, "-y", "-loglevel", "error", "-i", str(src)]
    if k == "video":
        cmd += ["-c:v", "libvpx", "-deadline", "realtime", "-cpu-used", "8", "-b:v", "2500k", "-crf", "12", "-c:a", "libvorbis", "-b:a", "128k"]
    else:
        cmd += ["-vn", "-c:a", "libmp3lame", "-b:a", "192k"]
    tmp = str(dst) + ".tmp." + dst.suffix.lstrip(".")
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0) if sys.platform == "win32" else 0
    try:
        pr = subprocess.Popen(cmd + [tmp], stderr=subprocess.PIPE, creationflags=flags)
        try:
            from PySide6.QtWidgets import QApplication
            app = QApplication.instance()
        except Exception:
            app = None
        while pr.poll() is None:
            if app:
                app.processEvents()
            time.sleep(0.03)
        if pr.returncode == 0 and os.path.exists(tmp):
            os.replace(tmp, dst)
            return str(dst), ""
        err = (pr.stderr.read() or b"").decode("utf-8", "replace")[-300:]
        return None, "فشل التحويل: " + err.strip()
    except Exception as e:
        return None, str(e)


def has_audio_track(path):
    """هل في الملف مسار صوت؟ (يقرأ معلومات ffmpeg — أدق من QtMultimedia بدون جهاز صوت). يرجع None إذا تعذر."""
    ff = ffmpeg_exe()
    if not ff:
        return None
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0) if sys.platform == "win32" else 0
    try:
        r = subprocess.run([ff, "-hide_banner", "-i", str(path)], capture_output=True, timeout=15, creationflags=flags)
        txt = (r.stderr or b"").decode("utf-8", "replace")
        return bool(re.search(r"Stream #\d+:\d+.*?: Audio:", txt))
    except Exception:
        return None
