"""استيراد ذكي: يفتح موقعاً/ملفات HTML داخل متصفح مخفي، يقرأ كل عنصر فعلياً (الموقع، الحجم، الألوان، الخطوط، الحدود، الصور…)
ثم يبنيها كعناصر GUI Studio قابلة للتعديل بالكامل."""
import base64
import hashlib
import json
import mimetypes
import os
import re
import shutil
import tempfile
import urllib.request
import zipfile
from pathlib import Path
from urllib.parse import urlparse, unquote

from PySide6.QtCore import QObject, Qt, QTimer, QUrl, Signal
from PySide6.QtWidgets import QWidget

from .model import Node, FONTS

try:
    from PySide6.QtWebEngineWidgets import QWebEngineView
    from PySide6.QtWebEngineCore import QWebEnginePage, QWebEngineProfile, QWebEngineSettings
    HAVE = True
except Exception:  # pragma: no cover
    HAVE = False

EXTRACT_JS = r"""
(function(){ try {
const items=[]; const SKIP=new Set(['SCRIPT','STYLE','META','LINK','HEAD','NOSCRIPT','TITLE','TEMPLATE','BR','WBR','AUDIO','SOURCE','TRACK','MAP','AREA']);
const num=v=>parseFloat(v)||0;
const transparent=c=>!c||c==='transparent'||/rgba\(\s*0\s*,\s*0\s*,\s*0\s*,\s*0\s*\)/.test(c);
const emit=o=>{o.id=items.length;items.push(o);return o.id};
const bx=el=>{const r=el.getBoundingClientRect();return {x:r.left+scrollX,y:r.top+scrollY,w:r.width,h:r.height}};
const sty=cs=>({color:cs.color,fs:num(cs.fontSize),ff:cs.fontFamily,fw:cs.fontWeight,ta:cs.textAlign,lh:cs.lineHeight,fst:cs.fontStyle});
function walk(el,parent){
  if(SKIP.has(el.tagName))return parent;
  const cs=getComputedStyle(el);
  if(cs.display==='none'||cs.visibility==='hidden'||+cs.opacity<0.02)return parent;
  const b=bx(el),tag=el.tagName.toLowerCase(),isBody=el===document.body;
  const bg=cs.backgroundColor,bgi=cs.backgroundImage;
  const bw=num(cs.borderTopWidth),hasBorder=bw>0&&cs.borderTopStyle!=='none'&&!transparent(cs.borderTopColor);
  const hasBg=!transparent(bg)||bgi!=='none';
  const common={tag:tag,x:b.x,y:b.y,w:b.w,h:b.h,parent:parent,opacity:+cs.opacity,radius:cs.borderTopLeftRadius,bg:bg,bgi:bgi,bgs:cs.backgroundSize,
    bw:hasBorder?bw:0,bc:cs.borderTopColor,ov:cs.overflowY,st:sty(cs),fit:cs.objectFit};
  if(tag==='img')return emit(Object.assign(common,{kind:'img',src:el.currentSrc||el.src}));
  if(tag==='svg'){const c=el.cloneNode(true);c.setAttribute('xmlns','http://www.w3.org/2000/svg');if(!c.getAttribute('width'))c.setAttribute('width',b.w);if(!c.getAttribute('height'))c.setAttribute('height',b.h);
    return emit(Object.assign(common,{kind:'svg',svg:new XMLSerializer().serializeToString(c).replace(/currentColor/g,cs.color)}))}
  if(tag==='video')return emit(Object.assign(common,{kind:'video',src:el.currentSrc||el.src||((el.querySelector('source')||{}).src||''),loop:el.loop,muted:el.muted,auto:el.autoplay,controls:el.controls}));
  if(tag==='canvas'){try{return emit(Object.assign(common,{kind:'img',src:el.toDataURL('image/png')}))}catch(e){return parent}}
  if(tag==='iframe')return emit(Object.assign(common,{kind:'web',src:el.src}));
  if(tag==='input'){const t=(el.type||'text').toLowerCase();
    if(t==='checkbox'||t==='radio')return emit(Object.assign(common,{kind:'toggle',checked:el.checked}));
    if(t==='range')return emit(Object.assign(common,{kind:'slider',value:(+el.value-(+el.min||0))/((+el.max||100)-(+el.min||0))*100}));
    if(t==='button'||t==='submit'||t==='reset')return emit(Object.assign(common,{kind:'button',text:el.value}));
    if(t==='hidden'||t==='file'||t==='image')return parent;
    return emit(Object.assign(common,{kind:'input',ph:el.placeholder||'',value:el.value||'',multi:false}))}
  if(tag==='textarea')return emit(Object.assign(common,{kind:'input',ph:el.placeholder||'',value:el.value||'',multi:true}));
  if(tag==='select')return emit(Object.assign(common,{kind:'select',options:[...el.options].map(o=>o.text)}));
  if(tag==='progress'||tag==='meter')return emit(Object.assign(common,{kind:'progress',value:(+el.value)/(+el.max||1)*100}));
  const isBtn=tag==='button'||(tag==='a'&&hasBg)||el.getAttribute('role')==='button';
  if(isBtn&&el.textContent.trim()&&el.querySelectorAll('svg,img,video').length===0&&el.children.length<=2)
    return emit(Object.assign(common,{kind:'button',text:el.innerText.replace(/\s+/g,' ').trim()}));
  let id=parent;
  if(!isBody&&(hasBg||hasBorder||((cs.overflowY==='auto'||cs.overflowY==='scroll'||cs.overflowY==='hidden')&&el.children.length>0&&b.w>1&&b.h>1)))
    id=emit(Object.assign(common,{kind:'box',sh:(el.scrollHeight||0)}));
  for(const n of el.childNodes){
    if(n.nodeType===3){const t=n.textContent.replace(/\s+/g,' ').trim();if(!t)continue;
      const rg=document.createRange();rg.selectNodeContents(n);const rr=rg.getBoundingClientRect();if(rr.width<1||rr.height<1)continue;
      const tt=cs.textTransform;
      emit({kind:'text',parent:id,tag:tag,x:rr.left+scrollX,y:rr.top+scrollY,w:rr.width,h:rr.height,st:sty(cs),
        text:tt==='uppercase'?t.toUpperCase():tt==='lowercase'?t.toLowerCase():tt==='capitalize'?t.replace(/\b\w/g,c=>c.toUpperCase()):t});
    } else if(n.nodeType===1){walk(n,id)}
  }
  return id;
}
walk(document.body,-1);
const bcs=getComputedStyle(document.body),hcs=getComputedStyle(document.documentElement);
const scripts=[...document.scripts].slice(0,100).map((s,i)=>({index:i,src:s.src||'',type:s.type||'',text:s.src?'':(s.textContent||'').slice(0,500000)})).filter(s=>s.src||s.text.trim());
return JSON.stringify({title:document.title,w:Math.max(document.documentElement.scrollWidth,innerWidth),h:Math.max(document.documentElement.scrollHeight,innerHeight),
  bg:!transparent(bcs.backgroundColor)?bcs.backgroundColor:hcs.backgroundColor,items:items,scripts:scripts});
} catch(e){ return JSON.stringify({error:String(e)}) } })()
"""


# ---------------- أدوات التحويل ----------------
def css_color(c):
    """rgb()/rgba()/#hex → ('#RRGGBB', alpha)"""
    c = (c or "").strip()
    m = re.match(r"rgba?\(\s*([\d.]+)[ ,]+([\d.]+)[ ,]+([\d.]+)(?:[ ,/]+([\d.%]+))?\s*\)", c)
    if m:
        r, g, b = (max(0, min(255, int(float(m.group(i))))) for i in (1, 2, 3))
        a = m.group(4)
        a = 1.0 if a is None else (float(a[:-1]) / 100 if a.endswith("%") else float(a))
        return "#%02X%02X%02X" % (r, g, b), max(0.0, min(1.0, a))
    if re.match(r"^#[0-9a-fA-F]{6}$", c):
        return c.upper(), 1.0
    if re.match(r"^#[0-9a-fA-F]{3}$", c):
        return "#" + "".join(ch * 2 for ch in c[1:]).upper(), 1.0
    return "#FFFFFF", 0.0


def parse_radius(r, w, h):
    m = re.match(r"([\d.]+)(px|%)?", (r or "").strip())
    if not m:
        return 0.0
    v = float(m.group(1))
    if m.group(2) == "%":
        v = min(w, h) * v / 100.0
    return max(0.0, min(v, min(w, h) / 2.0))


def parse_gradient(bgi):
    if "linear-gradient" not in (bgi or ""):
        return None
    cols = re.findall(r"rgba?\([^)]*\)|#[0-9a-fA-F]{3,6}", bgi)
    if len(cols) < 2:
        return None
    ang = 180.0
    m = re.search(r"linear-gradient\(\s*(-?[\d.]+)deg", bgi)
    if m:
        ang = float(m.group(1))
    else:
        t = re.search(r"to\s+(top|bottom|left|right)(?:\s+(top|bottom|left|right))?", bgi)
        if t:
            ang = {"top": 0, "right": 90, "bottom": 180, "left": 270}[t.group(1)]
            if t.group(2):
                ang = {"top right": 45, "right top": 45, "bottom right": 135, "right bottom": 135,
                       "bottom left": 225, "left bottom": 225, "top left": 315, "left top": 315}.get(t.group(1) + " " + t.group(2), ang)
    return cols[0], cols[-1], ang


def pick_font(ff):
    fam = [f.strip().strip("'\"").lower() for f in (ff or "").split(",")]
    for f in fam:
        for known in FONTS:
            if f == known.lower():
                return known
    for f in fam:
        if "mono" in f or f in ("consolas", "courier", "menlo", "monaco"):
            return "Consolas"
        if "serif" in f and "sans" not in f or f in ("georgia", "times", "times new roman"):
            return "Georgia"
    return "Segoe UI"


class SiteImporter(QObject):
    done = Signal(object)         # Node (ScreenGui) أو None
    progress = Signal(str)

    def __init__(self, project, assets_root=None, parent=None):
        super().__init__(parent)
        self.project = project
        self.assets = Path(assets_root or (Path.home() / "GUIStudio_assets" / "imports"))
        self.assets.mkdir(parents=True, exist_ok=True)
        self._cache, self._imgs, self._base = {}, 0, ""
        self.view = None
        self.stats = {}
        self.imported_scripts = []

    # ---------- مصدر ----------
    def _resolve(self, source):
        s = str(source).strip().strip('"')
        if re.match(r"^https?://", s, re.I):
            return QUrl(s), s
        p = Path(s)
        if p.suffix.lower() == ".zip" and p.exists():
            d = Path(tempfile.mkdtemp(prefix="guistudio_site_"))
            with zipfile.ZipFile(p) as z:
                z.extractall(d)
            p = d
        if p.is_dir():
            idx = next((q for q in [p / "index.html", p / "index.htm"] if q.exists()), None)
            if idx is None:
                found = sorted(p.rglob("*.html"))
                idx = found[0] if found else None
            if idx is None:
                raise FileNotFoundError("ما لقيت ملف index.html داخل المجلد")
            p = idx
        if not p.exists():
            raise FileNotFoundError(f"الملف غير موجود: {s}")
        return QUrl.fromLocalFile(str(p)), p.as_uri()

    # ---------- تشغيل ----------
    def start(self, source, width=1280, height=720, full_page=True, serve_root=None):
        if not HAVE:
            self.progress.emit("QtWebEngine غير متوفر")
            self.done.emit(None)
            return
        try:
            url, self._base = self._resolve(source)
        except Exception as e:
            self.progress.emit(f"✘ {e}")
            self.done.emit(None)
            return
        self.width, self.height, self.full = int(width), int(height), bool(full_page)
        self._server, self._srv_base, self._srv_root = None, "", None
        if url.isLocalFile():
            # نقدّم الملفات عبر http محلي: يشتغل type="module" والمسارات المطلقة (/css/..) مثل أي موقع حقيقي
            try:
                from .local_server import AppServer
                lp = Path(url.toLocalFile())
                rt = Path(serve_root) if serve_root and Path(serve_root) in lp.parents else lp.parent
                self._server = AppServer(rt, "import:" + str(rt))
                self._srv_root = rt
                rel = lp.relative_to(rt).as_posix()
                url = QUrl(self._server.url(rel))
                self._srv_base = f"http://127.0.0.1:{self._server.port}/"
            except Exception:
                self._server = None
        self.progress.emit("🌐 جارٍ فتح الصفحة وقراءتها…")
        prof = QWebEngineProfile(self)
        page = QWebEnginePage(prof, self)
        st = page.settings()
        st.setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessRemoteUrls, True)
        st.setAttribute(QWebEngineSettings.WebAttribute.PlaybackRequiresUserGesture, True)
        self.view = QWebEngineView()
        self.view.setPage(page)
        self.view.setAttribute(Qt.WA_DontShowOnScreen, True)
        self.view.resize(self.width, self.height)
        self.view.show()
        self._finished = False
        page.loadFinished.connect(self._loaded)
        QTimer.singleShot(45000, lambda: self._fail("انتهت المهلة — الصفحة بطيئة أو غير متاحة") if not self._finished else None)
        self.view.load(url)

    def _fail(self, msg):
        if self._finished:
            return
        self._finished = True
        self.progress.emit("✘ " + msg)
        self._cleanup()
        self._stop_server()
        self.done.emit(None)

    def _stop_server(self):
        if getattr(self, "_server", None):
            try:
                self._server.stop()
            except Exception:
                pass
            self._server = None

    def _cleanup(self):
        if self.view:
            self.view.deleteLater()
            self.view = None

    def _loaded(self, ok):
        if not ok:
            return self._fail("تعذر تحميل الصفحة (تأكد من الرابط/الإنترنت)")
        self.progress.emit("🔎 جارٍ تحليل العناصر…")
        pg = self.view.page()
        # تمرير لأسفل الصفحة لتحميل الصور الكسولة ثم الرجوع
        pg.runJavaScript("window.scrollTo(0, document.body.scrollHeight);")
        QTimer.singleShot(1300, lambda: pg.runJavaScript("window.scrollTo(0,0);"))
        QTimer.singleShot(2100, lambda: pg.runJavaScript(EXTRACT_JS, self._extracted))

    def _extracted(self, result):
        if self._finished:
            return
        try:
            data = json.loads(result or "{}")
        except Exception:
            return self._fail("ما قدرت أقرأ نتيجة التحليل")
        if data.get("error"):
            return self._fail("خطأ بالتحليل: " + data["error"])
        self._save_page_scripts(data.get("scripts") or [])
        self._finished = True
        self._cleanup()
        try:
            screen = self.convert(data)
            self._attach_imported_scripts(screen)
        except Exception as e:  # pragma: no cover
            self.progress.emit(f"✘ فشل التحويل: {e}")
            self._stop_server()
            return self.done.emit(None)
        self._stop_server()
        self.done.emit(screen)

    def _save_page_scripts(self, scripts):
        """Retain page source for inspection and prepare safe, disabled Script Host nodes."""
        if not scripts:
            return
        out = Path(getattr(self, "script_output_dir", self.assets / "page_source"))
        try:
            out.mkdir(parents=True, exist_ok=True)
            refs, inline_count, fetched_count, total, project_total = [], 0, 0, 0, 0
            for entry in scripts[:100]:
                idx = int(entry.get("index", 0))
                src = str(entry.get("src", ""))[:2000]
                text = str(entry.get("text", ""))[:500000]
                lang_type = str(entry.get("type", "")).lower()
                language = "JSON" if "json" in lang_type else ("HTML" if lang_type and "javascript" not in lang_type and lang_type != "module" else "JavaScript")
                source_saved = False
                if text.strip():
                    (out / f"inline_{idx:03d}.js").write_text(text, encoding="utf-8")
                    inline_count += 1
                    if project_total + len(text.encode("utf-8")) <= 5 * 1024 * 1024:
                        self.imported_scripts.append({"name": f"Imported inline script {idx + 1}", "source": text,
                                                      "language": language, "origin": f"inline script #{idx + 1}"})
                        project_total += len(text.encode("utf-8"))
                if src:
                    refs.append(f"[{idx}] {src}")
                    if fetched_count < 5 and total < 15 * 1024 * 1024:
                        try:
                            request = urllib.request.Request(src, headers={"User-Agent": "GUIStudio-SourceImport/1.0"})
                            with urllib.request.urlopen(request, timeout=1) as response:
                                raw = response.read(min(2 * 1024 * 1024, 15 * 1024 * 1024 - total + 1))
                            if raw and total + len(raw) <= 15 * 1024 * 1024:
                                (out / f"linked_{idx:03d}.js").write_bytes(raw)
                                fetched_count += 1
                                total += len(raw)
                                source = raw[:2 * 1024 * 1024].decode("utf-8", "replace")
                                if project_total + len(source.encode("utf-8")) <= 5 * 1024 * 1024:
                                    self.imported_scripts.append({"name": f"Imported linked script {idx + 1}", "source": source,
                                                                  "language": language, "origin": src})
                                    project_total += len(source.encode("utf-8"))
                                    source_saved = True
                        except Exception:
                            pass
                    if not source_saved:
                        self.imported_scripts.append({"name": f"Imported script reference {idx + 1}",
                                                      "source": f"// Script source was not retrievable during import.\n// Original URL: {src}\n",
                                                      "language": "JavaScript", "origin": src})
            manifest = ["Captured script sources/references from the imported page.",
                        "These files are retained for inspection and are not injected into the reconstructed GUI.",
                        f"Inline scripts saved: {inline_count}", f"Linked scripts downloaded: {fetched_count}", "External script references:", *refs]
            (out / "PAGE_SCRIPTS.txt").write_text("\n".join(manifest) + "\n", encoding="utf-8")
            self.source_summary = f"{inline_count} inline script(s) and {fetched_count} linked script(s) saved; {len(refs)} external references listed in {out}. {len(self.imported_scripts)} Script Host source node(s) will be added disabled."
        except OSError as e:
            self.source_summary = f"Could not preserve page scripts: {e}"

    def _attach_imported_scripts(self, screen):
        for i, entry in enumerate(self.imported_scripts[:100], 1):
            name = self.project.unique_name(re.sub(r"[^A-Za-z0-9_]+", "", entry["name"])[:28] or f"ImportedScript{i}")
            node = Node("LocalScript", name, Language=entry["language"], Source=entry["source"], Enabled=False,
                        ImportedSource=entry["origin"])
            screen.add(node)

    # ---------- تنزيل الأصول ----------
    def _asset(self, src, ext_hint=""):
        if not src:
            return ""
        if src in self._cache:
            return self._cache[src]
        if self._imgs >= 80:
            return ""
        self._imgs += 1
        try:
            if self._srv_base and src.startswith(self._srv_base):
                lp = self._srv_root / unquote(urlparse(src).path.lstrip("/"))
                if lp.is_file():
                    src = lp.as_uri()
            if src.startswith("data:"):
                head, _, payload = src.partition(",")
                mime = head[5:].split(";")[0] or "image/png"
                raw = base64.b64decode(payload) if ";base64" in head else unquote(payload).encode()
                ext = mimetypes.guess_extension(mime) or ".png"
            elif src.startswith("file:"):
                path = unquote(urlparse(src).path)
                if re.match(r"^/[A-Za-z]:", path):
                    path = path[1:]
                raw, ext = Path(path).read_bytes(), Path(path).suffix or ext_hint
            elif src.startswith(("http://", "https://")):
                req = urllib.request.Request(src, headers={"User-Agent": "Mozilla/5.0 GUIStudio"})
                with urllib.request.urlopen(req, timeout=10) as r:
                    raw = r.read(25 * 1024 * 1024)
                    ct = (r.headers.get("Content-Type") or "").split(";")[0]
                ext = Path(urlparse(src).path).suffix or mimetypes.guess_extension(ct) or ext_hint or ".png"
            else:
                return ""
            ext = ".jpg" if ext == ".jpe" else ext
            out = self.assets / (hashlib.sha1(src.encode()).hexdigest()[:12] + (ext if len(ext) <= 6 else ".bin"))
            out.write_bytes(raw)
            self._cache[src] = str(out)
            return str(out)
        except Exception:
            self._cache[src] = ""
            return ""

    # ---------- التحويل ----------
    def _new(self, cls, base, **props):
        n = Node(cls, self.project.unique_name(re.sub(r"[^A-Za-z0-9_]", "", base)[:24] or cls), **props)
        return n

    def convert(self, data):
        items = data["items"]
        W = int(self.width)
        H = int(min(max(data["h"], self.height), 12000)) if self.full else int(self.height)
        title = re.sub(r"[^\w\- ]+", "", data.get("title") or "Imported").strip()[:24] or "Imported"
        bgc, bga = css_color(data.get("bg"))
        screen = Node("ScreenGui", self.project.unique_name(title.replace(" ", "")), DisplaySize="Custom", Width=W, Height=H,
                      BackgroundColor3=bgc if bga > 0 else "#FFFFFF")
        nodes, rects = {-1: screen}, {-1: (0.0, 0.0, float(W), float(H))}
        counts = {}
        for it in items:
            par = it["parent"]
            while par not in nodes:
                par = items[par]["parent"] if par >= 0 else -1
            parent, (px, py, pw, ph) = nodes[par], rects[par]
            if parent.cls not in ("ScreenGui", "Frame", "ScrollingFrame"):
                parent, (px, py, pw, ph) = screen, (0.0, 0.0, float(W), float(H))
            node = self._make(it)
            if node is None:
                continue
            if node.cls == "TextLabel":      # لا يتجاوز حدود أبيه
                room = px + pw - it["x"]
                if 30 < room < it["w"]:
                    it["w"] = room
            node.props["Position"] = [0, round(it["x"] - px, 1), 0, round(it["y"] - py, 1)]
            node.props["Size"] = [0, max(1, round(it["w"], 1)), 0, max(1, round(it["h"], 1))]
            parent.add(node)
            if it["kind"] == "box" or node.cls in ("Frame", "ScrollingFrame"):
                nodes[it["id"]] = node
                rects[it["id"]] = (it["x"], it["y"], it["w"], it["h"])
            counts[node.cls] = counts.get(node.cls, 0) + 1
        self.stats = counts
        self.progress.emit("✔ تم: " + " • ".join(f"{k} {v}" for k, v in sorted(counts.items(), key=lambda t: -t[1])[:8]) + f" — الصفحة {W}×{H}")
        return screen

    def _paint_box(self, node, it, alpha_mul=1.0):
        """خلفية + حدود + زوايا + تدرج من ستايل العنصر."""
        c, a = css_color(it.get("bg"))
        g = parse_gradient(it.get("bgi"))
        op = float(it.get("opacity", 1))
        node.props["BackgroundColor3"] = c
        node.props["BackgroundTransparency"] = round(1 - a * op * alpha_mul, 3) if (a > 0 or g) else 1.0
        rad = parse_radius(it.get("radius"), it.get("w", 1), it.get("h", 1))
        if rad >= 0.5:
            node.add(Node("UICorner", "UICorner", CornerRadius=round(rad, 1)))
        if it.get("bw", 0) > 0:
            bc, ba = css_color(it.get("bc"))
            node.add(Node("UIStroke", "UIStroke", Color=bc, Thickness=min(12, it["bw"]), Transparency=round(1 - ba, 3)))
        if g:
            c0, a0 = css_color(g[0]); c1, a1 = css_color(g[1])
            node.props["BackgroundTransparency"] = round(1 - max(a0, a1) * op, 3)
            node.add(Node("UIGradient", "UIGradient", Color0=c0, Color1=c1, Rotation=g[2]))
        if it.get("ov") in ("hidden", "auto", "scroll"):
            node.props["ClipsDescendants"] = True

    def _stroke(self, node, it):
        if it.get("bw", 0) > 0:
            bc, ba = css_color(it.get("bc"))
            node.add(Node("UIStroke", "UIStroke", Color=bc, Thickness=min(12, it["bw"]), Transparency=round(1 - ba, 3)))

    def _text_style(self, node, st):
        col, a = css_color(st.get("color"))
        node.props.update(TextColor3=col, TextSize=max(6, min(200, int(round(float(st.get("fs", 14)))))), Font=pick_font(st.get("ff")),
                          Bold=int(float(st.get("fw", 400) if str(st.get("fw", 400)).replace(".", "").isdigit() else (700 if st.get("fw") == "bold" else 400))) >= 600)
        if "TextTransparency" in node.props:
            node.props["TextTransparency"] = round(1 - a, 3)
        ta = (st.get("ta") or "left").lower()
        node.props["TextXAlignment"] = "Center" if ta == "center" else "Right" if ta in ("right", "end") else "Left"

    def _make(self, it):
        k = it["kind"]
        tag = it.get("tag", "")
        if k == "text":
            fs = float(it["st"].get("fs", 14))
            single = it["h"] <= fs * 1.75
            n = self._new("TextLabel", "Text_" + re.sub(r"\W+", "", it["text"])[:10], Text=it["text"], BackgroundTransparency=1.0, TextWrapped=not single)
            self._text_style(n, it["st"])
            # المحرر يضيف حشو 8px على الجانبين: نعوّضه + هامش أمان لاختلاف الخطوط حتى لا ينقص أو يلتف النص
            extra = it["w"] * (0.12 if single else 0.06) + (10 if single else 6)
            dx = {"Left": 0.0, "Center": extra / 2, "Right": extra}[n.props["TextXAlignment"]]
            it["x"] = it["x"] - 8 - dx
            it["w"] = it["w"] + extra + 16
            it["y"] = it["y"] - 2
            it["h"] = it["h"] + 4
            return n
        if k == "box":
            cls = "ScrollingFrame" if it.get("ov") in ("auto", "scroll") and it.get("sh", 0) > it["h"] + 2 else "Frame"
            n = self._new(cls, tag or "Box")
            self._paint_box(n, it)
            m = re.search(r'url\(["\']?([^"\')]+)', it.get("bgi") or "")
            if m:
                path = self._asset(m.group(1))
                if path:
                    bgs = (it.get("bgs") or "").lower()
                    img = self._new("ImageLabel", "Bg_" + tag, Image=path, BackgroundTransparency=1.0,
                                    ScaleType="Crop" if "cover" in bgs else "Fit" if "contain" in bgs else "Stretch")
                    img.props["Position"] = [0, 0, 0, 0]; img.props["Size"] = [1, 0, 1, 0]
                    n.add(img)
            return n
        if k == "button":
            n = self._new("TextButton", "Btn_" + re.sub(r"\W+", "", it.get("text", ""))[:10], Text=it.get("text", ""), Action="None")
            self._paint_box(n, it)
            self._text_style(n, it["st"])
            n.props["TextXAlignment"] = "Center"
            return n
        if k in ("img", "svg"):
            if k == "svg":
                f = self.assets / (hashlib.sha1(it["svg"].encode()).hexdigest()[:12] + ".svg")
                f.write_text(it["svg"], encoding="utf-8")
                path = str(f)
            else:
                path = self._asset(it.get("src"))
            fit = {"cover": "Crop", "contain": "Fit", "fill": "Stretch"}.get(it.get("fit"), "Stretch")
            n = self._new("ImageLabel", "Img" if k == "img" else "Icon", Image=path, BackgroundTransparency=1.0, ScaleType=fit)
            rad = parse_radius(it.get("radius"), it["w"], it["h"])
            if rad >= 0.5:
                n.add(Node("UICorner", "UICorner", CornerRadius=round(rad, 1)))
            self._stroke(n, it)
            return n
        if k == "video":
            src = it.get("src") or ""
            path = self._asset(src, ".mp4") if src.startswith(("file:", "data:")) else src
            n = self._new("VideoFrame", "Video", Video=path, Controls=bool(it.get("controls")), Looped=bool(it.get("loop")),
                          Muted=bool(it.get("muted")), Playing=bool(it.get("auto")), ScaleType={"cover": "Crop", "contain": "Fit"}.get(it.get("fit"), "Fit"))
            rad = parse_radius(it.get("radius"), it["w"], it["h"])
            if rad >= 0.5:
                n.add(Node("UICorner", "UICorner", CornerRadius=round(rad, 1)))
            self._stroke(n, it)
            return n
        if k == "input":
            n = self._new("TextBox", "Input", PlaceholderText=it.get("ph", ""), Text=it.get("value", ""), MultiLine=bool(it.get("multi")))
            self._paint_box(n, it)
            self._text_style(n, it["st"])
            return n
        if k == "select":
            n = self._new("Dropdown", "Select", Text=", ".join(o.replace(",", " ") for o in it.get("options", [])) or "Option")
            self._paint_box(n, it)
            self._text_style(n, it["st"])
            return n
        if k == "toggle":
            return self._new("Toggle", "Check", Text="", Checked=bool(it.get("checked")))
        if k == "slider":
            return self._new("Slider", "Slider", Value=round(float(it.get("value", 50)), 1))
        if k == "progress":
            n = self._new("ProgressBar", "Progress", Value=round(float(it.get("value", 0)), 1))
            self._paint_box(n, it)
            return n
        if k == "web":
            return self._new("WebView", "Web", Url=it.get("src") or "about:blank")
        return None
