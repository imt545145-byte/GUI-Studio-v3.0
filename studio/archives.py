"""فتح الحاويات وقراءة محتوياتها: ZIP/APK/JAR/NW/SFX، Electron (asar)، تطبيقات PyInstaller (EXE/ELF)، أو أي ملف ثنائي (قص الصور المدمجة)."""
import json
import os
import re
import shutil
import struct
import zipfile
import zlib
from collections import Counter
from pathlib import Path

LANGS = {
    ".ts": "TypeScript", ".tsx": "TypeScript/React", ".js": "JavaScript", ".jsx": "JavaScript/React", ".mjs": "JavaScript", ".vue": "Vue",
    ".svelte": "Svelte", ".html": "HTML", ".htm": "HTML", ".css": "CSS", ".scss": "SCSS", ".sass": "Sass", ".less": "Less",
    ".sql": "SQL", ".py": "Python", ".java": "Java", ".kt": "Kotlin", ".kts": "Kotlin", ".cs": "C#", ".xaml": "XAML", ".vb": "VB.NET",
    ".cpp": "C++", ".cc": "C++", ".c": "C", ".h": "C/C++ header", ".swift": "Swift", ".dart": "Dart/Flutter", ".go": "Go", ".rs": "Rust",
    ".php": "PHP", ".rb": "Ruby", ".xml": "XML", ".json": "JSON", ".yaml": "YAML", ".yml": "YAML", ".ui": "Qt Designer", ".qml": "QML",
    ".fxml": "JavaFX FXML", ".md": "Markdown", ".razor": "Blazor", ".cshtml": "Razor", ".ejs": "EJS", ".hbs": "Handlebars", ".pug": "Pug",
    ".gradle": "Gradle", ".sh": "Shell", ".bat": "Batch", ".ps1": "PowerShell",
}
SOURCE_TEXT_EXTS = set(LANGS) | {".scss", ".sass", ".less", ".toml", ".ini", ".cfg", ".conf", ".txt", ".dockerfile", ".graphql", ".gql", ".proto"}
FRAMEWORK_PREFIXES = ("PySide6/", "PySide2/", "PyQt5/", "PyQt6/", "shiboken6/", "shiboken2/", "qt5_plugins/", "qt6_plugins/", "certifi/", "numpy/", "PIL/", "cryptography/",
                      "lib2to3/", "setuptools/", "pkg_resources/", "tcl/", "tk/", "tcl8", "tk8", "_tcl_data/", "_tk_data/", "encodings/", "unittest/", "email/", "http/", "xml/", "wx/", "kivy/", "pygame/")
SKIP_DIRS = {"node_modules", ".git", "__pycache__", ".idea", ".vscode", "venv", ".venv", "build_cache", ".gradle", "Pods", "target", ".dart_tool"}
WANT_EXT = {".html", ".htm", ".css", ".js", ".json", ".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".ico", ".webm", ".mp4", ".mp3", ".ogg",
            ".wav", ".woff", ".woff2", ".ttf", ".otf", ".txt", ".xml", ".ui", ".qml", ".sql", ".md", ".map", ".wasm", ".glb", ".mjs"}
WANT_DIRS = ("www/", "static/", "assets/", "public/", "web/", "resources/", "templates/", "ui/", "dist/", "build/", "app/", "html/", "frontend/")
IMG_SIGS = [(b"\x89PNG\r\n\x1a\n", b"IEND\xaeB`\x82", ".png", 8), (b"\xff\xd8\xff", b"\xff\xd9", ".jpg", 2), (b"GIF89a", b";", ".gif", 1), (b"GIF87a", b";", ".gif", 1)]


def census(root):
    """يحصي اللغات والملفات في المجلد — ليفهم البرنامج نوع المشروع."""
    c, n = Counter(), 0
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if d not in SKIP_DIRS]
        for f in fn:
            n += 1
            e = os.path.splitext(f)[1].lower()
            if e in LANGS:
                c[LANGS[e]] += 1
    return c, n


# ---------------- ZIP / APK / JAR ----------------
def _safe_extract_zip(zf, dest, limit=800 * 1024 * 1024):
    total = 0
    for info in zf.infolist():
        name = info.filename
        if name.endswith("/") or ".." in Path(name).parts or name.startswith("/"):
            continue
        total += info.file_size
        if total > limit:
            break
        out = Path(dest) / name
        out.parent.mkdir(parents=True, exist_ok=True)
        with zf.open(info) as src, open(out, "wb") as dst:
            shutil.copyfileobj(src, dst)


# ---------------- Electron asar ----------------
def extract_asar(path, dest):
    data = open(path, "rb").read()
    header_pickle = struct.unpack("<I", data[4:8])[0]
    jlen = struct.unpack("<I", data[12:16])[0]
    header = json.loads(data[16:16 + jlen].decode("utf-8"))
    base = 8 + header_pickle
    n = 0

    def walk(node, rel):
        nonlocal n
        for name, ent in (node.get("files") or {}).items():
            p = Path(dest) / rel / name
            if "files" in ent:
                walk(ent, str(Path(rel) / name))
            elif "offset" in ent and not ent.get("unpacked"):
                p.parent.mkdir(parents=True, exist_ok=True)
                off = base + int(ent["offset"])
                p.write_bytes(data[off:off + int(ent["size"])])
                n += 1
    walk(header, "")
    return n


# ---------------- PyInstaller ----------------
PYI_MAGIC = b"MEI\x0c\x0b\x0a\x0b\x0e"


def extract_pyinstaller(path, dest):
    """يقرأ أرشيف PyInstaller المدمج في EXE/ELF ويستخرج ملفات البيانات (واجهات HTML، صور، أصوات…). يرجع (عدد, ملاحظات)."""
    size = os.path.getsize(path)
    with open(path, "rb") as f:
        tail = min(size, 4 * 1024 * 1024)
        f.seek(size - tail)
        blob = f.read(tail)
        i = blob.rfind(PYI_MAGIC)
        if i < 0:
            return 0, []
        cookie_pos = size - tail + i
        if len(blob) - i < 88:
            return 0, []
        _, pkg_len, toc, toc_len, pyver, pylib = struct.unpack("!8sIIii64s", blob[i:i + 88])
        overlay = size - (pkg_len + (size - cookie_pos - 88))
        f.seek(overlay + toc)
        entries, parsed = [], 0
        while parsed < toc_len:
            es = struct.unpack("!i", f.read(4))[0]
            if es <= 18:
                break
            pos, csize, usize, cflag, typ, name = struct.unpack("!IIIBc%ds" % (es - 18), f.read(es - 4))
            entries.append((name.decode("utf-8", "replace").rstrip("\0"), typ.decode("latin1"), pos, csize, cflag))
            parsed += es
        n, notes, pyc = 0, [], 0
        for name, typ, pos, csize, cflag in entries:
            ext = os.path.splitext(name)[1].lower()
            if ext in (".pyc", ".pyd", ".dll", ".so") or typ in ("m", "M", "z", "Z", "s", "b", "o", "d") and ext not in WANT_EXT:
                pyc += 1 if typ in ("m", "M", "s") else 0
                continue
            nm = name.replace("\\", "/")
            if nm.startswith(FRAMEWORK_PREFIXES) or "/site-packages/" in nm or "/Qt/" in nm or "/Qt6/" in nm:
                continue
            if not (ext in WANT_EXT or nm.startswith(WANT_DIRS)):
                continue
            if ".." in Path(name).parts or csize > 400 * 1024 * 1024:
                continue
            f.seek(overlay + pos)
            raw = f.read(csize)
            if cflag == 1:
                try:
                    raw = zlib.decompress(raw)
                except zlib.error:
                    continue
            out = Path(dest) / name
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(raw)
            n += 1
        if pyc:
            notes.append(f"{pyc} وحدة Python مترجمة (bytecode) — منطق البرنامج نفسه ما يتحول لتصميم، فقط واجهاته وملفاته")
        notes.append(f"Python {pyver // 100}.{pyver % 100}")
        return n, notes


# ---------------- قص الصور من ملف ثنائي ----------------
def carve_images(path, dest, limit=60):
    """يستخرج صور PNG/JPG/GIF المدمجة داخل أي ملف ثنائي (موارد .NET/Delphi/C++…)."""
    data = open(path, "rb").read(300 * 1024 * 1024)
    out, n = [], 0
    for start_sig, end_sig, ext, tail_len in IMG_SIGS:
        pos = 0
        while n < limit:
            s = data.find(start_sig, pos)
            if s < 0:
                break
            e = data.find(end_sig, s + len(start_sig))
            if e < 0:
                break
            blob = data[s:e + (len(end_sig) if ext != ".png" else len(end_sig))]
            pos = e + len(end_sig)
            if len(blob) < 90 or len(blob) > 15 * 1024 * 1024:
                continue
            p = Path(dest) / f"carved_{n:03d}{ext}"
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(blob)
            out.append(str(p))
            n += 1
    return out


# ---------------- الواجهة الرئيسية ----------------
def unpack(source, workdir):
    """يرجع (مجلد_الجذر, ملاحظات[], صور_مقصوصة[])."""
    src = Path(str(source).strip().strip('"'))
    work = Path(workdir)
    work.mkdir(parents=True, exist_ok=True)
    notes, carved = [], []
    if src.is_dir():
        root = src
        for asar in list(src.rglob("app.asar"))[:2]:
            d = work / "asar_app"
            n = extract_asar(asar, d)
            notes.append(f"Electron: فُكّ {asar.name} ({n} ملف)")
            root = d
        return root, notes, carved
    ext = src.suffix.lower()
    if ext == ".asar":
        n = extract_asar(src, work / "asar")
        notes.append(f"Electron asar: {n} ملف")
        return work / "asar", notes, carved
    if zipfile.is_zipfile(src):
        with zipfile.ZipFile(src) as z:
            _safe_extract_zip(z, work / "zip")
        kind = {".apk": "حزمة Android (APK)", ".jar": "Java JAR", ".aab": "Android bundle", ".nw": "NW.js"}.get(ext, "أرشيف ZIP")
        notes.append(f"{kind}: فُكّ بالكامل")
        root = work / "zip"
        for asar in list(root.rglob("app.asar"))[:1]:
            n = extract_asar(asar, work / "asar_app")
            notes.append(f"Electron داخل الحزمة: {n} ملف")
            root = work / "asar_app"
        return root, notes, carved
    if src.is_file() and ext in SOURCE_TEXT_EXTS:
        try:
            raw = src.read_bytes()
            if len(raw) <= 20 * 1024 * 1024 and b"\x00" not in raw:
                raw.decode("utf-8-sig")
                dest = work / "single_source" / src.name
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dest)
                notes.append(f"ملف مصدر نصي: {src.name}")
                return work / "single_source", notes, carved
        except (OSError, UnicodeError):
            pass
    # ملف ثنائي: PyInstaller؟ Electron مدمج؟ ثم قص الصور
    if src.is_file():
        try:
            n, pn = extract_pyinstaller(src, work / "pyinstaller")
        except Exception:
            n, pn = 0, []
        if n:
            notes.append(f"تطبيق PyInstaller: استخرجت {n} ملف مدمج")
            notes += pn
            root = work / "pyinstaller"
            return root, notes, carved
        head = src.read_bytes()[:4096]
        if src.name.endswith(".asar") or b'"files"' in head[:1024]:
            try:
                n = extract_asar(src, work / "asar")
                notes.append(f"asar: {n} ملف")
                return work / "asar", notes, carved
            except Exception:
                pass
        carved = carve_images(src, work / "carved")
        if head[:2] == b"MZ":
            notes.append("ملف ويندوز تنفيذي أصلي (Native/.NET/C++): ما أقدر أعيد بناء تخطيط نوافذه من الكود المترجم" + (f"، لكن استخرجت {len(carved)} صورة/أيقونة مدمجة فيه" if carved else ""))
        else:
            notes.append("ملف ثنائي غير معروف" + (f" — استخرجت {len(carved)} صورة" if carved else ""))
        return work / "carved", notes, carved
    raise FileNotFoundError(f"المصدر غير موجود: {src}")
