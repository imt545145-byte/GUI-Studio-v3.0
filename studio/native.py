"""طبقة التنزيل الحقيقية (QtNetwork) — تُستخدم في معاينة المحرر وفي تطبيق EXE المصدّر عبر QWebChannel.
تنزّل أي رابط ملف مباشر، وتحلل صفحات الويب لاستخراج روابط الملفات/الفيديو/الصوت المنشورة فيها."""
import html as _html
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
from urllib.parse import quote, urljoin, urlparse, unquote

from PySide6.QtCore import QObject, Signal, Slot, QUrl, QFile, QIODevice, QStandardPaths, QElapsedTimer, QRectF
from PySide6.QtGui import QDesktopServices, QPainterPath, QRegion
from PySide6.QtNetwork import QNetworkAccessManager, QNetworkRequest, QNetworkReply
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWebEngineCore import QWebEngineSettings

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36 GUIStudio"
MOBILE_UA = "Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Mobile Safari/537.36"
KINDS = {
    "video": {".mp4", ".mkv", ".webm", ".mov", ".avi", ".m4v", ".flv", ".wmv", ".ts"},
    "audio": {".mp3", ".wav", ".flac", ".m4a", ".aac", ".ogg", ".opus", ".wma"},
    "image": {".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp", ".svg"},
    "archive": {".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".xz", ".iso"},
    "document": {".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".txt", ".epub", ".csv"},
    "app": {".exe", ".msi", ".apk", ".dmg", ".deb", ".appimage"},
}
EXT2KIND = {e: k for k, v in KINDS.items() for e in v}
ORDER = {"video": 0, "audio": 1, "archive": 2, "document": 3, "app": 4, "image": 5, "file": 6}
MAX_HTML = 3 * 1024 * 1024
MEDIA_EXTS = {".mp3", ".wav", ".ogg", ".opus", ".m4a", ".aac", ".flac", ".wma",
              ".mp4", ".webm", ".mkv", ".mov", ".avi", ".m4v"}


def _media_extension(path):
    """Return a usable media extension, including for files named without an extension."""
    ext = path.suffix.lower()
    if ext in MEDIA_EXTS:
        return ext
    try:
        head = path.read_bytes()[:64]
    except OSError:
        return ""
    if head.startswith(b"ID3") or head[:2] in (b"\xff\xfb", b"\xff\xf3", b"\xff\xf2"):
        return ".mp3"
    if head.startswith(b"RIFF") and b"WAVE" in head[:16]:
        return ".wav"
    if head.startswith(b"OggS"):
        return ".ogg"
    if head.startswith(b"fLaC"):
        return ".flac"
    if head.startswith(b"\x1a\x45\xdf\xa3"):
        return ".webm"
    if len(head) >= 12 and head[4:8] == b"ftyp":
        return ".mp4"
    return ""


def _kind(url_or_name):
    ext = os.path.splitext(urlparse(url_or_name).path)[1].lower()
    return EXT2KIND.get(ext, "file"), ext


def _safe(name):
    name = re.sub(r'[<>:"/\\|?*\x00-\x1f]+', "_", name).strip(" .") or "download"
    return name[:150]


def _unique(path):
    base, ext = os.path.splitext(path)
    i = 1
    while os.path.exists(path):
        path = f"{base} ({i}){ext}"
        i += 1
    return path


def _disp_name(header):
    if not header:
        return ""
    m = re.search(r"filename\*\s*=\s*[^']*''([^;]+)", header, re.I) or re.search(r'filename\s*=\s*"?([^";]+)"?', header, re.I)
    return unquote(m.group(1)).strip() if m else ""


def parse_links(page_html, base_url):
    """يستخرج روابط الملفات المنشورة في صفحة HTML (بدون كسر حماية أو DRM)."""
    found, seen = [], set()

    def add(u, why):
        u = _html.unescape(u or "").strip()
        if not u or u.startswith(("data:", "javascript:", "blob:", "#", "mailto:")):
            return
        full = urljoin(base_url, u)
        if full in seen or not full.startswith(("http://", "https://")):
            return
        k, ext = _kind(full)
        if k == "file" and why in ("a",):
            return
        seen.add(full)
        name = _safe(unquote(os.path.basename(urlparse(full).path)) or ("file" + ext))
        found.append({"url": full, "name": name, "kind": k, "via": why})
    for m in re.finditer(r"<(?:video|audio|source)\b[^>]*?\bsrc=[\"']([^\"']+)[\"']", page_html, re.I): add(m.group(1), "player")
    for m in re.finditer(r"<meta[^>]+(?:property|name)=[\"']og:(?:video|audio|image)(?::(?:url|secure_url))?[\"'][^>]*content=[\"']([^\"']+)[\"']", page_html, re.I): add(m.group(1), "meta")
    for m in re.finditer(r"<meta[^>]+content=[\"']([^\"']+)[\"'][^>]*(?:property|name)=[\"']og:(?:video|audio|image)(?::(?:url|secure_url))?[\"']", page_html, re.I): add(m.group(1), "meta")
    for m in re.finditer(r"\"(?:contentUrl|embedUrl|file|src|url)\"\s*:\s*\"(https?:[^\"\\]+\.(?:mp4|webm|mkv|mp3|m4a|wav|zip|pdf)[^\"\\]*)\"", page_html, re.I): add(m.group(1).replace("\\/", "/"), "json")
    for m in re.finditer(r"<a\b[^>]*?\bhref=[\"']([^\"']+)[\"']", page_html, re.I): add(m.group(1), "a")
    found.sort(key=lambda x: ORDER.get(x["kind"], 9))
    return found[:80]


class NativeBridge(QObject):
    analyzed = Signal(str, str)               # job, json
    progress = Signal(str, float, float, float)  # job, received, total, bytes/sec
    finished = Signal(str, bool, str)         # job, ok, path-or-error

    def __init__(self, window=None):
        super().__init__()
        self.window = window
        self.nam = QNetworkAccessManager(self)
        self.jobs = {}
        self.embedded_views = {}
        self._cpu_times_previous = None

    @Slot(str, str, float, float, float, float, float, float, str)
    def showEmbeddedWebView(self, key, url, x, y, width, height, radius=0, stroke_width=0, stroke_color="transparent"):
        """Render a full external site in a native view over a GUI WebView slot."""
        if not isinstance(url, str) or not url.lower().startswith(("http://", "https://")):
            return
        parent = getattr(self.window, "view", None)
        if parent is None:
            return
        view = self.embedded_views.get(key)
        if view is None:
            view = QWebEngineView(parent)
            view.settings().setAttribute(QWebEngineSettings.WebAttribute.PlaybackRequiresUserGesture, False)
            view.settings().setAttribute(QWebEngineSettings.WebAttribute.FullScreenSupportEnabled, True)
            view.page().setAudioMuted(False)
            self.embedded_views[key] = view
        view.setGeometry(max(0, int(x)), max(0, int(y)), max(2, int(width)), max(2, int(height)))
        radius = max(0, int(radius))
        stroke_width = max(0, int(stroke_width))
        view.page().profile().setHttpUserAgent(MOBILE_UA if width <= 500 else UA)
        view.setStyleSheet(
            f"QWebEngineView{{border:{stroke_width}px solid {stroke_color};"
            f"border-radius:{radius}px;background:#000;}}"
        )
        mask_path = QPainterPath()
        mask_path.addRoundedRect(QRectF(view.rect()), float(radius), float(radius))
        view.setMask(QRegion(mask_path.toFillPolygon().toPolygon()))
        if view.property("embeddedUrl") != url:
            view.setProperty("embeddedUrl", url)
            view.load(QUrl(url))
        view.raise_()
        view.show()

    @Slot(str)
    def hideEmbeddedWebView(self, key):
        view = self.embedded_views.pop(key, None)
        if view is not None:
            view.deleteLater()

    # ---------- أوامر التطبيق للـ Script Host ----------
    @Slot()
    def closeApp(self):
        """إغلاق نافذة Play أو التطبيق المصدّر عبر QWebChannel."""
        if self.window is not None and hasattr(self.window, "close"):
            self.window.close()

    @Slot()
    def minimizeApp(self):
        """تصغير نافذة Play أو التطبيق المصدّر عبر QWebChannel."""
        if self.window is not None and hasattr(self.window, "showMinimized"):
            self.window.showMinimized()

    @Slot(str, result=bool)
    def openEdge(self, url):
        """فتح رابط في Microsoft Edge المثبت، بدون تغيير المتصفح الافتراضي."""
        if not re.match(r"^https?://", url or "", re.I):
            return False
        candidates = []
        if os.name == "nt":
            local = os.environ.get("LOCALAPPDATA", "")
            pf = os.environ.get("PROGRAMFILES", r"C:\Program Files")
            pf86 = os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)")
            candidates += [
                os.path.join(local, "Microsoft", "Edge", "Application", "msedge.exe"),
                os.path.join(pf, "Microsoft", "Edge", "Application", "msedge.exe"),
                os.path.join(pf86, "Microsoft", "Edge", "Application", "msedge.exe"),
            ]
            found = next((p for p in candidates if os.path.isfile(p)), None) or shutil.which("msedge.exe")
            if not found:
                return False
            try:
                subprocess.Popen([found, "--new-window", url], close_fds=True)
                return True
            except OSError:
                return False
        return False

    @Slot(result=bool)
    def openDiscord(self):
        """تشغيل تطبيق Discord المكتبي المثبت، بدون فتح نسخة الويب."""
        if os.name != "nt":
            return False
        local = os.environ.get("LOCALAPPDATA", "")
        appdata = os.environ.get("APPDATA", "")
        pf = os.environ.get("PROGRAMFILES", r"C:\Program Files")
        pf86 = os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)")
        candidates = [
            os.path.join(local, "Discord", "Update.exe"),
            os.path.join(appdata, "Discord", "Update.exe"),
            os.path.join(pf, "Discord", "Discord.exe"),
            os.path.join(pf86, "Discord", "Discord.exe"),
        ]
        found = next((p for p in candidates if os.path.isfile(p)), None) or shutil.which("Discord.exe")
        if not found:
            return False
        try:
            args = [found, "--processStart", "Discord.exe"] if os.path.basename(found).lower() == "update.exe" else [found]
            subprocess.Popen(args, close_fds=True)
            return True
        except OSError:
            return False

    @Slot(str, result=str)
    def scanMedia(self, folder):
        """فحص مجلد Windows وتحويل كل ملف وسائط إلى OGG/WebM يدعمه Chromium."""
        source = Path(folder).expanduser()
        server = getattr(self.window, "server", None)
        if not source.is_dir() or server is None:
            return "[]"
        key = hashlib.sha1(str(source.resolve()).encode("utf-8", "ignore")).hexdigest()[:16]
        dest = Path(server.root) / "_user_media" / key
        dest.mkdir(parents=True, exist_ok=True)
        result = []
        # In the editor this module lives inside ``studio``; in an exported
        # EXE it is copied as the top-level ``native_bridge.py`` module.
        try:
            from . import webmedia
        except ImportError:
            import webmedia
        for src in sorted(source.rglob("*"), key=lambda p: str(p).lower()):
            if not src.is_file():
                continue
            try:
                converted, error = webmedia.to_web(src, dest)
            except Exception:
                continue
            if not converted or not Path(converted).is_file():
                continue
            try:
                rel = Path(converted).relative_to(Path(server.root)).as_posix()
                result.append({"name": src.name, "url": server.url("/".join(quote(x) for x in rel.split("/")))})
            except (OSError, ValueError):
                continue
        return json.dumps(result, ensure_ascii=False)

    def _request(self, url):
        r = QNetworkRequest(QUrl(url))
        r.setAttribute(QNetworkRequest.RedirectPolicyAttribute, QNetworkRequest.NoLessSafeRedirectPolicy)
        r.setHeader(QNetworkRequest.UserAgentHeader, UA)
        r.setRawHeader(b"Accept", b"*/*")
        r.setTransferTimeout(60000)
        return r

    # ---------- أدوات ----------
    @Slot(result=str)
    def defaultFolder(self):
        return QStandardPaths.writableLocation(QStandardPaths.DownloadLocation) or os.path.expanduser("~")

    @Slot(result=str)
    def pickFolder(self):
        from PySide6.QtWidgets import QFileDialog
        return QFileDialog.getExistingDirectory(self.window, "Choose download folder", self.defaultFolder())

    @Slot(str)
    def reveal(self, path):
        p = path if os.path.isdir(path) else os.path.dirname(path)
        QDesktopServices.openUrl(QUrl.fromLocalFile(p))

    @Slot(str, result=bool)
    def openUrl(self, url):
        """فتح رابط HTTP/HTTPS في المتصفح الافتراضي لنظام Windows."""
        if not re.match(r"^https?://", url or "", re.I):
            return False
        return bool(QDesktopServices.openUrl(QUrl(url)))

    # ---------- معلومات ذاكرة النظام ----------
    @Slot(str)
    def memoryInfo(self, job):
        """إرجاع استخدام RAM الفعلي من Windows عبر GlobalMemoryStatusEx."""
        try:
            if os.name != "nt":
                raise OSError("قراءة RAM المباشرة متاحة حالياً على Windows فقط")
            import ctypes
            from ctypes import wintypes

            class MEMORYSTATUSEX(ctypes.Structure):
                _fields_ = [
                    ("dwLength", wintypes.DWORD),
                    ("dwMemoryLoad", wintypes.DWORD),
                    ("ullTotalPhys", ctypes.c_ulonglong),
                    ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong),
                    ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong),
                    ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
                ]

            status = MEMORYSTATUSEX()
            status.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
            if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
                raise ctypes.WinError()
            total = int(status.ullTotalPhys)
            available = int(status.ullAvailPhys)
            used = max(0, total - available)
            percent = round((used / total) * 100, 1) if total else 0
            result = {
                "ok": True,
                "percent": percent,
                "totalBytes": total,
                "usedBytes": used,
                "availableBytes": available,
                "totalGB": round(total / (1024 ** 3), 2),
                "usedGB": round(used / (1024 ** 3), 2),
                "availableGB": round(available / (1024 ** 3), 2),
            }
        except Exception as exc:
            result = {"ok": False, "error": str(exc)}
        self.analyzed.emit(job, json.dumps(result, ensure_ascii=False))

    # ---------- معلومات استخدام المعالج ----------
    @Slot(str)
    def cpuInfo(self, job):
        """إرجاع نسبة استخدام CPU الفعلية من Windows عبر GetSystemTimes.

        تعتمد القراءة على الفرق بين عينتين؛ لذلك قد تكون أول قراءة 0.0،
        وتصبح القراءات التالية فعلية بعد مرور فترة بين الاستدعاءات.
        """
        try:
            if os.name != "nt":
                raise OSError("قراءة CPU المباشرة متاحة حالياً على Windows فقط")
            import ctypes
            from ctypes import wintypes

            class FILETIME(ctypes.Structure):
                _fields_ = [("dwLowDateTime", wintypes.DWORD),
                            ("dwHighDateTime", wintypes.DWORD)]

            idle = FILETIME()
            kernel = FILETIME()
            user = FILETIME()
            if not ctypes.windll.kernel32.GetSystemTimes(
                ctypes.byref(idle), ctypes.byref(kernel), ctypes.byref(user)
            ):
                raise ctypes.WinError()

            def as_int(ft):
                return (int(ft.dwHighDateTime) << 32) | int(ft.dwLowDateTime)

            current = (as_int(idle), as_int(kernel), as_int(user))
            previous = self._cpu_times_previous
            self._cpu_times_previous = current

            if previous is None:
                percent = 0.0
            else:
                idle_delta = max(0, current[0] - previous[0])
                kernel_delta = max(0, current[1] - previous[1])
                user_delta = max(0, current[2] - previous[2])
                total_delta = kernel_delta + user_delta
                busy_delta = max(0, total_delta - idle_delta)
                percent = round((busy_delta / total_delta) * 100, 1) if total_delta else 0.0
                percent = min(100.0, max(0.0, percent))

            result = {"ok": True, "percent": percent}
        except Exception as exc:
            result = {"ok": False, "error": str(exc)}
        self.analyzed.emit(job, json.dumps(result, ensure_ascii=False))

    # ---------- تحليل رابط ----------
    @Slot(str, str)
    def analyze(self, job, url):
        def done(obj):
            self.analyzed.emit(job, json.dumps(obj, ensure_ascii=False))
        if not re.match(r"^https?://", url or "", re.I):
            return done({"ok": False, "error": "الرابط لازم يبدأ بـ http:// أو https://"})
        reply = self.nam.get(self._request(url))
        st = {"buf": bytearray(), "done": False}
        self.jobs["a" + job] = reply

        def finish(obj):
            if st["done"]:
                return
            st["done"] = True
            done(obj)

        def check_headers():
            ctype = (reply.header(QNetworkRequest.ContentTypeHeader) or "").lower()
            disp = bytes(reply.rawHeader("Content-Disposition")).decode("latin1")
            if ctype and "html" not in ctype and "xml" not in ctype and "json" not in ctype and not ctype.startswith("text/") or "attachment" in disp.lower():
                final = reply.url().toString()
                k, ext = _kind(final)
                size = reply.header(QNetworkRequest.ContentLengthHeader)
                name = _safe(_disp_name(disp) or unquote(os.path.basename(reply.url().path())) or "download")
                finish({"ok": True, "page": final, "title": name, "direct": True, "items": [
                    {"url": final, "name": name, "kind": k if k != "file" else (ctype.split("/")[0] if ctype.split("/")[0] in ORDER else "file"),
                     "size": int(size) if size else 0, "via": "direct"}]})
                reply.abort()
                return True
            return False

        def on_ready():
            if st["done"]:
                return
            if not st["buf"] and check_headers():
                return
            st["buf"] += bytes(reply.readAll())
            if len(st["buf"]) > MAX_HTML:
                parse_now()
                reply.abort()

        def parse_now():
            text = bytes(st["buf"]).decode("utf-8", "replace")
            base = reply.url().toString()
            tm = re.search(r"<title[^>]*>(.*?)</title>", text, re.I | re.S)
            items = parse_links(text, base)
            finish({"ok": True, "page": base, "direct": False, "title": _html.unescape(tm.group(1).strip()) if tm else base, "items": items,
                    "note": "" if items else "ما لقيت روابط ملفات مباشرة في هذه الصفحة. مواقع البث المحمي (DRM) أو التي تخفي الملف خلف مشغّل متخصص ما تكشف رابطاً مباشراً."})

        def on_finished():
            if st["done"]:
                return
            if reply.error() != QNetworkReply.NoError and not st["buf"]:
                return finish({"ok": False, "error": reply.errorString()})
            if not st["buf"] and check_headers():
                return
            st["buf"] += bytes(reply.readAll())
            parse_now()
        reply.readyRead.connect(on_ready)
        reply.finished.connect(on_finished)
        reply.finished.connect(lambda: self.jobs.pop("a" + job, None))

    # ---------- تنزيل ----------
    @Slot(str, str, str, str)
    def download(self, job, url, folder, filename):
        if not re.match(r"^https?://", url or "", re.I):
            return self.finished.emit(job, False, "الرابط لازم يبدأ بـ http:// أو https://")
        folder = folder or self.defaultFolder()
        os.makedirs(folder, exist_ok=True)
        reply = self.nam.get(self._request(url))
        j = {"reply": reply, "file": None, "path": "", "tmp": "", "timer": QElapsedTimer(), "cancel": False, "name": filename}
        j["timer"].start()
        self.jobs["d" + job] = j

        def open_file():
            if j["file"] is not None:
                return True
            ctype = (reply.header(QNetworkRequest.ContentTypeHeader) or "").lower()
            disp = bytes(reply.rawHeader("Content-Disposition")).decode("latin1")
            name = _safe(j["name"] or _disp_name(disp) or unquote(os.path.basename(reply.url().path())) or "download")
            if not j["name"] and "html" in ctype and "attachment" not in disp.lower():
                j["cancel"] = True
                j["err"] = "هذا الرابط صفحة ويب وليس ملفاً — استخدم Analyze لاستخراج روابط الملفات منها."
                reply.abort()
                return False
            if not os.path.splitext(name)[1]:
                ext = {"video/mp4": ".mp4", "audio/mpeg": ".mp3", "application/zip": ".zip", "application/pdf": ".pdf", "image/jpeg": ".jpg",
                       "image/png": ".png", "video/webm": ".webm"}.get(ctype.split(";")[0], "")
                name += ext
            j["path"] = _unique(os.path.join(folder, name))
            j["tmp"] = j["path"] + ".part"
            f = QFile(j["tmp"])
            if not f.open(QIODevice.WriteOnly):
                j["cancel"] = True
                j["err"] = "تعذر إنشاء الملف: " + f.errorString()
                reply.abort()
                return False
            j["file"] = f
            return True

        def on_ready():
            if open_file():
                j["file"].write(reply.readAll())

        def on_progress(rec, tot):
            el = max(0.001, j["timer"].elapsed() / 1000.0)
            self.progress.emit(job, float(rec), float(tot), rec / el)

        def on_finished():
            self.jobs.pop("d" + job, None)
            ok = reply.error() == QNetworkReply.NoError and not j["cancel"]
            status = reply.attribute(QNetworkRequest.HttpStatusCodeAttribute)
            if j["file"] is not None:
                if ok:
                    j["file"].write(reply.readAll())
                j["file"].close()
            if ok and status and int(status) >= 400:
                ok = False
                j["err"] = f"HTTP {status}"
            if ok and j["file"] is not None:
                try:
                    os.replace(j["tmp"], j["path"])
                except OSError as e:
                    return self.finished.emit(job, False, str(e))
                return self.finished.emit(job, True, j["path"])
            if j["file"] is not None and os.path.exists(j["tmp"]):
                try:
                    os.remove(j["tmp"])
                except OSError:
                    pass
            if ok and j["file"] is None:
                return self.finished.emit(job, False, "الرد فاضي")
            msg = "تم الإلغاء" if j["cancel"] and "err" not in j else j.get("err") or reply.errorString()
            self.finished.emit(job, False, msg)
        reply.readyRead.connect(on_ready)
        reply.downloadProgress.connect(on_progress)
        reply.finished.connect(on_finished)

    @Slot(str)
    def cancel(self, job):
        j = self.jobs.get("d" + job)
        if j:
            j["cancel"] = True
            j["reply"].abort()


def qwebchannel_js():
    """نص qwebchannel.js من موارد Qt — يُدمج داخل الصفحة لأن تحميله عبر qrc: من صفحة file: قد يُمنع."""
    f = QFile(":/qtwebchannel/qwebchannel.js")
    if f.open(QIODevice.ReadOnly):
        return bytes(f.readAll()).decode("utf-8", "replace")
    return ""
