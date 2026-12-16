"""تطبيقات تعمل فعلاً (منطق JavaScript حقيقي داخل التصدير) — كلها قابلة للتعديل من المحرر."""
from .model import Node


def _js(c, src, name="AppLogic"):
    p = c.p
    for k, v in (("__ACC__", p["accent"]), ("__ACC2__", p["accent2"]), ("__BG__", p["bg"]), ("__CARD__", p["card"]),
                 ("__PANEL__", p["panel"]), ("__FG__", p["fg"]), ("__MUTED__", p["muted"]), ("__LINE__", p["line"])):
        src = src.replace(k, v)
    c.add(c.screen, "LocalScript", name, 0, 0, 10, 10, Source=src.strip() + "\n")


def _drop(c, parent, x, y, w, h, options, name):
    d = c.add(parent, "Dropdown", name, x, y, w, h, Text=options, TextColor3=c.p["fg"], BackgroundColor3=c.p["bg"],
              BackgroundTransparency=0, TextXAlignment="Left")
    d.add(Node("UICorner", "UICorner", CornerRadius=10)); d.add(Node("UIStroke", "UIStroke", Color=c.p["line"], Thickness=1))
    return d


# ===================== 1) متصفح =====================
def w_browser(c, **k):
    p = c.p
    bar = c.box(c.screen, 0, 0, 1280, 44, p["panel"], name="TabStrip")
    for i, t in enumerate(("Wikipedia", "example.com", "OpenStreetMap")):
        c.button(bar, 10 + i * 190, 6, 182, 32, t, p["accent"] if i == 0 else p["card"], "#FFFFFF" if i == 0 else p["muted"], 9, "None", "", f"Tab{i+1}", size=12)
    tool = c.box(c.screen, 0, 44, 1280, 54, p["panel"], name="Toolbar")
    for i, (g, nm) in enumerate((("◀", "BackBtn"), ("▶", "FwdBtn"), ("⟳", "ReloadBtn"), ("⌂", "HomeBtn"))):
        c.button(tool, 12 + i * 50, 9, 42, 36, g, p["card"], p["fg"], 10, "None", "", nm, size=16)
    ad = c.inp(tool, 222, 9, 800, 36, "Search or enter address", "Address", 18)
    c.button(tool, 1032, 9, 86, 36, "Go", r=18, action="None", value="", name="GoBtn")
    c.button(tool, 1128, 9, 140, 36, "↗ External", p["card"], p["fg"], 18, "None", "", "ExternalBtn", size=12, stroke=p["line"])
    bk = c.box(c.screen, 0, 98, 1280, 32, p["bg"], name="Bookmarks")
    for i, (t, u) in enumerate((("Wikipedia", "https://en.wikipedia.org/wiki/Main_Page"), ("Wiktionary", "https://en.wiktionary.org/"), ("OpenStreetMap", "https://www.openstreetmap.org/"), ("Example", "https://example.com/"))):
        c.button(bk, 12 + i * 130, 3, 122, 26, "★ " + t, p["bg"], p["muted"], 6, "None", u, f"Bm{i+1}", size=12, alpha=1)
    c.add(c.screen, "WebView", "Page", 0, 130, 1280, 590, Url="https://en.wikipedia.org/wiki/Main_Page", BackgroundColor3="#FFFFFF", BackgroundTransparency=0)
    _js(c, r'''
const HOME = "https://en.wikipedia.org/wiki/Main_Page";
const page = gui.find("Page"), addr = gui.find("Address");
const tabs = gui.load("tabs", [HOME, "https://example.com/", "https://www.openstreetmap.org/"]);
let cur = 0;
function norm(t) {
  t = (t || "").trim(); if (!t) return HOME;
  if (/^https?:\/\//i.test(t)) return t;
  if (/^[\w-]+(\.[\w-]+)+(:\d+)?(\/\S*)?$/.test(t)) return "https://" + t;
  return "https://en.wikipedia.org/w/index.php?search=" + encodeURIComponent(t);
}
function label(i, u) { try { gui.find("Tab" + (i + 1)).Text = new URL(u).hostname.replace(/^www\./, ""); } catch (e) {} }
function paintTabs() { for (let k = 0; k < 3; k++) { const t = gui.find("Tab" + (k + 1)); t.BackgroundColor3 = k === cur ? "__ACC__" : "__CARD__"; t.TextColor3 = k === cur ? "#FFFFFF" : "__MUTED__"; } }
function go(u) { u = norm(u); tabs[cur] = u; page.Url = u; addr.Text = u; label(cur, u); gui.save("tabs", tabs); }
function select(i) { cur = i; paintTabs(); page.Url = tabs[i]; addr.Text = tabs[i]; }
for (let i = 0; i < 3; i++) { label(i, tabs[i]); gui.find("Tab" + (i + 1)).onClick(() => select(i)); }
gui.find("GoBtn").onClick(() => go(addr.Text));
addr.onEnter(() => go(addr.Text));
gui.find("BackBtn").onClick(() => { page.back(); addr.Text = page.Url; tabs[cur] = page.Url; });
gui.find("FwdBtn").onClick(() => { page.forward(); addr.Text = page.Url; tabs[cur] = page.Url; });
gui.find("ReloadBtn").onClick(() => page.reload());
gui.find("HomeBtn").onClick(() => go(HOME));
gui.find("ExternalBtn").onClick(() => gui.open(addr.Text || page.Url));
const BM = ["https://en.wikipedia.org/wiki/Main_Page", "https://en.wiktionary.org/", "https://www.openstreetmap.org/", "https://example.com/"];
for (let i = 1; i <= 4; i++) gui.find("Bm" + i).onClick(() => go(BM[i - 1]));
select(0);
''', "BrowserLogic")


# ===================== 2) منزّل روابط حقيقي =====================
def w_downloader(c, **k):
    p = c.p
    c.topbar("Link Downloader", "Paste any link → analyze → download")
    c.inp(c.screen, 24, 84, 740, 50, "https://…  رابط ملف أو صفحة تحتوي ملفات", "UrlInput")
    c.button(c.screen, 776, 84, 130, 50, "Analyze", p["card"], p["fg"], 12, "None", "", "AnalyzeBtn", stroke=p["line"], size=14)
    c.button(c.screen, 918, 84, 160, 50, "⬇  Download", r=12, action="None", value="", name="DownloadBtn", grad=(p["accent"], p["accent2"], 0), size=15)
    c.button(c.screen, 1090, 84, 166, 50, "📁 Folder", p["card"], p["fg"], 12, "None", "", "FolderBtn", stroke=p["line"], size=13)
    c.text(c.screen, 24, 142, 700, 22, "Folder: …", 12, p["muted"], name="FolderLabel")
    c.text(c.screen, 24, 164, 1232, 22, "Ready.", 13, p["accent"], True, name="Status")
    fp = c.card(c.screen, 24, 196, 604, 504, "FoundPanel", 16)
    c.text(fp, 18, 12, 400, 26, "Files found on this link", 16, bold=True, name="FoundTitle")
    for i in range(6):
        r = c.box(fp, 12, 48 + i * 74, 580, 66, p["bg"], 12, f"Found{i+1}", stroke=p["line"])
        c.text(r, 14, 8, 380, 24, f"sample-file-{i+1}.mp4", 14, bold=True, name=f"Found{i+1}Name")
        c.text(r, 14, 34, 380, 20, "video  •  12.4 MB", 12, p["muted"], name=f"Found{i+1}Meta")
        c.button(r, 450, 13, 116, 40, "Download", r=10, action="None", value="", name=f"Found{i+1}Btn", size=13)
    qp = c.card(c.screen, 640, 196, 616, 504, "QueuePanel", 16)
    c.text(qp, 18, 12, 400, 26, "Downloads", 16, bold=True, name="QueueTitle")
    for i in range(6):
        r = c.box(qp, 12, 48 + i * 74, 592, 66, p["bg"], 12, f"Task{i+1}", stroke=p["line"])
        c.text(r, 14, 6, 360, 22, f"download-{i+1}.zip", 13, bold=True, name=f"Task{i+1}Name")
        c.bar(r, 14, 34, 400, 8, 40 + i * 10, p["accent"], f"Task{i+1}Bar")
        c.text(r, 14, 44, 400, 18, "42%  •  3.1 MB/s", 11, p["muted"], name=f"Task{i+1}Info")
        c.button(r, 440, 12, 70, 40, "✕", p["card"], "#F87171", 10, "None", "", f"Task{i+1}Cancel", size=14, stroke=p["line"])
        c.button(r, 518, 12, 66, 40, "📂", p["card"], p["fg"], 10, "None", "", f"Task{i+1}Open", size=14, stroke=p["line"])
    _js(c, r'''
const N = gui.native, url = gui.find("UrlInput"), status = gui.find("Status"), flabel = gui.find("FolderLabel");
let folder = gui.load("folder", "");
const kb = n => n >= 1073741824 ? (n / 1073741824).toFixed(2) + " GB" : n >= 1048576 ? (n / 1048576).toFixed(1) + " MB" : n >= 1024 ? (n / 1024).toFixed(0) + " KB" : n + " B";
const say = (t, c) => { status.Text = t; status.TextColor3 = c || "__ACC__"; };
const rows = [], slots = [];
for (let i = 1; i <= 6; i++) {
  rows.push({box: gui.find("Found" + i), name: gui.find("Found" + i + "Name"), meta: gui.find("Found" + i + "Meta"), btn: gui.find("Found" + i + "Btn")});
  slots.push({box: gui.find("Task" + i), name: gui.find("Task" + i + "Name"), bar: gui.find("Task" + i + "Bar"), info: gui.find("Task" + i + "Info"),
              cancel: gui.find("Task" + i + "Cancel"), open: gui.find("Task" + i + "Open"), id: null, path: ""});
}
rows.forEach(r => r.box.hide()); slots.forEach(s => s.box.hide());
function showFolder() { flabel.Text = "Folder: " + (folder || "(default Downloads)"); }
function ready() {
  if (!N.available) { say("⚠ التنزيل الحقيقي يحتاج تطبيق EXE (أو Play داخل المحرر). في المتصفح العادي نقدر بس نفتح الرابط.", "#FBBF24"); return; }
  if (!folder) N.defaultFolder(f => { folder = f; showFolder(); }); else showFolder();
  say("✔ جاهز — الصق رابط واضغط Analyze أو Download");
}
N.onReady(ready); showFolder(); setTimeout(() => { if (!N.available) ready(); }, 800);
gui.find("FolderBtn").onClick(() => { if (!N.available) return say("يحتاج تطبيق EXE", "#FBBF24"); N.pickFolder(f => { if (f) { folder = f; gui.save("folder", f); showFolder(); } }); });
function startDownload(u, name) {
  if (!N.available) { gui.open(u); return say("تم فتح الرابط في المتصفح (التنزيل المباشر يحتاج EXE).", "#FBBF24"); }
  const s = slots.find(x => !x.id); if (!s) return say("كل خانات التنزيل مشغولة — انتظر أو الغِ تنزيلاً", "#FBBF24");
  s.box.show(); s.name.Text = name || u.split("/").pop().split("?")[0] || "download"; s.bar.Value = 0; s.info.Text = "Starting…"; s.open.hide(); s.cancel.show(); s.path = "";
  s.id = N.download(u, {folder: folder, name: name || ""}, pr => { s.bar.Value = pr.percent || 0; s.info.Text = (pr.total > 0 ? Math.round(pr.percent) + "%  •  " + kb(pr.received) + " / " + kb(pr.total) : kb(pr.received)) + "  •  " + kb(pr.speed) + "/s"; },
    (ok, info) => { s.id = null; s.cancel.hide(); if (ok) { s.bar.Value = 100; s.path = info; s.name.Text = info.split(/[\\/]/).pop(); s.info.Text = "✔ Completed"; s.open.show(); say("✔ تم التنزيل: " + info); }
                    else { s.info.Text = "✘ " + info; say("✘ " + info, "#F87171"); } });
  s.cancel.onClick(() => { if (s.id) N.cancel(s.id); });
  s.open.onClick(() => { if (s.path) N.reveal(s.path); });
  say("⬇ بدأ التنزيل…");
}
gui.find("DownloadBtn").onClick(() => { const u = url.Text.trim(); if (!u) return say("الصق رابطاً أولاً", "#FBBF24"); startDownload(u, ""); });
gui.find("AnalyzeBtn").onClick(() => {
  const u = url.Text.trim(); if (!u) return say("الصق رابطاً أولاً", "#FBBF24");
  if (!N.available) return say("التحليل يحتاج تطبيق EXE (أو Play داخل المحرر).", "#FBBF24");
  say("🔎 جاري تحليل الرابط…"); rows.forEach(r => r.box.hide());
  N.analyze(u, res => {
    if (!res.ok) return say("✘ " + res.error, "#F87171");
    if (!res.items.length) return say(res.note || "لا يوجد ملفات", "#FBBF24");
    say("✔ " + (res.direct ? "رابط ملف مباشر: " : "لقيت " + res.items.length + " ملف في: ") + res.title);
    res.items.slice(0, 6).forEach((it, i) => { const r = rows[i]; r.box.show(); r.name.Text = it.name; r.meta.Text = it.kind + (it.size ? "  •  " + kb(it.size) : "") + "  •  " + it.via;
      r.btn.el.onclick = () => startDownload(it.url, it.name); r.btn.el.classList.add("btn"); });
  });
});
url.onEnter(() => gui.find("AnalyzeBtn").el.click());
''', "DownloaderLogic")


# ===================== 3) مشغل فيديو =====================
def w_video(c, **k):
    p = c.p
    c.topbar("Video Player", "Open your own video files")
    c.add(c.screen, "VideoFrame", "Player", 24, 80, 880, 495, Video="", Playing=False, Looped=False, Controls=False, ScaleType="Fit",
          BackgroundColor3="#000000", BackgroundTransparency=0).add(Node("UICorner", "UICorner", CornerRadius=14))
    bar = c.card(c.screen, 24, 588, 880, 124, "ControlBar", 14)
    c.slider(bar, 12, 8, 856, 0, "Seek")
    c.text(bar, 16, 40, 200, 20, "0:00 / 0:00", 12, p["muted"], name="TimeText")
    for i, (g, nm, w_) in enumerate((("⏪10", "Back10", 62), ("▶", "PlayBtn", 70), ("10⏩", "Fwd10", 62))):
        c.button(bar, 16 + i * 74 + (0 if i < 2 else 8), 64, w_, 46, g, p["accent"] if i == 1 else p["bg"], "#FFFFFF" if i == 1 else p["fg"], 23, "None", "", nm, size=15, stroke=None if i == 1 else p["line"])
    c.text(bar, 250, 64, 50, 46, "🔊", 18, align="Center", name="VolIcon")
    c.slider(bar, 296, 68, 150, 100, "Vol")
    _drop(c, bar, 470, 68, 100, 40, "1x, 0.5x, 0.75x, 1.25x, 1.5x, 2x", "Speed")
    c.toggle(bar, 586, 72, 96, 32, "Loop", False, "LoopToggle")
    c.button(bar, 696, 64, 80, 46, "⛶", p["bg"], p["fg"], 12, "None", "", "FullBtn", size=18, stroke=p["line"])
    c.button(bar, 786, 64, 84, 46, "📂 Open", r=12, action="None", value="", name="OpenBtn", size=13)
    pl = c.card(c.screen, 920, 80, 336, 632, "PlaylistPanel", 14)
    c.text(pl, 16, 12, 300, 26, "Playlist", 16, bold=True, name="PlaylistTitle")
    for i in range(8):
        c.button(pl, 10, 50 + i * 70, 316, 62, f"{i+1}.  (empty)", p["bg"], p["muted"], 12, "None", "", f"Track{i+1}", size=13, stroke=p["line"]).props["TextXAlignment"] = "Left"
    _js(c, r'''
const v = gui.find("Player"), seek = gui.find("Seek"), time = gui.find("TimeText"), play = gui.find("PlayBtn");
let list = [], idx = -1, drag = false;
const label = () => { for (let i = 0; i < 8; i++) { const t = gui.find("Track" + (i + 1)); t.Text = (i + 1) + ".  " + (list[i] ? list[i].name : "(empty)"); t.TextColor3 = i === idx ? "__ACC__" : "__MUTED__"; } };
function load(i) { if (!list[i]) return; idx = i; v.Source = list[i].url; v.Rate = +(gui.find("Speed").Text.replace("x", "")) || 1; v.Volume = gui.find("Vol").Value / 100; v.play(); label(); }
gui.find("OpenBtn").onClick(() => gui.pickFile("video/*", fs => { list = fs.slice(0, 8); load(0); }, true));
for (let i = 0; i < 8; i++) gui.find("Track" + (i + 1)).onClick(() => load(i));
play.onClick(() => v.toggle());
v.onPlay(() => play.Text = "⏸"); v.onPause(() => play.Text = "▶");
v.onTime(() => { if (!drag && v.Duration) seek.Value = v.CurrentTime / v.Duration * 100; time.Text = gui.format(v.CurrentTime) + " / " + gui.format(v.Duration); });
v.onLoaded(() => time.Text = "0:00 / " + gui.format(v.Duration));
v.onEnded(() => { if (!gui.find("LoopToggle").Checked && idx + 1 < list.length) load(idx + 1); });
seek.onChange(() => { if (v.Duration) v.CurrentTime = seek.Value / 100 * v.Duration; });
gui.find("Vol").onChange(() => v.Volume = gui.find("Vol").Value / 100);
gui.find("Speed").onChange(() => v.Rate = +(gui.find("Speed").Text.replace("x", "")) || 1);
gui.find("LoopToggle").onClick(() => gui.after(0, () => v.Looped = gui.find("LoopToggle").Checked));
gui.find("Back10").onClick(() => v.CurrentTime = Math.max(0, v.CurrentTime - 10));
gui.find("Fwd10").onClick(() => v.CurrentTime = v.CurrentTime + 10);
gui.find("FullBtn").onClick(() => v.fullscreen());
gui.find("Vol").Value = 80; label();
''', "VideoPlayerLogic")


# ===================== 4) مشغل صوت =====================
def w_audio(c, **k):
    p = c.p
    c.add(c.screen, "AudioPlayer", "Audio", 0, 0, 10, 10, Audio="", ShowControls=False, BackgroundTransparency=1)
    c.text(c.screen, 24, 28, 342, 22, "NOW PLAYING", 12, p["muted"], align="Center", name="Heading")
    c.thumb(c.screen, 55, 64, 280, 280, "♪", "AlbumArt", 28)
    c.text(c.screen, 24, 362, 342, 36, "No track selected", 24, bold=True, align="Center", name="SongTitle")
    c.text(c.screen, 24, 400, 342, 22, "Tap Open to choose audio files", 14, p["muted"], align="Center", name="SongSub")
    c.slider(c.screen, 30, 432, 330, 0, "Seek")
    c.text(c.screen, 30, 466, 90, 20, "0:00", 12, p["muted"], name="Elapsed")
    c.text(c.screen, 270, 466, 90, 20, "0:00", 12, p["muted"], align="Right", name="Total")
    for i, (g, d, nm) in enumerate((("⏮", 56, "PrevBtn"), ("▶", 76, "PlayBtn"), ("⏭", 56, "NextBtn"))):
        x = [66, 157, 268][i]
        c.button(c.screen, x, 494 + (76 - d) // 2, d, d, g, p["accent"] if i == 1 else p["card"], "#FFFFFF" if i == 1 else p["fg"], d // 2, "None", "", nm, size=22, grad=(p["accent"], p["accent2"], 135) if i == 1 else None)
    c.button(c.screen, 24, 590, 100, 40, "📂 Open", p["card"], p["fg"], 20, "None", "", "OpenBtn", size=12, stroke=p["line"])
    c.toggle(c.screen, 136, 594, 100, 32, "Loop", False, "LoopToggle")
    c.text(c.screen, 250, 594, 30, 32, "🔊", 14, align="Center", name="VolIcon")
    c.slider(c.screen, 276, 596, 96, 80, "Vol")
    for i in range(5):
        c.button(c.screen, 24, 650 + i * 38, 342, 34, f"{i+1}.  (empty)", p["panel"], p["muted"], 10, "None", "", f"Track{i+1}", size=12).props["TextXAlignment"] = "Left"
    _js(c, r'''
const a = gui.find("Audio"), seek = gui.find("Seek"), play = gui.find("PlayBtn");
let list = [], idx = -1, drag = false;
const label = () => { for (let i = 0; i < 5; i++) { const t = gui.find("Track" + (i + 1)); t.Text = (i + 1) + ".  " + (list[i] ? list[i].name.replace(/\.[^.]+$/, "") : "(empty)"); t.TextColor3 = i === idx ? "__ACC__" : "__MUTED__"; } };
function load(i) { if (!list[i]) return; idx = (i + list.length) % list.length; a.Source = list[idx].url; a.Volume = gui.find("Vol").Value / 100; a.play();
  gui.find("SongTitle").Text = list[idx].name.replace(/\.[^.]+$/, ""); gui.find("SongSub").Text = "Track " + (idx + 1) + " of " + list.length; label(); }
gui.find("OpenBtn").onClick(() => gui.pickFile("audio/*", fs => { list = fs.slice(0, 5); load(0); }, true));
for (let i = 0; i < 5; i++) gui.find("Track" + (i + 1)).onClick(() => load(i));
play.onClick(() => a.toggle());
a.onPlay(() => play.Text = "⏸"); a.onPause(() => play.Text = "▶");
gui.find("NextBtn").onClick(() => load(idx + 1)); gui.find("PrevBtn").onClick(() => load(idx - 1));
a.onTime(() => { if (a.Duration) seek.Value = a.CurrentTime / a.Duration * 100; gui.find("Elapsed").Text = gui.format(a.CurrentTime); });
a.onLoaded(() => gui.find("Total").Text = gui.format(a.Duration));
a.onEnded(() => { if (gui.find("LoopToggle").Checked) { a.CurrentTime = 0; a.play(); } else load(idx + 1); });
seek.onChange(() => { if (a.Duration) a.CurrentTime = seek.Value / 100 * a.Duration; });
gui.find("Vol").onChange(() => a.Volume = gui.find("Vol").Value / 100);
gui.find("Vol").Value = 80; label();
''', "AudioPlayerLogic")


# ===================== 5) ساعة إيقاف + مؤقت =====================
def w_stopwatch(c, **k):
    p = c.p
    c.text(c.screen, 24, 40, 342, 36, "Stopwatch", 28, bold=True, align="Center", name="Title")
    c.text(c.screen, 10, 120, 370, 90, "00:00.00", 66, bold=True, align="Center", name="TimeText")
    for i, (t, nm, col) in enumerate((("Start", "StartBtn", p["accent"]), ("Lap", "LapBtn", p["card"]), ("Reset", "ResetBtn", p["card"]))):
        c.button(c.screen, 24 + i * 118, 240, 106, 106, t, col, "#FFFFFF" if i == 0 else p["fg"], 53, "None", "", nm, size=16, stroke=None if i == 0 else p["line"])
    c.text(c.screen, 24, 368, 200, 24, "Laps", 16, bold=True, name="LapsTitle")
    lp = c.add(c.screen, "ScrollingFrame", "LapList", 24, 396, 342, 330, BackgroundTransparency=1)
    lp.add(Node("UIListLayout", "UIListLayout", Padding=6))
    for i in range(10):
        r = c.card(lp, 0, 0, 342, 44, f"Lap{i+1}", 10); r.props["Size"] = [1, 0, 0, 44]
        c.text(r, 14, 0, 100, 44, f"Lap {i+1}", 14, p["muted"], name=f"Lap{i+1}Name")
        c.text(r, 120, 0, 208, 44, "00:00.00", 16, bold=True, align="Right", name=f"Lap{i+1}Time")
        r.props["Visible"] = i < 3
    c.button(c.screen, 24, 760, 342, 52, "Go to Timer  →", p["card"], p["accent"], 14, "Go to screen", "Timer", "ToTimer", stroke=p["line"], size=14)
    _js(c, r'''
const tt = gui.find("TimeText"), start = gui.find("StartBtn");
let t0 = 0, acc = 0, run = false, h = null, lapN = 0, last = 0;
const f = ms => { const s = ms / 1000, m = Math.floor(s / 60); return String(m).padStart(2, "0") + ":" + (s % 60).toFixed(2).padStart(5, "0"); };
const now = () => acc + (run ? performance.now() - t0 : 0);
const tick = () => { tt.Text = f(now()); };
for (let i = 1; i <= 10; i++) gui.find("Lap" + i).hide();
start.onClick(() => { if (run) { acc = now(); run = false; clearInterval(h); start.Text = "Resume"; } else { t0 = performance.now(); run = true; h = setInterval(tick, 30); start.Text = "Pause"; } });
gui.find("LapBtn").onClick(() => { if (!run) return; lapN = Math.min(10, lapN + 1); const cur = now(); gui.find("Lap" + lapN + "Name").Text = "Lap " + lapN; gui.find("Lap" + lapN + "Time").Text = f(cur - last); gui.find("Lap" + lapN).show(); last = cur; });
gui.find("ResetBtn").onClick(() => { clearInterval(h); run = false; acc = 0; last = 0; lapN = 0; tt.Text = "00:00.00"; start.Text = "Start"; for (let i = 1; i <= 10; i++) gui.find("Lap" + i).hide(); });
''', "StopwatchLogic")
    t = c.new_screen("Timer")
    t.text(t.screen, 24, 40, 342, 36, "Timer", 28, bold=True, align="Center", name="TimerTitle")
    t.text(t.screen, 10, 140, 370, 90, "05:00", 72, bold=True, align="Center", name="TimeLeft")
    t.inp(t.screen, 24, 270, 200, 52, "Minutes", "Minutes").props["Text"] = "5"
    t.button(t.screen, 236, 270, 130, 52, "Start", r=14, action="None", value="", name="TimerStart", size=15)
    for i, m in enumerate((1, 5, 10, 25)):
        t.button(t.screen, 24 + i * 88, 340, 80, 44, f"{m} min", p["card"], p["fg"], 12, "None", "", f"Preset{i+1}", stroke=p["line"], size=13)
    t.bar(t.screen, 24, 412, 342, 10, 0, p["accent"], "TimerBar")
    t.button(t.screen, 24, 760, 342, 52, "←  Back to Stopwatch", p["card"], p["accent"], 14, "Go to screen", "MainScreen", "ToStopwatch", stroke=p["line"], size=14)
    _js(t, r'''
const left = gui.find("TimeLeft"), bar = gui.find("TimerBar"), mins = gui.find("Minutes");
let total = 0, end = 0, h = null;
const f = s => String(Math.floor(s / 60)).padStart(2, "0") + ":" + String(Math.floor(s % 60)).padStart(2, "0");
function show(sec) { left.Text = f(sec); bar.Value = total ? (1 - sec / total) * 100 : 0; }
gui.find("TimerStart").onClick(() => { clearInterval(h); total = Math.max(1, (parseFloat(mins.Text) || 1) * 60); end = Date.now() + total * 1000; show(total);
  h = setInterval(() => { const s = Math.max(0, Math.round((end - Date.now()) / 1000)); show(s); if (s <= 0) { clearInterval(h); gui.alert("⏰ Time is up!"); } }, 250); });
for (let i = 1; i <= 4; i++) gui.find("Preset" + i).onClick(() => { mins.Text = String([1, 5, 10, 25][i - 1]); left.Text = f([1, 5, 10, 25][i - 1] * 60); });
''', "TimerLogic")


# ===================== 6) مولّد كلمات سر =====================
def w_passgen(c, **k):
    p = c.p
    c.text(c.screen, 24, 40, 342, 36, "Password Generator", 26, bold=True, align="Center", name="Title")
    c.text(c.screen, 24, 78, 342, 22, "Secure random passwords (crypto API)", 13, p["muted"], align="Center", name="Sub")
    c.inp(c.screen, 24, 130, 342, 64, "Press Generate", "Output", 14).props["TextSize"] = 18
    c.bar(c.screen, 24, 208, 342, 8, 0, "#EF4444", "Strength")
    c.text(c.screen, 24, 222, 342, 22, "Strength", 12, p["muted"], name="StrengthText")
    c.text(c.screen, 24, 270, 200, 24, "Length: 16", 15, bold=True, name="LenLabel")
    c.slider(c.screen, 24, 298, 342, 28, "LenSlider")
    for i, (t, on) in enumerate((("Uppercase (A-Z)", True), ("Lowercase (a-z)", True), ("Numbers (0-9)", True), ("Symbols (!@#$)", True))):
        c.toggle(c.screen, 24, 350 + i * 50, 342, 38, t, on, f"Opt{i+1}")
    c.button(c.screen, 24, 570, 342, 56, "Generate", r=14, action="None", value="", name="GenBtn", grad=(p["accent"], p["accent2"], 0), size=16)
    c.button(c.screen, 24, 640, 342, 52, "Copy", p["card"], p["fg"], 14, "None", "", "CopyBtn", stroke=p["line"], size=15)
    c.text(c.screen, 24, 706, 342, 22, "", 13, p["accent"], align="Center", name="Msg")
    _js(c, r'''
const out = gui.find("Output"), sl = gui.find("LenSlider"), lab = gui.find("LenLabel");
const sets = ["ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz", "0123456789", "!@#$%^&*()-_=+[]{};:,.?"];
const len = () => Math.round(8 + sl.Value / 100 * 56);
const rnd = n => { const a = new Uint32Array(1); let x; do { crypto.getRandomValues(a); x = a[0]; } while (x >= Math.floor(4294967296 / n) * n); return x % n; };
function gen() {
  const on = [1, 2, 3, 4].map(i => gui.find("Opt" + i).Checked), pools = sets.filter((_, i) => on[i]);
  if (!pools.length) { gui.find("Msg").Text = "فعّل خياراً واحداً على الأقل"; return; }
  const all = pools.join(""), chars = pools.map(s => s[rnd(s.length)]);
  while (chars.length < len()) chars.push(all[rnd(all.length)]);
  for (let i = chars.length - 1; i > 0; i--) { const j = rnd(i + 1); [chars[i], chars[j]] = [chars[j], chars[i]]; }
  const pw = chars.join(""); out.Text = pw;
  const score = Math.min(100, Math.round(len() * Math.log2(all.length) / 128 * 100));
  gui.find("Strength").Value = score; gui.find("Strength").BackgroundColor3 = "__LINE__";
  gui.find("StrengthText").Text = "Strength: " + (score < 35 ? "weak" : score < 65 ? "good" : "strong") + "  (" + Math.round(len() * Math.log2(all.length)) + " bits)";
}
sl.onChange(() => { lab.Text = "Length: " + len(); }); sl.Value = 20; lab.Text = "Length: " + len();
gui.find("GenBtn").onClick(gen);
gui.find("CopyBtn").onClick(() => { if (out.Text) { gui.copy(out.Text); gui.find("Msg").Text = "✔ Copied"; setTimeout(() => gui.find("Msg").Text = "", 1500); } });
for (let i = 1; i <= 4; i++) gui.find("Opt" + i).onClick(() => gui.after(0, gen));
gen();
''', "PassLogic")


# ===================== 7) محوّل وحدات =====================
def w_converter(c, **k):
    p = c.p
    c.text(c.screen, 24, 40, 342, 36, "Unit Converter", 26, bold=True, align="Center", name="Title")
    _drop(c, c.screen, 24, 110, 342, 50, "Length, Weight, Temperature, Speed, Data", "Category")
    c.inp(c.screen, 24, 190, 342, 64, "Amount", "Amount", 14).props.update(TextSize=24, Text="1")
    _drop(c, c.screen, 24, 270, 342, 50, "Kilometer", "FromUnit")
    c.button(c.screen, 155, 332, 80, 40, "⇅", p["card"], p["accent"], 20, "None", "", "SwapBtn", size=20, stroke=p["line"])
    _drop(c, c.screen, 24, 384, 342, 50, "Mile", "ToUnit")
    rs = c.card(c.screen, 24, 460, 342, 150, "ResultCard", 18)
    c.text(rs, 0, 18, 342, 24, "Result", 13, p["muted"], align="Center", name="ResLabel")
    c.text(rs, 10, 48, 322, 70, "0.621371", 42, p["accent"], True, "Center", "Result")
    c.text(rs, 10, 112, 322, 24, "km → mi", 13, p["muted"], align="Center", name="ResUnits")
    _js(c, r'''
const U = {
  Length: {Meter: 1, Kilometer: 1000, Centimeter: .01, Millimeter: .001, Mile: 1609.344, Yard: .9144, Foot: .3048, Inch: .0254},
  Weight: {Kilogram: 1, Gram: .001, Milligram: 1e-6, Pound: .45359237, Ounce: .028349523, Ton: 1000},
  Speed: {"m/s": 1, "km/h": 1 / 3.6, mph: .44704, Knot: .514444},
  Data: {Byte: 1, Kilobyte: 1024, Megabyte: 1048576, Gigabyte: 1073741824, Terabyte: 1099511627776},
  Temperature: {Celsius: 1, Fahrenheit: 1, Kelvin: 1}
};
const cat = gui.find("Category"), from = gui.find("FromUnit"), to = gui.find("ToUnit"), amt = gui.find("Amount");
function temp(v, a, b) { const c = a === "Celsius" ? v : a === "Fahrenheit" ? (v - 32) * 5 / 9 : v - 273.15; return b === "Celsius" ? c : b === "Fahrenheit" ? c * 9 / 5 + 32 : c + 273.15; }
function calc() {
  const c = cat.Text, a = from.Text, b = to.Text, v = parseFloat(amt.Text);
  if (isNaN(v) || !U[c] || !(a in U[c]) || !(b in U[c])) { gui.find("Result").Text = "—"; return; }
  const r = c === "Temperature" ? temp(v, a, b) : v * U[c][a] / U[c][b];
  gui.find("Result").Text = String(+r.toPrecision(8)); gui.find("ResUnits").Text = a + " → " + b;
}
function fill() { const names = Object.keys(U[cat.Text]); from.setOptions(names); to.setOptions(names); to.Text = names[Math.min(1, names.length - 1)]; from.Text = names[0]; calc(); }
cat.onChange(fill); from.onChange(calc); to.onChange(calc); amt.onInput(calc);
gui.find("SwapBtn").onClick(() => { const a = from.Text; from.Text = to.Text; to.Text = a; calc(); });
fill(); from.Text = "Kilometer"; to.Text = "Mile"; calc();
''', "ConvLogic")


# ===================== 8) X-O =====================
def w_tictactoe(c, **k):
    p = c.p
    c.text(c.screen, 24, 40, 342, 36, "Tic Tac Toe", 28, bold=True, align="Center", name="Title")
    c.text(c.screen, 24, 90, 342, 28, "Your turn (X)", 18, p["accent"], True, "Center", "Status")
    for i in range(9):
        c.button(c.screen, 24 + (i % 3) * 116, 140 + (i // 3) * 116, 110, 110, "", p["card"], p["fg"], 18, "None", "", f"Cell{i+1}", size=48, stroke=p["line"])
    for i, (t, nm) in enumerate((("X", "ScoreX"), ("Draw", "ScoreD"), ("O", "ScoreO"))):
        cd = c.card(c.screen, 24 + i * 116, 500, 110, 80, f"ScoreCard{i+1}", 14)
        c.text(cd, 0, 10, 110, 20, t, 12, p["muted"], align="Center", name=f"ScoreLabel{i+1}")
        c.text(cd, 0, 32, 110, 40, "0", 28, bold=True, align="Center", name=nm)
    c.toggle(c.screen, 24, 604, 342, 36, "Play vs Computer", True, "VsCpu")
    c.button(c.screen, 24, 656, 342, 54, "New game", r=14, action="None", value="", name="ResetBtn", size=15, grad=(p["accent"], p["accent2"], 0))
    _js(c, r'''
const cells = [...Array(9)].map((_, i) => gui.find("Cell" + (i + 1)));
let b = Array(9).fill(""), turn = "X", over = false, sc = gui.load("score", {X: 0, O: 0, D: 0});
const L = [[0,1,2],[3,4,5],[6,7,8],[0,3,6],[1,4,7],[2,5,8],[0,4,8],[2,4,6]];
const win = (bd, m) => L.find(l => l.every(i => bd[i] === m));
function paint() { cells.forEach((c, i) => { c.Text = b[i]; c.TextColor3 = b[i] === "X" ? "__ACC__" : "__ACC2__"; }); gui.find("ScoreX").Text = sc.X; gui.find("ScoreO").Text = sc.O; gui.find("ScoreD").Text = sc.D; }
function end() { const w = win(b, "X") ? "X" : win(b, "O") ? "O" : b.every(Boolean) ? "D" : null; if (!w) return false; over = true; sc[w]++; gui.save("score", sc);
  const l = win(b, w); if (l) l.forEach(i => cells[i].BackgroundColor3 = "__LINE__"); gui.find("Status").Text = w === "D" ? "Draw!" : w + " wins! 🎉"; paint(); return true; }
function minimax(bd, m) { const w = win(bd, "O") ? 1 : win(bd, "X") ? -1 : bd.every(Boolean) ? 0 : null; if (w !== null) return {s: w};
  let best = {s: m === "O" ? -2 : 2}; bd.forEach((v, i) => { if (v) return; bd[i] = m; const r = minimax(bd, m === "O" ? "X" : "O"); bd[i] = ""; if (m === "O" ? r.s > best.s : r.s < best.s) best = {s: r.s, i}; }); return best; }
function cpu() { const m = Math.random() < 0.2 ? {i: b.map((v, i) => v ? -1 : i).filter(i => i >= 0)[0]} : minimax(b, "O"); b[m.i] = "O"; turn = "X"; if (!end()) gui.find("Status").Text = "Your turn (X)"; paint(); }
cells.forEach((c, i) => c.onClick(() => { if (over || b[i]) return; b[i] = turn; paint(); if (end()) return;
  if (gui.find("VsCpu").Checked && turn === "X") { turn = "O"; gui.find("Status").Text = "Thinking…"; setTimeout(cpu, 250); } else { turn = turn === "X" ? "O" : "X"; gui.find("Status").Text = "Turn: " + turn; } }));
function reset() { b = Array(9).fill(""); turn = "X"; over = false; cells.forEach(c => c.BackgroundColor3 = "__CARD__"); gui.find("Status").Text = "Your turn (X)"; paint(); }
gui.find("ResetBtn").onClick(reset); reset();
''', "XOLogic")


# ===================== 9) أدوات نصوص =====================
def w_wordcount(c, **k):
    p = c.p
    c.topbar("Text Tools", "Live statistics")
    ed = c.inp(c.screen, 24, 84, 820, 560, "Type or paste your text here…", "Editor", 16)
    ed.props.update(MultiLine=True, TextSize=17)
    for i, (t, nm) in enumerate((("Words", "Words"), ("Characters", "Chars"), ("Sentences", "Sentences"), ("Paragraphs", "Paras"), ("Reading time", "Reading"))):
        cd = c.card(c.screen, 864, 84 + i * 90, 392, 80, f"Stat{i+1}", 14)
        c.text(cd, 18, 10, 200, 20, t, 12, p["muted"], name=f"Stat{i+1}Label")
        c.text(cd, 18, 32, 350, 40, "0", 28, p["accent"], True, name=nm)
    for i, (t, nm) in enumerate((("UPPER", "UpBtn"), ("lower", "LowBtn"), ("Title Case", "TitleBtn"), ("Reverse", "RevBtn"), ("Copy", "CopyBtn"), ("Clear", "ClearBtn"))):
        c.button(c.screen, 24 + i * 140, 658, 130, 44, t, p["accent"] if nm == "CopyBtn" else p["card"], "#FFFFFF" if nm == "CopyBtn" else p["fg"], 12, "None", "", nm, size=13, stroke=None if nm == "CopyBtn" else p["line"])
    c.text(c.screen, 864, 540, 392, 100, "", 13, p["muted"], name="Hint")
    _js(c, r'''
const ed = gui.find("Editor");
function stats() { const t = ed.Text, w = (t.trim().match(/\S+/g) || []).length;
  gui.find("Words").Text = w; gui.find("Chars").Text = t.length; gui.find("Sentences").Text = (t.match(/[^.!?؟]+[.!?؟]+|[^.!?؟]+$/g) || []).filter(s => s.trim()).length;
  gui.find("Paras").Text = t.split(/\n\s*\n/).filter(s => s.trim()).length; const m = w / 200; gui.find("Reading").Text = w ? (m < 1 ? "< 1 min" : Math.round(m) + " min") : "0"; }
ed.onInput(stats); stats();
const set = f => { ed.Text = f(ed.Text); stats(); };
gui.find("UpBtn").onClick(() => set(t => t.toUpperCase())); gui.find("LowBtn").onClick(() => set(t => t.toLowerCase()));
gui.find("TitleBtn").onClick(() => set(t => t.toLowerCase().replace(/(^|\s)\S/g, x => x.toUpperCase())));
gui.find("RevBtn").onClick(() => set(t => [...t].reverse().join("")));
gui.find("ClearBtn").onClick(() => set(() => ""));
gui.find("CopyBtn").onClick(() => { gui.copy(ed.Text); gui.find("Hint").Text = "✔ Copied"; });
''', "TextLogic")


# ===================== 10) مهام حقيقية =====================
def w_todo(c, **k):
    p = c.p
    c.text(c.screen, 24, 36, 342, 38, "My Tasks", 30, bold=True, name="Title")
    c.text(c.screen, 24, 76, 342, 22, "0 tasks left", 13, p["muted"], name="Counter")
    c.inp(c.screen, 24, 112, 270, 50, "Add a new task…", "NewTask", 14)
    c.button(c.screen, 306, 112, 60, 50, "＋", r=14, action="None", value="", name="AddBtn", size=24)
    for i, t in enumerate(("All", "Active", "Done")):
        c.button(c.screen, 24 + i * 92, 176, 84, 34, t, p["accent"] if i == 0 else p["card"], "#FFFFFF" if i == 0 else p["muted"], 17, "None", "", f"Filter{i+1}", size=12)
    c.button(c.screen, 276, 176, 90, 34, "Clear done", p["bg"], "#F87171", 17, "None", "", "ClearDone", size=12, stroke=p["line"])
    lst = c.add(c.screen, "ScrollingFrame", "TaskList", 24, 224, 342, 590, BackgroundTransparency=1)
    lst.add(Node("UIListLayout", "UIListLayout", Padding=8))
    t = c.card(lst, 0, 0, 342, 58, "TaskTemplate", 14); t.props["Size"] = [1, 0, 0, 58]
    c.toggle(t, 14, 11, 250, 36, "Task text", False, "TaskCheck")
    c.button(t, 280, 9, 52, 40, "🗑", p["bg"], "#F87171", 10, "None", "", "TaskDel", size=16)
    _js(c, r'''
const tpl = gui.find("TaskTemplate"), input = gui.find("NewTask");
let tasks = gui.load("tasks", [{t: "Plan the week", d: true}, {t: "Design the new screen", d: false}, {t: "Reply to messages", d: false}]), filter = 0;
tpl.hide();
const rows = [];
function counter() { gui.find("Counter").Text = tasks.filter(x => !x.d).length + " tasks left • " + tasks.filter(x => x.d).length + " done"; }
function apply() { rows.forEach(r => { const d = r.t.d; r.row.Visible = filter === 0 || (filter === 1 && !d) || (filter === 2 && d); }); for (let i = 0; i < 3; i++) { const b = gui.find("Filter" + (i + 1)); b.BackgroundColor3 = i === filter ? "__ACC__" : "__CARD__"; b.TextColor3 = i === filter ? "#FFFFFF" : "__MUTED__"; } counter(); gui.save("tasks", tasks); }
function add(t) { const row = gui.clone("TaskTemplate"), chk = row.find("TaskCheck"); chk.Text = t.t; chk.Checked = t.d; const rec = {row, t}; rows.push(rec);
  chk.onClick(() => gui.after(0, () => { t.d = chk.Checked; apply(); }));
  row.find("TaskDel").onClick(() => { row.remove(); rows.splice(rows.indexOf(rec), 1); tasks.splice(tasks.indexOf(t), 1); apply(); }); }
tasks.forEach(add); apply();
function addNew() { const v = input.Text.trim(); if (!v) return; const t = {t: v, d: false}; tasks.push(t); add(t); input.Text = ""; apply(); }
gui.find("AddBtn").onClick(addNew); input.onEnter(addNew);
for (let i = 0; i < 3; i++) gui.find("Filter" + (i + 1)).onClick(() => { filter = i; apply(); });
gui.find("ClearDone").onClick(() => { for (let i = rows.length - 1; i >= 0; i--) if (rows[i].t.d) { rows[i].row.remove(); tasks.splice(tasks.indexOf(rows[i].t), 1); rows.splice(i, 1); } apply(); });
''', "TodoLogic")


# ===================== 11) ملاحظات حقيقية =====================
def w_notes(c, **k):
    p = c.p
    c.sidebar(("Notes",), 0, 0, 0)  # placeholder removed below
    c.screen.children = [n for n in c.screen.children if n.name != "Sidebar"]
    lst = c.box(c.screen, 0, 0, 330, 720, p["panel"], name="NoteList")
    c.text(lst, 20, 16, 200, 34, "My notes", 22, bold=True, name="ListTitle")
    c.button(lst, 232, 16, 84, 34, "＋ New", r=17, action="None", value="", name="NewNote", size=13)
    for i in range(6):
        c.button(lst, 10, 66 + i * 76, 310, 68, f"Note {i+1}", p["card"] if i == 0 else p["panel"], p["fg"], 12, "None", "", f"Slot{i+1}", size=14).props["TextXAlignment"] = "Left"
    c.text(c.screen, 360, 24, 600, 22, "Saved automatically", 12, p["muted"], name="SaveInfo")
    c.inp(c.screen, 360, 54, 900, 58, "Title", "TitleInput", 12).props["TextSize"] = 24
    ed = c.inp(c.screen, 360, 128, 900, 500, "Start writing…", "BodyInput", 14)
    ed.props.update(MultiLine=True, TextSize=17)
    c.button(c.screen, 1060, 648, 200, 48, "🗑 Delete note", p["card"], "#F87171", 12, "None", "", "DelNote", size=13, stroke=p["line"])
    _js(c, r'''
let notes = gui.load("notes", []); while (notes.length < 6) notes.push({t: "", b: ""});
let cur = 0; const ti = gui.find("TitleInput"), bi = gui.find("BodyInput");
function labels() { notes.forEach((n, i) => { const s = gui.find("Slot" + (i + 1)); s.Text = n.t || (n.b ? n.b.slice(0, 22) : "Empty note " + (i + 1)); s.BackgroundColor3 = i === cur ? "__CARD__" : "__PANEL__"; }); }
function show(i) { cur = i; ti.Text = notes[i].t; bi.Text = notes[i].b; labels(); }
function save() { notes[cur].t = ti.Text; notes[cur].b = bi.Text; gui.save("notes", notes); gui.find("SaveInfo").Text = "Saved ✔ " + new Date().toLocaleTimeString(); labels(); }
ti.onInput(save); bi.onInput(save);
for (let i = 0; i < 6; i++) gui.find("Slot" + (i + 1)).onClick(() => show(i));
gui.find("NewNote").onClick(() => { const i = notes.findIndex(n => !n.t && !n.b); show(i < 0 ? 0 : i); ti.focus(); });
gui.find("DelNote").onClick(() => { notes[cur] = {t: "", b: ""}; gui.save("notes", notes); show(cur); });
show(0);
''', "NotesLogic")


# ===================== 12) طقس مباشر =====================
def w_weather_live(c, **k):
    p = c.p
    c.box(c.screen, 0, 0, 390, 844, p["bg"], name="Sky", grad=(p["accent"], p["accent2"], 160))
    c.inp(c.screen, 24, 36, 262, 48, "Search city…", "CityInput", 24).props["BackgroundColor3"] = "#FFFFFF"
    c.screen.children[-1].props["TextColor3"] = "#0F172A"
    c.button(c.screen, 298, 36, 68, 48, "Go", p["card"], "#FFFFFF", 24, "None", "", "SearchBtn", size=14, alpha=.35)
    c.text(c.screen, 24, 104, 342, 34, "Dubai", 28, "#FFFFFF", True, "Center", "City")
    c.text(c.screen, 24, 138, 342, 20, "Enter a city and press Go", 13, "#FFFFFFC0", align="Center", name="Sub")
    c.text(c.screen, 24, 176, 342, 120, "--°", 100, "#FFFFFF", True, "Center", "Temp")
    c.text(c.screen, 24, 304, 342, 30, "☀", 40, "#FFFFFF", False, "Center", "Icon")
    c.text(c.screen, 24, 350, 342, 28, "—", 20, "#FFFFFF", False, "Center", "Cond")
    c.text(c.screen, 24, 382, 342, 22, "Wind — • Humidity —", 13, "#FFFFFFC0", align="Center", name="Extra")
    dd = c.box(c.screen, 20, 430, 350, 380, "#FFFFFF", 22, "Daily", alpha=.85)
    for i in range(7):
        c.text(dd, 18, 12 + i * 52, 90, 40, "—", 15, "#0F172A", True, name=f"Day{i+1}")
        c.text(dd, 110, 12 + i * 52, 50, 40, "·", 22, "#0F172A", align="Center", name=f"DayIcon{i+1}")
        c.text(dd, 170, 12 + i * 52, 160, 40, "—", 15, "#334155", align="Right", name=f"DayRange{i+1}")
    _js(c, r'''
const WC = {0: ["Clear sky", "☀"], 1: ["Mostly clear", "🌤"], 2: ["Partly cloudy", "⛅"], 3: ["Overcast", "☁"], 45: ["Fog", "🌫"], 48: ["Fog", "🌫"], 51: ["Light drizzle", "🌦"], 53: ["Drizzle", "🌦"], 55: ["Heavy drizzle", "🌧"],
  61: ["Light rain", "🌧"], 63: ["Rain", "🌧"], 65: ["Heavy rain", "🌧"], 71: ["Light snow", "🌨"], 73: ["Snow", "🌨"], 75: ["Heavy snow", "❄"], 80: ["Showers", "🌦"], 81: ["Showers", "🌧"], 82: ["Violent showers", "⛈"], 95: ["Thunderstorm", "⛈"], 96: ["Thunderstorm + hail", "⛈"], 99: ["Thunderstorm + hail", "⛈"]};
const wc = c => WC[c] || ["—", "·"];
const sub = t => gui.find("Sub").Text = t;
async function search(q) {
  q = (q || "").trim(); if (!q) return; sub("Searching…");
  try {
    const g = await (await fetch("https://geocoding-api.open-meteo.com/v1/search?count=1&language=en&name=" + encodeURIComponent(q))).json();
    if (!g.results || !g.results.length) return sub("City not found");
    const c = g.results[0];
    const w = await (await fetch("https://api.open-meteo.com/v1/forecast?latitude=" + c.latitude + "&longitude=" + c.longitude + "&current=temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m&daily=weather_code,temperature_2m_max,temperature_2m_min&timezone=auto")).json();
    gui.save("city", q);
    gui.find("City").Text = c.name + (c.country ? ", " + c.country : ""); sub("Updated " + new Date().toLocaleTimeString());
    gui.find("Temp").Text = Math.round(w.current.temperature_2m) + "°"; const cur = wc(w.current.weather_code);
    gui.find("Icon").Text = cur[1]; gui.find("Cond").Text = cur[0];
    gui.find("Extra").Text = "Wind " + Math.round(w.current.wind_speed_10m) + " km/h • Humidity " + w.current.relative_humidity_2m + "%";
    w.daily.time.slice(0, 7).forEach((d, i) => { gui.find("Day" + (i + 1)).Text = new Date(d).toLocaleDateString("en", {weekday: "short", day: "numeric"});
      gui.find("DayIcon" + (i + 1)).Text = wc(w.daily.weather_code[i])[1];
      gui.find("DayRange" + (i + 1)).Text = Math.round(w.daily.temperature_2m_min[i]) + "°  —  " + Math.round(w.daily.temperature_2m_max[i]) + "°"; });
  } catch (e) { sub("No internet or service unavailable"); }
}
gui.find("SearchBtn").onClick(() => search(gui.find("CityInput").Text)); gui.find("CityInput").onEnter(() => search(gui.find("CityInput").Text));
search(gui.load("city", "Dubai"));
''', "WeatherLogic")


ARCH = {"w_browser": w_browser, "w_downloader": w_downloader, "w_video": w_video, "w_audio": w_audio, "w_stopwatch": w_stopwatch,
        "w_passgen": w_passgen, "w_converter": w_converter, "w_tictactoe": w_tictactoe, "w_wordcount": w_wordcount, "w_todo": w_todo,
        "w_notes": w_notes, "w_weather_live": w_weather_live}
CAT = "⚡ Working Apps"
TEMPLATES_W = [
    (CAT, "Web Browser (tabs, history)", "w_browser", "midnight", {}),
    (CAT, "Link Downloader (real downloads)", "w_downloader", "ocean", {}),
    (CAT, "Video Player (open files, playlist)", "w_video", "graphite", {}),
    (CAT, "Audio Player (playlist)", "w_audio", "violet", {}),
    (CAT, "To-do List (saves tasks)", "w_todo", "mint", {}),
    (CAT, "Notes (autosave)", "w_notes", "amber", {}),
    (CAT, "Stopwatch & Timer", "w_stopwatch", "emerald", {}),
    (CAT, "Password Generator", "w_passgen", "slate", {}),
    (CAT, "Unit Converter", "w_converter", "ice", {}),
    (CAT, "Tic Tac Toe (vs computer)", "w_tictactoe", "sunset", {}),
    (CAT, "Text Tools & Word Counter", "w_wordcount", "midnight", {}),
    (CAT, "Live Weather (internet)", "w_weather_live", "ocean", {}),
]
PHONE_W = {"w_audio", "w_todo", "w_stopwatch", "w_passgen", "w_converter", "w_tictactoe", "w_weather_live"}
