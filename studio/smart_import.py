"""الاستيراد الذكي الشامل: يقبل رابط موقع، HTML، مجلد مشروع، ZIP، APK، EXE، ملف مصدر… ويفهم محتواه ويبني التصميم.
يجمع: قارئ المتصفح (للويب) + قارئات الأكواد (Qt/WinForms/Swing/Python/Android/XAML/FXML) + مولّد تطبيق SQL + فك الحاويات."""
import json
import os
import re
import shutil
import tempfile
from collections import Counter
from pathlib import Path

from PySide6.QtCore import QObject, QProcess, QTimer, Signal

from . import archives
from .extractors import detect_and_parse
from .importer import SiteImporter, HAVE as HAVE_WEB
from .model import Node
from .sqlapp import parse_sql, build_sql_screens
from .uibuild import Builder, ir

BUILD_DIRS = ["dist", "build", "out", "www", "public", "docs", "site", "_site", "web", "html", "static", "assets/www", "assets/public", "app/src/main/assets/www",
              "app/src/main/assets/public", "client/dist", "frontend/dist", "build/web"]
FRAMEWORKS = [("next", "Next.js"), ("nuxt", "Nuxt"), ("react", "React"), ("vue", "Vue"), ("@angular/core", "Angular"), ("svelte", "Svelte"), ("solid-js", "SolidJS"),
              ("vite", "Vite"), ("webpack", "Webpack"), ("electron", "Electron"), ("@tauri-apps/api", "Tauri"), ("@capacitor/core", "Capacitor"), ("cordova", "Cordova"),
              ("typescript", "TypeScript"), ("tailwindcss", "Tailwind CSS"), ("bootstrap", "Bootstrap"), ("jquery", "jQuery"), ("express", "Express"), ("sass", "Sass")]

SOURCE_FILE_LANG = {
    ".js": "JavaScript", ".mjs": "JavaScript", ".cjs": "JavaScript", ".jsx": "JavaScript",
    ".ts": "TypeScript", ".tsx": "TypeScript", ".html": "HTML", ".htm": "HTML", ".vue": "HTML", ".svelte": "HTML",
    ".css": "CSS", ".scss": "CSS", ".sass": "CSS", ".less": "CSS", ".json": "JSON", ".jsonc": "JSON",
    ".py": "Python", ".lua": "Lua", ".java": "Java", ".kt": "Kotlin", ".kts": "Kotlin", ".cs": "C#",
    ".c": "C", ".h": "C", ".cc": "C++", ".cpp": "C++", ".cxx": "C++", ".hpp": "C++", ".swift": "Swift",
    ".m": "Objective-C", ".mm": "Objective-C", ".dart": "Dart", ".go": "Go", ".rs": "Rust", ".php": "PHP",
    ".rb": "Ruby", ".sql": "SQL", ".sh": "Shell", ".bash": "Shell", ".zsh": "Shell", ".ps1": "PowerShell",
    ".bat": "Shell", ".cmd": "Shell", ".xml": "XML", ".xaml": "XML", ".qml": "XML", ".ui": "XML", ".fxml": "XML",
    ".yaml": "YAML", ".yml": "YAML", ".toml": "YAML", ".ini": "YAML", ".cfg": "YAML", ".conf": "YAML",
    ".properties": "YAML", ".gradle": "Java", ".md": "Markdown", ".txt": "Markdown", ".graphql": "GraphQL",
    ".gql": "GraphQL", ".r": "R", ".mjs.map": "JSON", ".dockerfile": "Dockerfile", ".proto": "C",
    ".ejs": "HTML", ".hbs": "HTML", ".pug": "HTML", ".cshtml": "HTML", ".razor": "HTML", ".vb": "C#",
}
SOURCE_BASENAME_LANG = {"dockerfile": "Dockerfile", "makefile": "Shell", "gemfile": "Ruby", "rakefile": "Ruby",
                       "license": "Markdown", "readme": "Markdown", ".gitignore": "Shell", ".editorconfig": "YAML",
                       ".env.example": "Shell", ".env.sample": "Shell"}


def _walk(root, exts=None, limit=4000):
    out = []
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if d not in archives.SKIP_DIRS and not d.startswith(".")]
        for f in fn:
            if exts is None or os.path.splitext(f)[1].lower() in exts or f.lower().endswith(tuple(exts)):
                out.append(os.path.join(dp, f))
                if len(out) >= limit:
                    return out
    return out


def _is_source_html(path):
    try:
        t = Path(path).read_text(encoding="utf-8", errors="ignore")[:6000]
    except Exception:
        return False
    return bool(re.search(r'src=["\']/?src/[^"\']+\.(?:tsx?|jsx?|vue|svelte)', t))


def _templated(path):
    try:
        t = Path(path).read_text(encoding="utf-8", errors="ignore")[:20000]
    except Exception:
        return False
    return bool(re.search(r"\{\{|\{%|<%|<\?php|@\{|th:", t))


class SmartImporter(QObject):
    done = Signal(list, str)
    progress = Signal(str)

    def __init__(self, project, parent=None):
        super().__init__(parent)
        self.project = project
        import time as _t
        self.work = Path.home() / "GUIStudio_assets" / "imports" / f"import_{int(_t.time())}"
        self.work.mkdir(parents=True, exist_ok=True)
        self.screens, self.report, self.counts = [], [], Counter()
        self._proc = None

    def say(self, m):
        self.progress.emit(m)

    # ----------------------------------------------------------------
    def start(self, source, width=1280, height=720, full_page=True, allow_build=True):
        self.W, self.H, self.full, self.allow_build = int(width), int(height), full_page, allow_build
        src = str(source).strip().strip('"')
        if re.match(r"^https?://", src, re.I):
            self.report.append(f"🌐 موقع: {src}")
            return self._web([src])
        try:
            self.say("📦 جارٍ فتح المصدر وقراءة محتوياته…")
            self.root, notes, carved = archives.unpack(src, self.work / "unpacked")
        except Exception as e:
            self.report.append(f"✘ {e}")
            return self._finish()
        self.report += ["📦 " + n for n in notes]
        self.assets_root = str(self.root)
        census, nfiles = archives.census(self.root)
        if census:
            top = " • ".join(f"{k} {v}" for k, v in census.most_common(8))
            self.report.append(f"🔎 فهمت المشروع: {nfiles} ملف — {top}")
        pj = self.root / "package.json"
        self.pkg = {}
        if pj.exists():
            try:
                self.pkg = json.loads(pj.read_text(encoding="utf-8"))
                deps = {**self.pkg.get("dependencies", {}), **self.pkg.get("devDependencies", {})}
                fw = [n for k, n in FRAMEWORKS if k in deps]
                if fw:
                    self.report.append("🧩 تقنيات مكتشفة: " + "، ".join(fw))
            except Exception:
                pass
        if carved:
            self._carved_screen(carved)
        self._static_and_sql()
        self._pkg_is_binary = Path(src).suffix.lower() in (".apk", ".aab", ".exe", ".msi", ".jar", ".zip", ".nw", ".asar") if Path(src).is_file() else False
        self._web_phase()

    # ---------------- قارئات الأكواد + SQL ----------------
    def _static_and_sql(self):
        b = Builder(self.project, "light", self.assets_root)
        n = 0
        for f in _walk(self.root, {".ui", ".cs", ".xaml", ".fxml", ".xml", ".java", ".py"}):
            if n >= 40:
                self.report.append("… توقفت عند 40 ملف واجهة")
                break
            name = os.path.basename(f).lower()
            if name.endswith(".cs") and not name.endswith(".designer.cs"):
                continue
            if name.endswith(".xml") and "res/layout" not in f.replace("\\", "/").lower() and "/layout" not in f.replace("\\", "/").lower():
                continue
            kind, specs = detect_and_parse(f)
            for sp in specs:
                if not sp["children"]:
                    continue
                s = b.screen(sp)
                self.screens.append(s)
                self.counts[kind] += 1
                n += 1
                self.report.append(f"✔ {kind}: {os.path.relpath(f, self.root)} → شاشة «{s.name}» ({len(list(s.walk()))} عنصر)")
        sqls = _walk(self.root, {".sql"}, 50)
        tables = []
        for f in sqls:
            try:
                tables += parse_sql(Path(f).read_text(encoding="utf-8", errors="ignore"))
            except Exception:
                pass
        if tables:
            seen = set(); uniq = []
            for t in tables:
                if t["name"].lower() not in seen:
                    seen.add(t["name"].lower()); uniq.append(t)
            sc = build_sql_screens(self.project, uniq)
            self.screens += sc
            self.counts["SQL"] += len(uniq)
            self.report.append(f"✔ SQL: {len(uniq)} جدول ({', '.join(t['name'] for t in uniq[:6])}) → بنيت تطبيق إدارة بيانات يشتغل ({len(sc)} شاشة)")

    def _gallery(self):
        """يجمع أكبر صور الحزمة (أيقونات/خلفيات/رسومات) ويعرضها في شاشة — مفيد لتطبيقات APK/EXE الجاهزة."""
        from PySide6.QtGui import QImageReader
        seen, items = set(), []
        for f in _walk(self.root, {".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp"}, 3000):
            try:
                sz = QImageReader(f).size()
                if min(sz.width(), sz.height()) < 40:
                    continue
                key = (sz.width(), sz.height(), os.path.getsize(f))
                if key in seen:
                    continue
                seen.add(key)
                items.append((sz.width() * sz.height(), f))
            except Exception:
                continue
        items.sort(reverse=True)
        files = [f for _, f in items[:36]]
        if files:
            self._carved_screen(files, f"{len(files)} images found inside the package")

    def _carved_screen(self, files, label=None):
        spec = {"title": "ExtractedAssets", "w": 1100, "h": 140 + ((len(files) - 1) // 6 + 1) * 190, "bg": "#101418",
                "children": [ir("label", text=label or f"{len(files)} images extracted from the program", fs=20, bold=True, fg="#FFFFFF", x=30, y=24)] +
                            [ir("image", src=f, x=30 + (i % 6) * 175, y=80 + (i // 6) * 190, w=160, h=160) for i, f in enumerate(files[:60])]}
        b = Builder(self.project, "midnight", "")
        s = b.screen(spec)
        for n in s.walk():
            if n.cls == "ImageLabel":
                n.props["ScaleType"] = "Fit"
        self.screens.append(s)
        self.counts["Assets"] += len(files)
        self.report.append(f"✔ استخرجت {len(files)} صورة/أيقونة مدمجة داخل الملف → شاشة «{s.name}»")

    # ---------------- الويب ----------------
    def _find_pages(self):
        cands = []
        for d in BUILD_DIRS:
            idx = self.root / d / "index.html"
            if idx.exists() and not _is_source_html(idx):
                cands.append(idx)
        root_idx = self.root / "index.html"
        if root_idx.exists() and not _is_source_html(root_idx) and root_idx not in cands:
            cands.append(root_idx)
        if not cands:
            for f in _walk(self.root, {".html", ".htm"}, 300):
                if not _is_source_html(f) and "/node_modules/" not in f.replace("\\", "/"):
                    cands.append(Path(f))
        if not cands:
            return []
        base = cands[0].parent
        pages = [cands[0]] + sorted([p for p in base.glob("*.htm*") if p != cands[0] and not _is_source_html(p)])[:5]
        if len(cands) > 1 and cands[0].name == "index.html" and cands[0].parent != cands[1].parent and cands[1].parent not in [base]:
            pass
        return [str(p) for p in pages]

    def _needs_build(self, pages):
        """الصفحة تشير لسكربت محلي ما انبنى بعد (مثل dist/main.js لمشروع TypeScript)؟"""
        if not pages:
            return True
        try:
            html = Path(pages[0]).read_text(encoding="utf-8", errors="ignore")
        except Exception:
            return False
        base = Path(pages[0]).parent
        for m in re.finditer(r"<script[^>]+src=[\"']([^\"']+)[\"']", html, re.I):
            u = m.group(1)
            if re.match(r"^(https?:)?//|^data:", u) or u.startswith("/") and not (self.root / u.lstrip("/")).exists() and False:
                continue
            if not (base / u.lstrip("/").split("?")[0]).exists() and not (self.root / u.lstrip("/").split("?")[0]).exists():
                return True
        return False

    def _web_phase(self):
        pages = self._find_pages()
        has_build = bool(self.pkg.get("scripts", {}).get("build"))
        if has_build and self.allow_build and self._needs_build(pages) and not getattr(self, "_built", False):
            self._built = True
            return self._npm_build()
        if not pages and (self.root / "pubspec.yaml").exists():
            self.report.append("ℹ Flutter: شغّل `flutter build web` ثم استورد المجلد build/web")
        if not pages and any((self.root / n).exists() for n in ("Package.swift", "build.gradle", "build.gradle.kts")) and not self.screens:
            self.report.append("ℹ مشروع Swift/Kotlin/Gradle أصلي: أقرأ ملفات الواجهة (XML/XAML) فقط — التصميم البرمجي يحتاج تشغيل التطبيق نفسه")
        if not pages and not self.screens:
            self.report.append("ℹ ما لقيت واجهة قابلة للقراءة في هذا المصدر.")
        self._web(pages)

    def _npm_build(self):
        npm = shutil.which("npm.cmd" if os.name == "nt" else "npm") or shutil.which("npm")
        if not npm:
            self.report.append("ℹ هذا مشروع (TypeScript/React/Vue…) يحتاج بناء، وما لقيت Node.js على جهازك. ثبّت Node.js أو شغّل `npm run build` ثم استورد مجلد dist.")
            return self._finish()
        self.say("🔧 مشروع يحتاج بناء — جارٍ تشغيل npm install ثم npm run build (قد ياخذ دقائق)…")
        cmds = []
        if not (self.root / "node_modules").exists():
            cmds.append([npm, "install", "--no-audit", "--no-fund", "--loglevel=error"])
        cmds.append([npm, "run", "build"])
        self._chain(cmds)

    def _chain(self, cmds):
        if not cmds:
            pages = self._find_pages()
            if pages:
                self.report.append("🔧 تم بناء المشروع تلقائياً (npm run build)")
            else:
                self.report.append("ℹ انتهى البناء لكن ما لقيت ملف index.html ناتج.")
            return self._web(pages)
        c = cmds[0]
        p = QProcess(self)
        p.setWorkingDirectory(str(self.root))
        p.setProcessChannelMode(QProcess.MergedChannels)
        p.readyReadStandardOutput.connect(lambda: [self.say("   " + l[:160]) for l in bytes(p.readAllStandardOutput()).decode("utf-8", "replace").splitlines() if l.strip()][:6])

        def fin(code, _s):
            if code != 0:
                self.report.append(f"✘ فشل: {' '.join(c[1:3])} (رمز {code}) — جرّب تشغيله يدوياً وراجع الأخطاء")
                return self._web(self._find_pages())
            self._chain(cmds[1:])
        p.finished.connect(fin)
        p.errorOccurred.connect(lambda e: None)
        self._proc = p
        QTimer.singleShot(600000, lambda: p.kill() if p.state() != QProcess.NotRunning else None)
        p.start(c[0], c[1:])

    def _web(self, pages):
        if not pages:
            return self._finish()
        if not HAVE_WEB:
            self.report.append("ℹ QtWebEngine غير متوفر — ما أقدر أقرأ صفحات الويب.")
            return self._finish()
        queue = list(pages)[:6]

        def next_page():
            if not queue:
                return self._finish()
            src = queue.pop(0)
            imp = SiteImporter(self.project, parent=self)
            imp.script_output_dir = self.work / "page_source"
            imp.progress.connect(self.progress.emit)

            def got(screen):
                if getattr(imp, "source_summary", ""):
                    self.report.append("📜 " + imp.source_summary)
                if screen is not None:
                    self.project.screens.append(screen)
                    self.screens.append(screen)
                    self.counts["Web"] += 1
                    self.report.append(f"✔ صفحة ويب: {os.path.basename(src) if not src.startswith('http') else src} → شاشة «{screen.name}» ({len(list(screen.walk()))} عنصر، {self.W}×{int(screen.props['Height'])})")
                    imported_scripts = [n for n in screen.walk() if n.cls == "LocalScript" and n.props.get("ImportedSource")]
                    if imported_scripts:
                        self.report.append(f"✔ أُضيف {len(imported_scripts)} مصدر سكربت إلى Explorer كـScript Host ومعطّل افتراضياً؛ افتحه وعدّله، وفعّل Run in Play / export فقط إذا كان متوافقاً.")
                    if self._set_original_runtime(screen, src):
                        self.report.append("✔ Play Here يعرض الصفحة الأصلية داخل الشاشة نفسها ويضمّن ملفاتها المحلية المرتبطة (CSS/JS/صور) عند المعاينة والتصدير؛ لم أُنشئ OriginalApp أو ReturnToDesign.")
                    elif not str(src).startswith(("http://", "https://")) and Path(src).suffix.lower() in (".html", ".htm"):
                        self.report.append("ℹ تعذّر تجهيز ملف HTML الأصلي للمعاينة (قد يكون تالفاً أو كبيراً جداً)؛ يمكنك مراجعة ملفات المصدر تحت Imported Source.")
                else:
                    self.report.append(f"✘ تعذر قراءة {os.path.basename(src)}")
                imp.deleteLater()
                QTimer.singleShot(50, next_page)
            imp.done.connect(got)
            imp.start(src, self.W, self.H, self.full, serve_root=getattr(self, 'root', None))
        next_page()

    def _set_original_runtime(self, screen, source):
        """Keep original web behavior in the same screen; never synthesize navigation screens."""
        source = str(source)
        if re.match(r"^https?://", source, re.I):
            screen.props["ImportedRuntimeUrl"] = source
            screen.props["ImportedRuntimePath"] = ""
        else:
            path = Path(source)
            if not path.is_file() or path.suffix.lower() not in (".html", ".htm"):
                return False
            try:
                if path.stat().st_size > 20 * 1024 * 1024:
                    return False
                path.read_text(encoding="utf-8-sig")
            except (OSError, UnicodeError):
                return False
            screen.props["ImportedRuntimePath"] = str(path.resolve())
            screen.props["ImportedRuntimeUrl"] = ""
        screen.props["PlayImportedRuntime"] = True
        return True

    def _preserve_source_bundle(self):
        """Keep the original importable source tree beside the visual reconstruction."""
        source_root = getattr(self, "root", None)
        if not source_root:
            return
        root = Path(source_root)
        if not root.is_dir():
            return
        bundle = self.work / "source_bundle"
        if root.resolve() == bundle.resolve():
            return
        if not bundle.exists():
            skip_dirs = (set(archives.SKIP_DIRS) - {".idea", ".vscode"}) | {".cache", ".next", ".nuxt", "coverage", "venv", ".venv"}
            copied = 0
            total_bytes = 0
            max_files, max_bytes, max_file_bytes = 10000, 500 * 1024 * 1024, 100 * 1024 * 1024
            try:
                for current, dirs, files in os.walk(root):
                    dirs[:] = [d for d in dirs if d not in skip_dirs]
                    rel = Path(current).relative_to(root)
                    for name in files:
                        src = Path(current) / name
                        try:
                            if src.is_symlink() or not src.is_file():
                                continue
                            size = src.stat().st_size
                            if size > max_file_bytes or total_bytes + size > max_bytes:
                                continue
                            dst = bundle / rel / name
                            dst.parent.mkdir(parents=True, exist_ok=True)
                            shutil.copy2(src, dst)
                            copied += 1
                            total_bytes += size
                            if copied >= max_files:
                                break
                        except OSError:
                            continue
                    if copied >= max_files:
                        break
                if copied:
                    manifest = bundle / "GUI_STUDIO_IMPORT_SOURCE.txt"
                    manifest.write_text(
                        "Original files retained from this import. GUI Studio reconstructs the visual layout separately; "
                        "framework, server, or native application behavior is preserved here as source and is not converted automatically.\n",
                        encoding="utf-8",
                    )
                    self.project.settings["ImportedSourcePath"] = str(bundle)
                    self.report.append(f"📁 تم حفظ ملفات المصدر والسكربتات كما هي: {bundle} ({copied} ملف، {total_bytes // 1024} KB)؛ افتح المجلد لتعديل المشروع الأصلي.")
                    if copied >= max_files or total_bytes >= max_bytes:
                        self.report.append("⚠ تم تطبيق حد حجم/عدد الملفات؛ راجع المجلد الأصلي للملفات التي تجاوزت الحد.")
            except OSError as e:
                self.report.append(f"⚠ تعذر حفظ نسخة المصدر: {e}")
        for screen in self.project.screens:
            source_path = screen.props.get("ImportedRuntimePath", "")
            if not source_path:
                continue
            try:
                relative = Path(source_path).resolve().relative_to(root.resolve())
                retained = bundle / relative
                if retained.is_file():
                    screen.props["ImportedRuntimePath"] = str(retained)
                else:
                    screen.props["PlayImportedRuntime"] = False
                    self.report.append(f"⚠ لم أجد ملف المعاينة بعد الاحتفاظ بالمصدر: {relative}")
            except (OSError, ValueError):
                continue

    def _attach_source_tree(self):
        """Embed readable source/config files from any local import into the project Explorer."""
        root = getattr(self, "root", None)
        if not root or not Path(root).is_dir():
            return
        root = Path(root)
        bundle = self.work / "source_bundle"
        skip_dirs = (set(archives.SKIP_DIRS) - {".idea", ".vscode"}) | {".cache", ".next", ".nuxt", "coverage"}
        sensitive_names = {".env", ".npmrc", ".pypirc", "credentials.json", "secrets.json", "id_rsa", "id_ed25519"}
        sensitive_exts = {".pem", ".key", ".p12", ".pfx", ".jks", ".keystore"}
        max_files, max_total, max_one = 2000, 30 * 1024 * 1024, 2 * 1024 * 1024
        records, total, skipped_secret, skipped_limit = [], 0, 0, 0
        try:
            for current, dirs, files in os.walk(root):
                dirs[:] = sorted(d for d in dirs if d not in skip_dirs)
                for filename in sorted(files):
                    path = Path(current) / filename
                    lower_name = filename.lower()
                    ext = ".map" if lower_name.endswith(".map") else path.suffix.lower()
                    language = SOURCE_BASENAME_LANG.get(lower_name) or SOURCE_FILE_LANG.get(ext)
                    if not language:
                        continue
                    if lower_name in sensitive_names or ext in sensitive_exts or lower_name.startswith(".env.") and lower_name not in SOURCE_BASENAME_LANG:
                        skipped_secret += 1
                        continue
                    try:
                        size = path.stat().st_size
                        if size > max_one or len(records) >= max_files or total + size > max_total:
                            skipped_limit += 1
                            continue
                        raw = path.read_bytes()
                        if b"\x00" in raw:
                            continue
                        text = raw.decode("utf-8-sig", "replace")
                    except OSError:
                        continue
                    rel = path.relative_to(root)
                    records.append((rel, language, text))
                    total += size
        except OSError as e:
            self.report.append(f"⚠ لم أستطع قراءة شجرة المصدر كاملة: {e}")
            return
        if not records:
            return

        target = next((s for s in self.screens if s in self.project.screens), None)
        if target is None and self.project.screens:
            target = self.project.screens[0]
        if target is None:
            target = Node("ScreenGui", self.project.unique_name("ImportedProject"))
            self.project.screens.append(target)
            self.screens.append(target)

        group = Node("Folder", self.project.unique_name("Imported Source"))
        folders = {(): group}
        for rel, language, text in records:
            parts = rel.parts
            parent = group
            walked = []
            for part in parts[:-1]:
                walked.append(part)
                key = tuple(walked)
                if key not in folders:
                    folders[key] = parent.add(Node("Folder", part))
                parent = folders[key]
            stored = bundle / rel
            source_node = Node("LocalScript", parts[-1], Language=language, Source=text, Enabled=False,
                               ImportedSource=rel.as_posix(), ImportedDiskPath=str(stored) if stored.is_file() else "")
            parent.add(source_node)
        target.add(group)
        if target not in self.screens:
            self.screens.append(target)
        self.report.append(f"📂 أُضيفت {len(records)} ملفات مصدر/إعدادات قابلة للفتح والتحرير داخل Explorer تحت «{group.name}» ({total // 1024} KB).")
        if skipped_limit:
            self.report.append(f"⚠ تم حفظ {skipped_limit} ملفاً نصياً إضافياً في source_bundle فقط بسبب حدود حجم المشروع؛ يمكن فتحها من المجلد المحفوظ.")
        if skipped_secret:
            self.report.append(f"🔒 لم أضمّن {skipped_secret} ملفات اعتماد/مفاتيح حساسة داخل ملف المشروع؛ بقيت في نسخة المصدر المحلية إن كانت ضمنها.")

    def _finish(self):
        self._preserve_source_bundle()
        self._attach_source_tree()
        if getattr(self, "_pkg_is_binary", False) and not any(k in self.counts for k in ("Web", "SQL", "Assets")) or (not self.screens and hasattr(self, "root")):
            try:
                self._gallery()
            except Exception:
                pass
        if not self.screens:
            self.report.append("— لم يتم إنشاء أي شاشة —")
        # نحتفظ فقط بالصور/الوسائط/الخطوط (التصميم يشير إليها)، ونحذف باقي الملفات المفكوكة لتوفير المساحة
        keep = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".ico", ".bmp", ".webm", ".mp4", ".mp3", ".ogg", ".wav", ".ttf", ".otf", ".woff", ".woff2"}
        try:
            for dp, dn, fn in os.walk(self.work / "unpacked"):
                for f in fn:
                    if os.path.splitext(f)[1].lower() not in keep:
                        try:
                            os.remove(os.path.join(dp, f))
                        except OSError:
                            pass
        except Exception:
            pass
        rep = "\n".join(self.report)
        QTimer.singleShot(0, lambda: self.done.emit(self.screens, rep))
