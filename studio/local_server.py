"""خادم محلي صغير (127.0.0.1 فقط) يقدّم ملفات التطبيق عبر http مع دعم Range (للتقديم داخل الفيديو/الصوت).
يستخدم في معاينة المحرر وفي تطبيق EXE المصدّر: يخلي الصوت المحلي، الفيديو من رابط، إطار الويب، fetch وlocalStorage تشتغل صح."""
import hashlib
import os
import re
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer


class _Handler(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def send_head(self):
        rng = self.headers.get("Range")
        path = self.translate_path(self.path)
        if not rng or not os.path.isfile(path):
            return super().send_head()
        m = re.match(r"bytes=(\d*)-(\d*)", rng)
        size = os.path.getsize(path)
        if not m:
            return super().send_head()
        a = int(m.group(1)) if m.group(1) else max(0, size - int(m.group(2) or 0))
        b = int(m.group(2)) if m.group(1) and m.group(2) else size - 1
        b = min(b, size - 1)
        if a > b:
            self.send_error(416)
            return None
        self.send_response(206)
        self.send_header("Content-Type", self.guess_type(path))
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Range", f"bytes {a}-{b}/{size}")
        self.send_header("Content-Length", str(b - a + 1))
        self.end_headers()
        f = open(path, "rb")
        f.seek(a)
        self._left = b - a + 1
        return f

    def copyfile(self, src, dst):
        left = getattr(self, "_left", None)
        if left is None:
            return super().copyfile(src, dst)
        try:
            while left > 0:
                chunk = src.read(min(65536, left))
                if not chunk:
                    break
                dst.write(chunk)
                left -= len(chunk)
        except (ConnectionError, OSError):
            pass
        finally:
            self._left = None


class AppServer:
    def __init__(self, root, key="app"):
        self.root = str(root)
        base = 41000 + int(hashlib.sha1(str(key).encode()).hexdigest()[:6], 16) % 4000   # منفذ ثابت لكل مشروع = localStorage ثابت
        self.httpd = None
        for port in list(range(base, base + 40)) + [0]:
            try:
                self.httpd = ThreadingHTTPServer(("127.0.0.1", port), partial(_Handler, directory=self.root))
                break
            except OSError:
                continue
        self.port = self.httpd.server_address[1]
        self.thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)
        self.thread.start()

    def url(self, page="index.html"):
        return f"http://127.0.0.1:{self.port}/{page}"

    def stop(self):
        if self.httpd:
            self.httpd.shutdown()
            self.httpd.server_close()
            self.httpd = None
