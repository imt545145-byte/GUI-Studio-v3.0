"""40 قالب تطبيق حقيقي ومتنوع (واجهات فقط) — كل قالب تصميم مختلف وكل عنصر فيه قابل للتعديل.
الواجهات هنا نماذج بصرية؛ لا تتصل بأي خدمة خارجية، وتقدر تربطها بمنطقك عبر LocalScript (JavaScript)."""
from .model import Project, Node

PAL = {
    "midnight": dict(bg="#0B1020", panel="#121A30", card="#182240", accent="#4F8CFF", accent2="#8B5CF6", fg="#F1F5F9", muted="#94A3B8", line="#27345E"),
    "emerald": dict(bg="#07130F", panel="#0D1F18", card="#12291F", accent="#22C55E", accent2="#14B8A6", fg="#ECFDF5", muted="#8FB5A3", line="#1F3F2F"),
    "sunset": dict(bg="#180E12", panel="#22141A", card="#2E1B23", accent="#FB7185", accent2="#F59E0B", fg="#FFF1F2", muted="#C79AA3", line="#432732"),
    "ocean": dict(bg="#06141F", panel="#0B2231", card="#103048", accent="#38BDF8", accent2="#6366F1", fg="#F0F9FF", muted="#8FB3C9", line="#1B4361"),
    "violet": dict(bg="#110B1E", panel="#1A1230", card="#261A44", accent="#A855F7", accent2="#EC4899", fg="#FAF5FF", muted="#B7A3D6", line="#3A2A66"),
    "amber": dict(bg="#15110A", panel="#1F190E", card="#2B2213", accent="#F59E0B", accent2="#EF4444", fg="#FFFBEB", muted="#C9B27A", line="#41351B"),
    "slate": dict(bg="#0F172A", panel="#1E293B", card="#273449", accent="#14B8A6", accent2="#38BDF8", fg="#F1F5F9", muted="#94A3B8", line="#334155"),
    "graphite": dict(bg="#0D0E11", panel="#16181D", card="#1F2229", accent="#F97316", accent2="#FACC15", fg="#F4F4F5", muted="#A1A1AA", line="#2D3139"),
    "light": dict(bg="#F1F4F9", panel="#FFFFFF", card="#FFFFFF", accent="#2563EB", accent2="#7C3AED", fg="#0F172A", muted="#64748B", line="#E2E8F0"),
    "mint": dict(bg="#EEF9F4", panel="#FFFFFF", card="#FFFFFF", accent="#10B981", accent2="#0EA5E9", fg="#0B2F25", muted="#5B7F73", line="#D3EBE0"),
    "rose": dict(bg="#FFF3F5", panel="#FFFFFF", card="#FFFFFF", accent="#E11D48", accent2="#F97316", fg="#3B0A18", muted="#8A5A66", line="#F6D5DC"),
    "ice": dict(bg="#EAF4FF", panel="#FFFFFF", card="#FFFFFF", accent="#0284C7", accent2="#4F46E5", fg="#0C2340", muted="#5F7C99", line="#D2E4F6"),
}
PALETTES = [(p["bg"], p["panel"], p["accent"], p["fg"]) for p in PAL.values()]  # توافق مع النسخ القديمة


class Ctx:
    def __init__(self, project, screen, pal):
        self.proj, self.screen, self.p = project, screen, pal
        self.W, self.H = int(screen.props["Width"]), int(screen.props["Height"])

    def add(self, parent, cls, base, x, y, w, h, **pr):
        d = dict(Position=[0, x, 0, y], Size=[0, w, 0, h], BackgroundTransparency=1)
        d.update(pr)
        n = Node(cls, self.proj.unique_name(base), **d)
        parent.add(n)
        return n

    def box(self, parent, x, y, w, h, color=None, r=0, name="Box", stroke=None, grad=None, alpha=0, **pr):
        n = self.add(parent, "Frame", name, x, y, w, h, BackgroundColor3=color or self.p["card"], BackgroundTransparency=alpha, **pr)
        if r: n.add(Node("UICorner", "UICorner", CornerRadius=r))
        if stroke: n.add(Node("UIStroke", "UIStroke", Color=stroke, Thickness=1))
        if grad: n.add(Node("UIGradient", "UIGradient", Color0=grad[0], Color1=grad[1], Rotation=grad[2] if len(grad) > 2 else 90))
        return n

    def text(self, parent, x, y, w, h, text, size=14, color=None, bold=False, align="Left", name="Text"):
        return self.add(parent, "TextLabel", name, x, y, w, h, Text=text, TextSize=size, TextColor3=color or self.p["fg"],
                        Bold=bold, TextXAlignment=align, TextWrapped=True)

    def button(self, parent, x, y, w, h, text, color=None, fg="#FFFFFF", r=10, action="Show message", value=None,
               name="Button", grad=None, size=14, alpha=0, stroke=None):
        n = self.add(parent, "TextButton", name, x, y, w, h, Text=text, TextSize=size, Bold=True, TextColor3=fg,
                     BackgroundColor3=color or self.p["accent"], BackgroundTransparency=alpha, Action=action,
                     ActionValue=(text + " — demo UI") if value is None else value)
        if r: n.add(Node("UICorner", "UICorner", CornerRadius=r))
        if stroke: n.add(Node("UIStroke", "UIStroke", Color=stroke, Thickness=1))
        if grad: n.add(Node("UIGradient", "UIGradient", Color0=grad[0], Color1=grad[1], Rotation=grad[2] if len(grad) > 2 else 90))
        return n

    def inp(self, parent, x, y, w, h, hint, name="Input", r=10):
        n = self.add(parent, "TextBox", name, x, y, w, h, PlaceholderText=hint, Text="", TextSize=14, TextColor3=self.p["fg"],
                     BackgroundColor3=self.p["bg"], BackgroundTransparency=0, TextXAlignment="Left")
        n.add(Node("UICorner", "UICorner", CornerRadius=r)); n.add(Node("UIStroke", "UIStroke", Color=self.p["line"], Thickness=1))
        return n

    def bar(self, parent, x, y, w, h, value, color=None, name="Progress"):
        return self.add(parent, "ProgressBar", name, x, y, w, h, Value=value, BackgroundColor3=self.p["line"],
                        FillColor3=color or self.p["accent"], BackgroundTransparency=0)

    def toggle(self, parent, x, y, w, h, text, on=False, name="Toggle"):
        return self.add(parent, "Toggle", name, x, y, w, h, Text=text, Checked=on, TextColor3=self.p["fg"], TextSize=14)

    def slider(self, parent, x, y, w, value, name="Slider"):
        return self.add(parent, "Slider", name, x, y, w, 30, Value=value, BackgroundColor3=self.p["accent"])

    def dot(self, parent, x, y, d, color, text="", name="Avatar", fg="#FFFFFF", size=None):
        n = self.box(parent, x, y, d, d, color, r=d // 2, name=name)
        if text: self.text(n, 0, 0, d, d, text, size or max(11, d // 2.4), fg, True, "Center", name + "Label")
        return n

    def line(self, parent, x, y, w, name="Divider"):
        return self.box(parent, x, y, w, 1, self.p["line"], name=name)

    def topbar(self, title, right="", h=64):
        bar = self.box(self.screen, 0, 0, self.W, h, self.p["panel"], name="TopBar")
        self.text(bar, 24, 0, 520, h, title, 20, bold=True, name="AppTitle")
        if right: self.text(bar, self.W - 424, 0, 400, h, right, 12, self.p["muted"], align="Right", name="TopRight")
        self.line(self.screen, 0, h, self.W, "TopLine")
        return bar

    def sidebar(self, items, w=220, active=0, y0=0, brand=None):
        sb = self.box(self.screen, 0, y0, w, self.H - y0, self.p["panel"], name="Sidebar")
        yy = 22
        if brand:
            self.dot(sb, 20, 20, 34, self.p["accent"], brand[:1], "Logo")
            self.text(sb, 64, 20, w - 76, 34, brand, 17, bold=True, name="Brand"); yy = 78
        for i, it in enumerate(items):
            on = i == active
            b = self.button(sb, 12, yy + i * 46, w - 24, 38, "   " + it, self.p["accent"] if on else self.p["panel"],
                            "#FFFFFF" if on else self.p["muted"], 10, "Show message", it + " page", f"Nav{i+1}", alpha=0 if on else 1)
            b.props["TextXAlignment"] = "Left"
        return sb

    def card(self, parent, x, y, w, h, name="Card", r=16):
        return self.box(parent, x, y, w, h, self.p["card"], r, name, stroke=self.p["line"])

    def thumb(self, parent, x, y, w, h, glyph="▶", name="Thumb", r=12, grad=None):
        t = self.box(parent, x, y, w, h, self.p["accent"], r, name, grad=grad or (self.p["accent"], self.p["accent2"], 135))
        self.text(t, 0, 0, w, h, glyph, int(min(w, h) * .38), "#FFFFFF", True, "Center", name + "Icon")
        return t

    def new_screen(self, name, w=None, h=None, bg=None):
        s = Node("ScreenGui", name, DisplaySize="Custom", Width=w or self.W, Height=h or self.H, BackgroundColor3=bg or self.p["bg"])
        self.proj.screens.append(s)
        return Ctx(self.proj, s, self.p)


# ===================== القوالب (Archetypes) =====================
def a_login(c, brand="Nova", tagline="Welcome back", bullets=("Fast & secure", "Sync everywhere", "Made for teams"), **k):
    p = c.p
    left = c.box(c.screen, 0, 0, 640, 720, p["accent"], name="BrandPanel", grad=(p["accent"], p["accent2"], 135))
    c.dot(left, 60, 60, 44, "#FFFFFF", brand[:1], "Logo", p["accent"])
    c.text(left, 118, 60, 400, 44, brand, 24, "#FFFFFF", True, name="BrandName")
    c.text(left, 60, 220, 520, 130, tagline, 44, "#FFFFFF", True, name="Headline")
    for i, b in enumerate(bullets):
        c.dot(left, 60, 400 + i * 54, 26, "#FFFFFF", "✓", f"Check{i+1}", p["accent"], 14)
        c.text(left, 100, 400 + i * 54, 440, 26, b, 18, "#FFFFFF", name=f"Feature{i+1}")
    c.text(left, 60, 650, 500, 24, "© 2026 " + brand + " • Privacy • Terms", 12, "#FFFFFFB0", name="Legal")
    c.text(c.screen, 760, 120, 420, 44, "Sign in", 34, bold=True, name="FormTitle")
    c.text(c.screen, 760, 168, 420, 24, "Enter your details to continue", 15, p["muted"], name="FormSub")
    c.inp(c.screen, 760, 220, 420, 52, "Email address", "EmailInput")
    c.inp(c.screen, 760, 288, 420, 52, "Password", "PasswordInput")
    c.toggle(c.screen, 760, 356, 200, 30, "Remember me", True, "RememberMe")
    c.button(c.screen, 1000, 356, 180, 30, "Forgot password?", p["bg"], p["accent"], 6, name="ForgotLink", alpha=1)
    c.button(c.screen, 760, 410, 420, 54, "Sign In", name="SignIn", action="None", value="", grad=(p["accent"], p["accent2"], 0), size=16)
    c.line(c.screen, 760, 500, 420, "OrLine")
    c.text(c.screen, 910, 488, 120, 24, "or continue with", 12, p["muted"], align="Center", name="OrText").props.update(BackgroundTransparency=0, BackgroundColor3=p["bg"])
    for i, nm in enumerate(("Google", "Apple")):
        c.button(c.screen, 760 + i * 214, 530, 206, 48, nm, p["card"], p["fg"], 10, name=nm + "Btn", stroke=p["line"])
    c.text(c.screen, 760, 610, 420, 24, "New here?  Create an account", 14, p["muted"], align="Center", name="CreateAccount")
    c.add(c.screen, "LocalScript", "LoginLogic", 0, 0, 10, 10, Source=r'''// تسجيل دخول يعمل: تحقق من الإيميل والباسورد + تذكّر الإيميل
const email = gui.find("EmailInput"), pw = gui.find("PasswordInput"), remember = gui.find("RememberMe");
email.Text = gui.load("email", "");
function login() {
  const e = email.Text.trim();
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(e)) return gui.alert("Enter a valid email address");
  if (pw.Text.length < 6) return gui.alert("Password must be at least 6 characters");
  gui.save("email", remember.Checked ? e : "");
  gui.find("HomeTitle").Text = "Welcome, " + e.split("@")[0] + " 🎉";
  pw.Text = ""; gui.goto("Home");
}
gui.find("SignIn").onClick(login); pw.onEnter(login);
''')
    h = c.new_screen("Home")
    h.topbar(brand, "Signed in")
    h.text(h.screen, 60, 120, 700, 60, "You're in 🎉", 44, bold=True, name="HomeTitle")
    h.button(h.screen, 60, 220, 220, 52, "Sign out", p["card"], p["fg"], 12, "Go to screen", "MainScreen", "SignOut", stroke=p["line"])


def a_dashboard(c, title="Analytics", nav=("Overview", "Reports", "Customers", "Revenue", "Settings"),
                kpis=(("Revenue", "$48.2k", "+12.4%"), ("Users", "8,430", "+5.1%"), ("Orders", "1,284", "+8.9%"), ("Churn", "2.1%", "-0.4%")), **k):
    p = c.p
    c.sidebar(nav, 230, 0, 0, title)
    c.text(c.screen, 262, 22, 500, 40, "Good morning, Sam", 26, bold=True, name="Greeting")
    c.inp(c.screen, 880, 22, 250, 40, "Search…", "Search")
    c.dot(c.screen, 1150, 22, 40, p["accent2"], "S", "UserAvatar")
    for i, (a, b, d) in enumerate(kpis):
        x = 262 + i * 247
        cd = c.card(c.screen, x, 90, 231, 118, f"Kpi{i+1}")
        c.text(cd, 18, 14, 190, 22, a, 13, p["muted"], name="KpiLabel")
        c.text(cd, 18, 38, 190, 44, b, 32, bold=True, name="KpiValue")
        c.text(cd, 18, 84, 190, 22, d, 13, p["accent"] if not d.startswith("-") else "#F87171", True, name="KpiDelta")
    ch = c.card(c.screen, 262, 228, 620, 460, "ChartCard")
    c.text(ch, 22, 16, 400, 28, "Revenue overview", 17, bold=True, name="ChartTitle")
    vals = (46, 62, 38, 80, 58, 90, 72, 100, 66, 84, 54, 96)
    for i, v in enumerate(vals):
        hh = v * 3.2
        c.box(ch, 30 + i * 48, 420 - hh, 30, hh, p["accent"] if i % 3 else p["accent2"], 7, f"Bar{i+1}")
    c.line(ch, 22, 424, 576, "Axis")
    lc = c.card(c.screen, 900, 228, 292, 460, "ActivityCard")
    c.text(lc, 20, 16, 240, 28, "Recent activity", 17, bold=True, name="ActTitle")
    for i, (n, t) in enumerate((("New order #1284", "2 min ago"), ("Payment received", "14 min ago"), ("User signed up", "1 h ago"), ("Report ready", "3 h ago"), ("Refund issued", "5 h ago"))):
        c.dot(lc, 20, 68 + i * 74, 36, (p["accent"], p["accent2"])[i % 2], n[0], "ActDot")
        c.text(lc, 68, 66 + i * 74, 210, 22, n, 14, bold=True, name="ActName")
        c.text(lc, 68, 90 + i * 74, 210, 20, t, 12, p["muted"], name="ActTime")


def a_downloader(c, title="Download Manager", **k):
    p = c.p
    c.topbar(title, "Demo UI • connect your own download logic")
    c.sidebar(("All downloads", "Active", "Completed", "Scheduled", "Settings"), 230, 0, 64)
    c.inp(c.screen, 262, 90, 640, 52, "Paste a link to download…", "UrlInput")
    c.button(c.screen, 914, 90, 130, 52, "Paste", p["card"], p["fg"], 10, name="PasteBtn", stroke=p["line"])
    c.button(c.screen, 1056, 90, 150, 52, "⬇  Download", name="DownloadBtn", grad=(p["accent"], p["accent2"], 0))
    for i, ch in enumerate(("Auto-detect source", "Direct link", "Video page", "Cloud storage", "Torrent file")):
        c.button(c.screen, 262 + i * 176, 156, 166, 34, ch, p["accent"] if i == 0 else p["card"], "#FFFFFF" if i == 0 else p["muted"], 17, name=f"Chip{i+1}")
    files = (("project-assets.zip", "412 MB", 78, "3.2 MB/s • 1 min left"), ("tutorial-episode-04.mp4", "1.2 GB", 41, "5.8 MB/s • 3 min left"),
             ("album-collection.rar", "286 MB", 100, "Completed"), ("setup-installer.exe", "96 MB", 12, "Queued"), ("documents-backup.7z", "730 MB", 64, "2.1 MB/s • 4 min left"))
    for i, (nm, sz, pr, st) in enumerate(files):
        y = 212 + i * 94
        cd = c.card(c.screen, 262, y, 944, 82, f"Task{i+1}", 14)
        c.thumb(cd, 16, 16, 50, 50, "⬇", "FileIcon", 12)
        c.text(cd, 82, 12, 420, 24, nm, 15, bold=True, name="FileName")
        c.text(cd, 82, 38, 420, 20, f"{sz} • {st}", 12, p["muted"], name="FileInfo")
        c.bar(cd, 82, 62, 520, 8, pr, p["accent"] if pr < 100 else "#22C55E", "Progress")
        c.text(cd, 620, 24, 70, 30, f"{pr}%", 18, bold=True, align="Center", name="Percent")
        for j, g in enumerate(("⏸", "⏹", "⋯")):
            c.button(cd, 720 + j * 70, 20, 60, 40, g, p["bg"], p["fg"], 10, name="Ctl", stroke=p["line"])
    c.text(c.screen, 262, 690, 944, 20, "3 active • 1 queued • 1 completed", 12, p["muted"], name="Summary")


def a_chat(c, title="Messenger", contacts=(("Alex Morgan", "See you soon!", "2m", 2), ("Design Team", "Mia: new mockups are up", "12m", 0), ("Sara", "Thanks 🙏", "1h", 0), ("Omar", "Call me later", "3h", 1), ("Lina", "Sent a photo", "Yesterday", 0), ("Project Chat", "Meeting at 5", "Mon", 0)), **k):
    p = c.p
    sb = c.box(c.screen, 0, 0, 330, 720, p["panel"], name="ChatList")
    c.text(sb, 20, 16, 200, 36, title, 24, bold=True, name="ChatsTitle")
    c.inp(sb, 20, 62, 290, 40, "Search chats", "SearchChats", 20)
    for i, (n, m, t, u) in enumerate(contacts):
        y = 120 + i * 76
        row = c.box(sb, 8, y, 314, 68, p["card"] if i == 0 else p["panel"], 12, f"Contact{i+1}")
        c.dot(row, 12, 12, 44, (p["accent"], p["accent2"], "#F59E0B", "#10B981")[i % 4], n[0], "ContactAvatar")
        c.text(row, 66, 10, 170, 22, n, 15, bold=True, name="ContactName")
        c.text(row, 66, 34, 200, 22, m, 12, p["muted"], name="LastMsg")
        c.text(row, 240, 10, 62, 20, t, 11, p["muted"], align="Right", name="MsgTime")
        if u: c.dot(row, 268, 34, 22, p["accent"], str(u), "Unread", size=11)
    head = c.box(c.screen, 330, 0, 640, 68, p["panel"], name="ChatHeader")
    c.dot(head, 20, 12, 44, p["accent"], "A", "HeaderAvatar")
    c.text(head, 76, 12, 300, 24, contacts[0][0], 16, bold=True, name="HeaderName")
    c.text(head, 76, 36, 300, 20, "online", 12, "#22C55E", name="HeaderStatus")
    msgs = (("Hey! Are we still on for today?", 0), ("Yes, 5 pm works great.", 1), ("Perfect, I'll bring the files.", 0), ("Awesome — see you soon!", 1), ("See you soon!", 0))
    for i, (t, mine) in enumerate(msgs):
        w = max(180, min(420, 9 * len(t) + 40))
        x = 330 + (640 - w - 28 if mine else 28)
        b = c.box(c.screen, x, 96 + i * 82, w, 52, p["accent"] if mine else p["card"], 18, "Bubble")
        c.text(b, 14, 0, w - 28, 52, t, 14, "#FFFFFF" if mine else p["fg"], name="BubbleText")
    c.inp(c.screen, 350, 640, 500, 50, "Type a message…", "MessageInput", 25)
    c.button(c.screen, 864, 640, 90, 50, "Send", r=25, name="SendBtn", grad=(p["accent"], p["accent2"], 0))
    info = c.box(c.screen, 970, 0, 310, 720, p["panel"], name="InfoPanel")
    c.dot(info, 105, 50, 100, p["accent2"], "A", "InfoAvatar")
    c.text(info, 20, 164, 270, 30, contacts[0][0], 20, bold=True, align="Center", name="InfoName")
    c.text(info, 20, 196, 270, 22, "Product Designer", 13, p["muted"], align="Center", name="InfoRole")
    for i, (a, b) in enumerate((("Photos", "128"), ("Files", "42"), ("Links", "17"))):
        c.text(info, 20 + i * 90, 250, 90, 30, b, 22, bold=True, align="Center", name="StatNum")
        c.text(info, 20 + i * 90, 280, 90, 20, a, 11, p["muted"], align="Center", name="StatLabel")
    c.toggle(info, 24, 340, 260, 32, "Mute notifications", False, "MuteToggle")
    c.toggle(info, 24, 380, 260, 32, "Pin conversation", True, "PinToggle")
    for i in range(6):
        c.thumb(info, 20 + (i % 3) * 94, 450 + (i // 3) * 94, 86, 86, "▣", "Shared", 10, (p["accent"], p["accent2"], 45 + i * 30))


def a_music(c, title="Midnight Drive", artist="Neon Waves", **k):
    p = c.p
    c.text(c.screen, 24, 24, 342, 24, "NOW PLAYING", 12, p["muted"], align="Center", name="Heading")
    c.thumb(c.screen, 45, 70, 300, 300, "♪", "AlbumArt", 28)
    c.text(c.screen, 24, 396, 342, 36, title, 26, bold=True, align="Center", name="SongTitle")
    c.text(c.screen, 24, 434, 342, 24, artist, 15, p["muted"], align="Center", name="Artist")
    c.slider(c.screen, 30, 480, 330, 38, "SeekBar")
    c.text(c.screen, 30, 512, 80, 20, "1:24", 12, p["muted"], name="Elapsed")
    c.text(c.screen, 280, 512, 80, 20, "3:42", 12, p["muted"], align="Right", name="Total")
    for i, (g, d, a) in enumerate((("⏮", 52, 0), ("⏯", 76, 1), ("⏭", 52, 0))):
        x = [58, 157, 280][i]
        c.button(c.screen, x, 556 + (76 - d) // 2, d, d, g, p["accent"] if a else p["card"], "#FFFFFF" if a else p["fg"], d // 2, name="Ctl", size=22, grad=(p["accent"], p["accent2"], 135) if a else None)
    c.text(c.screen, 24, 660, 200, 24, "Up next", 16, bold=True, name="UpNext")
    for i, (t, a) in enumerate((("Afterglow", "Neon Waves"), ("City Lights", "Kora"))):
        r = c.card(c.screen, 24, 694 + i * 68, 342, 60, "Track", 14)
        c.thumb(r, 10, 8, 44, 44, "♪", "TrackArt", 10)
        c.text(r, 66, 8, 200, 22, t, 14, bold=True, name="TrackName")
        c.text(r, 66, 30, 200, 20, a, 12, p["muted"], name="TrackArtist")


def a_settings(c, title="Settings", **k):
    p = c.p
    c.topbar(title, "Preferences")
    c.sidebar(("General", "Appearance", "Notifications", "Privacy", "Account", "About"), 240, 0, 64)
    c.text(c.screen, 280, 88, 500, 40, "General", 30, bold=True, name="PageTitle")
    rows = (("Dark mode", "Use a dark theme across the app", "t", True), ("Notifications", "Get alerts for new activity", "t", True),
            ("Auto-update", "Install updates automatically", "t", False), ("Sound effects", "Play sounds for actions", "t", True),
            ("Volume", "Master volume", "s", 70), ("Language", "English", "d", None))
    for i, (a, b, k_, v) in enumerate(rows):
        y = 150 + i * 84
        cd = c.card(c.screen, 280, y, 940, 70, f"Row{i+1}", 14)
        c.text(cd, 22, 12, 500, 24, a, 16, bold=True, name="RowTitle")
        c.text(cd, 22, 38, 500, 20, b, 12, p["muted"], name="RowDesc")
        if k_ == "t": c.toggle(cd, 820, 18, 100, 34, "", v, "RowSwitch")
        elif k_ == "s": c.slider(cd, 640, 20, 270, v, "RowSlider")
        else: c.add(cd, "Dropdown", "LanguageDrop", 700, 14, 220, 42, Text="English, العربية, Français, Español", TextColor3=p["fg"], BackgroundColor3=p["bg"], BackgroundTransparency=0).add(Node("UICorner", "UICorner", CornerRadius=10))
    c.button(c.screen, 1050, 660, 170, 46, "Save changes", name="SaveBtn", value="Settings saved (demo)")
    c.button(c.screen, 870, 660, 170, 46, "Reset", p["card"], p["fg"], name="ResetBtn", stroke=p["line"])


def a_profile(c, name="Jordan Lee", handle="@jordan", **k):
    p = c.p
    c.box(c.screen, 0, 0, 1280, 230, p["accent"], name="Cover", grad=(p["accent"], p["accent2"], 20))
    c.dot(c.screen, 60, 150, 140, p["panel"], "", "AvatarRing")
    c.dot(c.screen, 68, 158, 124, p["accent2"], name[0], "Avatar", size=52)
    c.text(c.screen, 224, 250, 500, 40, name, 30, bold=True, name="ProfileName")
    c.text(c.screen, 224, 290, 400, 24, handle + " • Designer & maker", 14, p["muted"], name="Handle")
    c.button(c.screen, 1000, 256, 120, 44, "Follow", name="FollowBtn")
    c.button(c.screen, 1132, 256, 100, 44, "Message", p["card"], p["fg"], name="MsgBtn", stroke=p["line"])
    for i, (a, b) in enumerate((("Posts", "248"), ("Followers", "12.4k"), ("Following", "318"))):
        cd = c.card(c.screen, 60 + i * 212, 340, 196, 84, "Stat", 14)
        c.text(cd, 0, 10, 196, 38, b, 28, bold=True, align="Center", name="StatNum")
        c.text(cd, 0, 52, 196, 22, a, 13, p["muted"], align="Center", name="StatLabel")
    for i, t in enumerate(("Posts", "Media", "Likes", "About")):
        c.button(c.screen, 60 + i * 120, 446, 110, 38, t, p["accent"] if i == 0 else p["bg"], "#FFFFFF" if i == 0 else p["muted"], 19, name=f"Tab{i+1}", alpha=0 if i == 0 else 1)
    for i in range(6):
        x, y = 60 + (i % 3) * 400, 506 + (i // 3) * 104
        cd = c.card(c.screen, x, y, 384, 92, f"Post{i+1}", 14)
        c.thumb(cd, 12, 12, 68, 68, "▣", "PostThumb", 10, (p["accent"], p["accent2"], 30 * i))
        c.text(cd, 94, 12, 280, 24, f"Project update #{i+1}", 15, bold=True, name="PostTitle")
        c.text(cd, 94, 38, 280, 44, "A short description of this post goes here.", 12, p["muted"], name="PostBody")


def a_store(c, title="Market", **k):
    p = c.p
    bar = c.topbar(title, "")
    c.inp(bar, 250, 12, 520, 40, "Search products…", "Search", 20)
    c.button(bar, 1070, 12, 90, 40, "Cart (2)", p["card"], p["fg"], 20, name="CartBtn", stroke=p["line"])
    c.dot(bar, 1180, 12, 40, p["accent2"], "U", "Account")
    ban = c.box(c.screen, 40, 88, 1200, 150, p["accent"], 22, "PromoBanner", grad=(p["accent"], p["accent2"], 0))
    c.text(ban, 40, 22, 700, 56, "Autumn sale — up to 40% off", 36, "#FFFFFF", True, name="PromoTitle")
    c.text(ban, 40, 84, 600, 28, "Free shipping on orders over $50", 16, "#FFFFFFD0", name="PromoSub")
    c.button(ban, 980, 52, 170, 46, "Shop now", "#FFFFFF", p["accent"], 23, name="ShopBtn")
    for i, ch in enumerate(("All", "Electronics", "Fashion", "Home", "Sports", "Beauty")):
        c.button(c.screen, 40 + i * 118, 256, 108, 34, ch, p["accent"] if i == 0 else p["card"], "#FFFFFF" if i == 0 else p["muted"], 17, name=f"Cat{i+1}")
    prods = (("Wireless Headphones", "$89"), ("Smart Watch", "$149"), ("Backpack", "$59"), ("Desk Lamp", "$34"), ("Sneakers", "$79"), ("Camera", "$399"), ("Speaker", "$64"), ("Notebook", "$12"))
    for i, (n, pr) in enumerate(prods):
        x, y = 40 + (i % 4) * 304, 306 + (i // 4) * 200
        cd = c.card(c.screen, x, y, 288, 186, f"Product{i+1}", 16)
        c.thumb(cd, 12, 12, 100, 100, "◈", "ProductImg", 14, (p["accent"], p["accent2"], 40 * i))
        c.text(cd, 126, 14, 150, 44, n, 15, bold=True, name="ProductName")
        c.text(cd, 126, 62, 150, 26, pr, 20, p["accent"], True, name="Price")
        c.text(cd, 126, 90, 150, 20, "★★★★☆  4.5", 12, p["muted"], name="Rating")
        c.button(cd, 12, 128, 264, 44, "Add to cart", name="AddBtn", r=12, value=n + " added to cart")


def a_calculator(c, title="Calculator", **k):
    p = c.p
    c.text(c.screen, 20, 16, 340, 24, title, 13, p["muted"], name="Title")
    disp = c.box(c.screen, 20, 46, 340, 130, p["panel"], 20, "DisplayCard")
    c.text(disp, 14, 12, 312, 26, "", 14, p["muted"], align="Right", name="History")
    c.text(disp, 14, 44, 312, 70, "0", 52, bold=True, align="Right", name="Display")
    keys = (("C", "AC"), ("⌫", "Back"), ("%", "Pct"), ("÷", "Div"), ("7", "7"), ("8", "8"), ("9", "9"), ("×", "Mul"), ("4", "4"), ("5", "5"), ("6", "6"), ("−", "Sub"),
            ("1", "1"), ("2", "2"), ("3", "3"), ("+", "Add"), ("0", "0"), (".", "Dot"), ("=", "Eq"))
    pos = []
    for i, (g, nm) in enumerate(keys):
        col, row = i % 4, i // 4
        if i == 16: col, row, w = 0, 4, 160
        elif i > 16: col, row, w = i - 16 + 1, 4, 76
        else: w = 76
        op = g in "÷×−+="
        c.button(c.screen, 20 + col * 88, 196 + row * 88, w, 76, g, p["accent"] if op else (p["panel"] if g not in ("C", "⌫", "%") else p["card"]),
                 "#FFFFFF" if op else p["fg"], 22, action="None", name="Key_" + nm, size=26 if not op else 30)
    c.add(c.screen, "LocalScript", "CalcLogic", 0, 0, 10, 10, Language="JavaScript", Source=r'''// آلة حاسبة تعمل فعلاً داخل التطبيق المصدّر
let expr = "";
const disp = gui.find("Display"), hist = gui.find("History");
const show = () => { disp.Text = expr || "0"; };
const map = {"0":"0","1":"1","2":"2","3":"3","4":"4","5":"5","6":"6","7":"7","8":"8","9":"9",Dot:".",Add:"+",Sub:"-",Mul:"*",Div:"/",Pct:"/100"};
Object.keys(map).forEach(k => { const b = gui.find("Key_" + k); if (b) b.onClick(() => { expr += map[k]; show(); }); });
gui.find("Key_AC").onClick(() => { expr = ""; hist.Text = ""; show(); });
gui.find("Key_Back").onClick(() => { expr = expr.slice(0, -1); show(); });
gui.find("Key_Eq").onClick(() => {
  if (!/^[0-9+\-*/.() ]+$/.test(expr)) return;
  try { const r = Function('"use strict"; return (' + expr + ')')(); hist.Text = expr; expr = String(Math.round(r * 1e10) / 1e10); show(); }
  catch (e) { disp.Text = "Error"; expr = ""; }
});''')


def a_notes(c, title="Notes", **k):
    p = c.p
    c.sidebar(("All notes", "Favorites", "Work", "Personal", "Archive"), 230, 0, 0, title)
    lst = c.box(c.screen, 230, 0, 330, 720, p["panel"], name="NoteList")
    c.line(c.screen, 230, 0, 1, "ListEdge")
    c.text(lst, 20, 16, 200, 34, "All notes", 22, bold=True, name="ListTitle")
    c.button(lst, 240, 16, 70, 34, "＋ New", r=17, name="NewNote")
    for i, (t, s_) in enumerate((("Meeting notes", "Discuss the roadmap and…"), ("Shopping list", "Milk, eggs, coffee, bread…"), ("Ideas", "App concept: a habit tracker…"), ("Travel plan", "Flight at 9:40, hotel check-in…"), ("Recipes", "Pasta with garlic and…"))):
        r = c.box(lst, 10, 70 + i * 92, 310, 82, p["card"] if i == 0 else p["panel"], 14, f"NoteItem{i+1}")
        c.text(r, 14, 10, 280, 24, t, 15, bold=True, name="NoteTitle")
        c.text(r, 14, 36, 280, 36, s_, 12, p["muted"], name="NotePreview")
    c.text(c.screen, 600, 30, 600, 24, "Edited today • 10:42", 12, p["muted"], name="Edited")
    c.inp(c.screen, 600, 64, 640, 56, "Untitled note", "TitleInput", 12).props["TextSize"] = 24
    ed = c.card(c.screen, 600, 140, 640, 480, "Editor", 16)
    c.text(ed, 24, 20, 592, 420, "Start writing here…\n\n• Capture ideas quickly\n• Organize with folders\n• Everything is editable in Properties", 17, p["muted"], name="EditorText")
    c.button(c.screen, 1060, 640, 180, 48, "Save note", name="SaveNote", value="Saved (demo)")


def a_files(c, title="Files", **k):
    p = c.p
    c.topbar(title, "")
    c.sidebar(("My files", "Recent", "Shared", "Starred", "Trash"), 230, 0, 64)
    c.inp(c.screen, 262, 84, 640, 44, "Search files…", "Search", 22)
    c.button(c.screen, 1060, 84, 140, 44, "＋ Upload", r=22, name="UploadBtn")
    c.text(c.screen, 262, 144, 600, 24, "Home  ›  Documents  ›  Projects", 13, p["muted"], name="Breadcrumb")
    items = (("Design", "folder", "24 items"), ("Reports", "folder", "12 items"), ("Photos", "folder", "380 items"), ("Archive", "folder", "5 items"),
             ("brief.pdf", "file", "2.4 MB"), ("budget.xlsx", "file", "880 KB"), ("logo.png", "file", "1.1 MB"), ("notes.txt", "file", "4 KB"),
             ("video.mp4", "file", "128 MB"), ("deck.pptx", "file", "9.6 MB"), ("data.csv", "file", "312 KB"), ("backup.zip", "file", "420 MB"))
    for i, (n, kind, meta) in enumerate(items):
        x, y = 262 + (i % 4) * 238, 182 + (i // 4) * 168
        cd = c.card(c.screen, x, y, 222, 152, f"Item{i+1}", 16)
        c.thumb(cd, 70, 18, 82, 70, "▣" if kind == "folder" else "≡", "ItemIcon", 14, (p["accent"], p["accent2"], 60) if kind == "folder" else (p["card"], p["line"], 90))
        c.text(cd, 10, 96, 202, 24, n, 14, bold=True, align="Center", name="ItemName")
        c.text(cd, 10, 120, 202, 20, meta, 12, p["muted"], align="Center", name="ItemMeta")
    c.bar(c.screen, 262, 692, 400, 8, 62, p["accent"], "Storage")
    c.text(c.screen, 676, 684, 300, 24, "62% of 100 GB used", 12, p["muted"], name="StorageText")


def a_kanban(c, title="Project Board", cols=("To do", "In progress", "Review", "Done"), **k):
    p = c.p
    c.topbar(title, "Sprint 14 • 9 days left")
    c.button(c.screen, 1100, 12, 150, 40, "＋ Add task", r=20, name="AddTask")
    for ci, cn in enumerate(cols):
        x = 24 + ci * 308
        col = c.box(c.screen, x, 84, 292, 616, p["panel"], 18, f"Column{ci+1}")
        c.text(col, 18, 14, 200, 28, cn, 16, bold=True, name="ColTitle")
        c.dot(col, 244, 16, 28, p["card"], str(3 + ci), "Count", p["muted"], 12)
        for i in range(3 - (ci == 3)):
            t = c.card(col, 12, 56 + i * 130, 268, 118, "TaskCard", 14)
            c.box(t, 14, 14, 44, 6, (p["accent"], p["accent2"], "#F59E0B", "#22C55E")[(ci + i) % 4], 3, "Tag")
            c.text(t, 14, 28, 240, 46, ("Design onboarding flow", "Fix login bug", "Write release notes", "Update icons", "Plan sprint demo", "Review PR #42")[(ci * 2 + i) % 6], 14, bold=True, name="TaskTitle")
            c.dot(t, 14, 78, 28, (p["accent"], p["accent2"])[i % 2], "AB"[i % 2], "Assignee", size=11)
            c.text(t, 170, 80, 84, 22, "Oct " + str(20 + i), 12, p["muted"], align="Right", name="Due")


def a_hub(c, title="Game Hub", **k):
    p = c.p
    rail = c.box(c.screen, 0, 0, 84, 720, p["panel"], name="IconRail")
    c.dot(rail, 18, 18, 48, p["accent"], title[0], "Logo")
    for i, g in enumerate(("⌂", "▶", "★", "⇩", "⚙")):
        c.button(rail, 14, 100 + i * 64, 56, 52, g, p["card"] if i == 0 else p["panel"], p["fg"], 14, name="RailBtn", size=20)
    c.inp(c.screen, 112, 20, 520, 44, "Search experiences…", "Search", 22)
    c.dot(c.screen, 1196, 20, 44, p["accent2"], "P", "Profile")
    ban = c.box(c.screen, 112, 84, 1128, 250, p["accent"], 26, "Featured", grad=(p["accent"], p["accent2"], 20))
    c.text(ban, 44, 40, 620, 60, "Featured: Skyline Racers", 40, "#FFFFFF", True, name="FeatTitle")
    c.text(ban, 44, 108, 560, 56, "Jump back into your favourite experiences, discover new ones and keep your library organised.", 16, "#FFFFFFD0", name="FeatSub")
    c.button(ban, 44, 182, 160, 48, "▶  Play", "#FFFFFF", p["accent"], 24, name="PlayBtn")
    c.button(ban, 218, 182, 140, 48, "Details", "#FFFFFF", "#FFFFFF", 24, name="DetailsBtn", alpha=.8, stroke="#FFFFFF")
    c.text(c.screen, 112, 352, 400, 30, "Continue playing", 20, bold=True, name="RowTitle")
    for i, (n, pl) in enumerate((("Skyline Racers", "12.4k online"), ("Block Builders", "8.1k online"), ("Space Colony", "5.7k online"), ("Dungeon Quest", "21k online"), ("Pixel Farm", "3.3k online"))):
        x = 112 + i * 228
        cd = c.card(c.screen, x, 392, 212, 250, f"GameCard{i+1}", 18)
        c.thumb(cd, 10, 10, 192, 128, "▶", "Cover", 14, (p["accent"], p["accent2"], 40 + i * 35))
        c.text(cd, 12, 146, 188, 26, n, 15, bold=True, name="GameName")
        c.text(cd, 12, 170, 188, 20, pl, 12, p["muted"], name="Online")
        c.button(cd, 12, 198, 188, 38, "Play", r=10, name="CardPlay")
    c.box(c.screen, 112, 668, 1128, 36, p["panel"], 10, "StatusBar")
    c.text(c.screen, 128, 672, 400, 28, "● Connected  •  v1.0  •  UI concept only", 12, p["muted"], name="StatusText")


def a_script_lib(c, title="Script Library", **k):
    p = c.p
    bar = c.topbar(title, "Workspace • UI mockup (no code is executed)")
    for i, (g, t) in enumerate((("▶", "Run"), ("▣", "Save"), ("✕", "Clear"), ("⌕", "Find"))):
        c.button(c.screen, 24 + i * 110, 80, 100, 38, g + "  " + t, p["accent"] if i == 0 else p["card"], "#FFFFFF" if i == 0 else p["fg"], 10, name=t + "Btn", value=t + " — demo UI only", stroke=None if i == 0 else p["line"])
    lib = c.box(c.screen, 24, 132, 270, 566, p["panel"], 16, "SnippetList", stroke=p["line"])
    c.text(lib, 16, 12, 200, 26, "Saved snippets", 15, bold=True, name="LibTitle")
    c.inp(lib, 12, 46, 246, 36, "Search…", "SnippetSearch", 18)
    for i, n in enumerate(("hello_world.js", "utils/format.js", "ui_helpers.js", "timer_demo.js", "notes.md", "scratch.js")):
        r = c.box(lib, 10, 94 + i * 56, 250, 48, p["card"] if i == 0 else p["panel"], 10, f"Snip{i+1}")
        c.text(r, 14, 0, 220, 48, "≡  " + n, 13, p["fg"] if i == 0 else p["muted"], name="SnipName")
    ed = c.box(c.screen, 308, 132, 948, 380, "#0A0D14", 16, "Editor", stroke=p["line"])
    code = ("1   // Welcome to Script Library\n2   function greet(name) {\n3     return `Hello, ${name}!`;\n4   }\n5   \n6   const items = [\"alpha\", \"beta\", \"gamma\"];\n7   items.forEach(i => console.log(greet(i)));\n8   ")
    c.text(ed, 20, 16, 900, 340, code, 15, "#C3E88D", name="CodeText")
    con = c.box(c.screen, 308, 526, 948, 172, "#0A0D14", 16, "Console", stroke=p["line"])
    c.text(con, 16, 10, 300, 22, "CONSOLE", 11, p["muted"], True, name="ConsoleTitle")
    c.text(con, 16, 36, 900, 120, "› Ready.\n› Connect your own runtime to execute scripts.\n› (This template is only a visual interface.)", 13, p["muted"], name="ConsoleText")


def a_wallet(c, title="Wallet", **k):
    p = c.p
    c.text(c.screen, 24, 30, 250, 30, "Hi, Sam 👋", 20, bold=True, name="Hello")
    c.dot(c.screen, 326, 24, 40, p["accent2"], "S", "Avatar")
    cd = c.box(c.screen, 24, 84, 342, 190, p["accent"], 26, "BalanceCard", grad=(p["accent"], p["accent2"], 120))
    c.text(cd, 24, 22, 250, 22, "Total balance", 13, "#FFFFFFC0", name="BalLabel")
    c.text(cd, 24, 48, 300, 56, "$12,480.50", 40, "#FFFFFF", True, name="Balance")
    c.text(cd, 24, 150, 300, 22, "•••• •••• •••• 4821", 14, "#FFFFFFC0", name="CardNum")
    for i, (g, t) in enumerate((("↑", "Send"), ("↓", "Request"), ("＋", "Top up"), ("⋯", "More"))):
        x = 24 + i * 88
        c.button(c.screen, x + 6, 298, 64, 64, g, p["card"], p["accent"], 20, name="Action", size=24, stroke=p["line"])
        c.text(c.screen, x, 368, 76, 20, t, 12, p["muted"], align="Center", name="ActionLabel")
    c.text(c.screen, 24, 414, 250, 28, "Transactions", 18, bold=True, name="TxTitle")
    for i, (n, d, a) in enumerate((("Coffee House", "Today, 09:12", "-$4.80"), ("Salary", "Yesterday", "+$3,200"), ("Netflix", "Mon", "-$12.99"), ("Grocery Mart", "Sun", "-$64.20"), ("Freelance", "Sat", "+$540"))):
        r = c.card(c.screen, 24, 454 + i * 72, 342, 62, "Tx", 14)
        c.dot(r, 12, 11, 40, (p["accent"], p["accent2"])[i % 2], n[0], "TxIcon")
        c.text(r, 64, 10, 170, 22, n, 14, bold=True, name="TxName")
        c.text(r, 64, 33, 170, 20, d, 12, p["muted"], name="TxDate")
        c.text(r, 230, 0, 100, 62, a, 15, "#22C55E" if a[0] == "+" else p["fg"], True, "Right", "TxAmount")


def a_food(c, title="Foodie", **k):
    p = c.p
    c.text(c.screen, 24, 28, 300, 22, "Deliver to  ▾", 12, p["muted"], name="DeliverTo")
    c.text(c.screen, 24, 50, 320, 30, "Home • 12 Palm Street", 17, bold=True, name="Address")
    c.inp(c.screen, 24, 100, 342, 48, "Search restaurants or dishes", "Search", 24)
    for i, ch in enumerate(("🍔 Burgers", "🍕 Pizza", "🍣 Sushi", "🥗 Salads")):
        c.button(c.screen, 24 + i * 88, 164, 82, 36, ch.split(" ")[1], p["accent"] if i == 0 else p["card"], "#FFFFFF" if i == 0 else p["muted"], 18, name=f"Cuisine{i+1}", size=12)
    for i, (n, t, r_) in enumerate((("Burger Barn", "Burgers • 20-30 min", "4.8"), ("Pizza Palace", "Italian • 25-35 min", "4.6"), ("Sushi Go", "Japanese • 30-40 min", "4.9"))):
        cd = c.card(c.screen, 24, 220 + i * 150, 342, 138, "Restaurant", 18)
        c.thumb(cd, 10, 10, 118, 118, "◉", "Photo", 14, (p["accent"], p["accent2"], 50 * i))
        c.text(cd, 142, 14, 190, 26, n, 16, bold=True, name="RestName")
        c.text(cd, 142, 42, 190, 20, t, 12, p["muted"], name="RestInfo")
        c.text(cd, 142, 68, 190, 22, "★ " + r_ + "  •  Free delivery", 12, p["accent"], True, name="RestRating")
        c.button(cd, 142, 94, 190, 34, "View menu", r=17, name="MenuBtn", size=12)
    nav = c.box(c.screen, 0, 780, 390, 64, p["panel"], name="BottomNav")
    for i, g in enumerate(("⌂", "⌕", "🛒", "☺")):
        c.button(nav, 20 + i * 88, 8, 70, 48, g, p["panel"], p["accent"] if i == 0 else p["muted"], 12, name="NavBtn", alpha=1, size=22)


def a_weather(c, city="Dubai", **k):
    p = c.p
    c.box(c.screen, 0, 0, 390, 844, p["bg"], name="Sky", grad=(p["accent"], p["accent2"], 160))
    c.text(c.screen, 24, 46, 342, 34, city, 26, "#FFFFFF", True, "Center", "City")
    c.text(c.screen, 24, 82, 342, 22, "Friday, 23 October", 13, "#FFFFFFC0", align="Center", name="Date")
    c.text(c.screen, 24, 150, 342, 130, "34°", 110, "#FFFFFF", True, "Center", "Temp")
    c.text(c.screen, 24, 290, 342, 28, "Mostly sunny", 20, "#FFFFFF", False, "Center", "Condition")
    c.text(c.screen, 24, 322, 342, 22, "H: 37°   L: 26°", 14, "#FFFFFFC0", align="Center", name="HighLow")
    hr = c.box(c.screen, 20, 380, 350, 130, "#FFFFFF", 22, "Hourly", alpha=.82)
    for i, (t, g, d) in enumerate((("Now", "☀", "34°"), ("2 PM", "☀", "36°"), ("4 PM", "⛅", "35°"), ("6 PM", "⛅", "32°"), ("8 PM", "☾", "29°"))):
        c.text(hr, 6 + i * 68, 14, 68, 20, t, 12, "#475569", align="Center", name="Hour")
        c.text(hr, 6 + i * 68, 44, 68, 34, g, 26, "#0F172A", align="Center", name="HourIcon")
        c.text(hr, 6 + i * 68, 88, 68, 24, d, 15, "#0F172A", True, "Center", "HourTemp")
    dd = c.box(c.screen, 20, 530, 350, 280, "#FFFFFF", 22, "Daily", alpha=.82)
    for i, (d_, g, hi, lo) in enumerate((("Sat", "☀", 36, 27), ("Sun", "⛅", 35, 26), ("Mon", "☁", 33, 25), ("Tue", "☀", 37, 28), ("Wed", "☀", 38, 29))):
        c.text(dd, 20, 14 + i * 52, 80, 40, d_, 16, "#0F172A", True, name="Day")
        c.text(dd, 110, 14 + i * 52, 60, 40, g, 22, "#0F172A", align="Center", name="DayIcon")
        c.text(dd, 190, 14 + i * 52, 140, 40, f"{lo}°   —   {hi}°", 16, "#334155", align="Right", name="DayRange")


def a_ride(c, title="Rides", **k):
    p = c.p
    c.box(c.screen, 0, 0, 390, 520, p["card"], name="Map", grad=(p["card"], p["panel"], 150))
    for i in range(7): c.box(c.screen, 0, 60 + i * 70, 390, 2, p["line"], name="MapRoad")
    for i in range(5): c.box(c.screen, 40 + i * 80, 0, 2, 520, p["line"], name="MapRoad")
    c.dot(c.screen, 90, 330, 22, p["accent"], "", "Pickup"); c.dot(c.screen, 270, 160, 22, p["accent2"], "", "Dropoff")
    c.box(c.screen, 100, 250, 4, 90, p["accent"], 2, "Route")
    sheet = c.box(c.screen, 0, 470, 390, 374, p["panel"], 28, "BottomSheet")
    c.box(sheet, 165, 10, 60, 5, p["line"], 3, "Handle")
    c.inp(sheet, 20, 30, 350, 46, "Pickup: Current location", "PickupInput", 14)
    c.inp(sheet, 20, 86, 350, 46, "Where to?", "DestInput", 14)
    for i, (n, t, pr) in enumerate((("Economy", "4 min • 4 seats", "$8.40"), ("Comfort", "6 min • 4 seats", "$11.20"), ("XL", "8 min • 6 seats", "$15.90"))):
        r = c.box(sheet, 20, 146 + i * 62, 350, 54, p["accent"] if i == 0 else p["card"], 14, f"Ride{i+1}")
        c.text(r, 16, 6, 200, 22, n, 15, "#FFFFFF" if i == 0 else p["fg"], True, name="RideName")
        c.text(r, 16, 28, 200, 20, t, 12, "#FFFFFFC0" if i == 0 else p["muted"], name="RideInfo")
        c.text(r, 230, 0, 104, 54, pr, 17, "#FFFFFF" if i == 0 else p["fg"], True, "Right", "RidePrice")
    c.button(sheet, 20, 322, 350, 46, "Confirm ride", r=14, name="ConfirmBtn")


def a_streaming(c, title="StreamBox", **k):
    p = c.p
    c.topbar(title, "")
    for i, t in enumerate(("Home", "Movies", "Series", "Kids", "My List")):
        c.button(c.screen, 200 + i * 100, 16, 90, 34, t, p["accent"] if i == 0 else p["panel"], "#FFFFFF" if i == 0 else p["muted"], 17, name=f"Menu{i+1}", alpha=0 if i == 0 else 1)
    hero = c.box(c.screen, 0, 65, 1280, 330, p["accent2"], 0, "Hero", grad=(p["bg"], p["accent2"], 0))
    c.text(hero, 60, 70, 700, 70, "The Last Horizon", 56, "#FFFFFF", True, name="HeroTitle")
    c.text(hero, 60, 150, 560, 60, "A crew of explorers races to find a new home before time runs out.", 17, "#FFFFFFD0", name="HeroDesc")
    c.button(hero, 60, 234, 160, 50, "▶  Play", "#FFFFFF", p["bg"], 25, name="PlayBtn")
    c.button(hero, 234, 234, 160, 50, "＋  My list", p["card"], "#FFFFFF", 25, name="ListBtn", alpha=.7)
    for r_, rn in enumerate(("Trending now", "Continue watching")):
        c.text(c.screen, 40, 410 + r_ * 160, 400, 26, rn, 18, bold=True, name="RowTitle")
        for i in range(6):
            c.thumb(c.screen, 40 + i * 202, 442 + r_ * 160, 190, 112, "▶", "Poster", 14, (p["accent"], p["accent2"], 30 * (i + r_ * 3)))


def a_admin(c, title="Admin Console", **k):
    p = c.p
    c.topbar(title, "Users • demo data")
    c.sidebar(("Users", "Roles", "Billing", "Audit log", "System"), 220, 0, 64)
    c.inp(c.screen, 250, 86, 420, 42, "Filter users…", "Filter", 21)
    c.button(c.screen, 1060, 86, 170, 42, "＋ Add user", r=21, name="AddUser")
    tb = c.card(c.screen, 250, 148, 980, 500, "Table", 16)
    hdr = c.box(tb, 0, 0, 980, 46, p["panel"], 16, "HeaderRow")
    for x, h in ((24, "Name"), (300, "Email"), (610, "Role"), (760, "Status"), (880, "")):
        c.text(hdr, x, 0, 260, 46, h.upper(), 11, p["muted"], True, name="Col")
    names = (("Amira Khan", "amira@mail.com", "Admin", 1), ("Lucas Meyer", "lucas@mail.com", "Editor", 1), ("Noor Ali", "noor@mail.com", "Viewer", 0), ("Yuki Tanaka", "yuki@mail.com", "Editor", 1), ("Carlos Diaz", "carlos@mail.com", "Viewer", 1), ("Fatima Z.", "fatima@mail.com", "Admin", 0))
    for i, (n, e, r_, a) in enumerate(names):
        y = 56 + i * 72
        c.dot(tb, 24, y + 8, 38, (p["accent"], p["accent2"])[i % 2], n[0], "Avatar")
        c.text(tb, 74, y, 220, 54, n, 14, bold=True, name="Name")
        c.text(tb, 300, y, 300, 54, e, 13, p["muted"], name="Email")
        c.text(tb, 610, y, 130, 54, r_, 13, name="Role")
        c.box(tb, 760, y + 14, 90, 26, "#16A34A" if a else p["line"], 13, "StatusPill", alpha=.25 if a else 0)
        c.text(tb, 760, y + 14, 90, 26, "Active" if a else "Inactive", 12, "#22C55E" if a else p["muted"], True, "Center", "StatusText")
        c.button(tb, 880, y + 10, 70, 34, "Edit", p["bg"], p["fg"], 10, name="EditBtn", stroke=p["line"], size=12)
        if i < 5: c.line(tb, 20, y + 62, 940, "RowLine")
    c.text(c.screen, 250, 660, 400, 24, "Showing 1–6 of 128 users", 12, p["muted"], name="Pager")


def a_calendar(c, title="Calendar", **k):
    p = c.p
    c.topbar(title, "")
    c.text(c.screen, 40, 84, 400, 40, "October 2026", 30, bold=True, name="Month")
    c.button(c.screen, 1100, 86, 60, 38, "‹", p["card"], p["fg"], 19, name="Prev", stroke=p["line"])
    c.button(c.screen, 1170, 86, 60, 38, "›", p["card"], p["fg"], 19, name="Next", stroke=p["line"])
    for i, d in enumerate(("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")):
        c.text(c.screen, 40 + i * 170, 136, 160, 24, d.upper(), 11, p["muted"], True, "Center", "Weekday")
    ev = {3: ("Team sync", 0), 9: ("Launch day", 1), 12: ("Dentist", 0), 17: ("Workshop", 1), 23: ("Demo", 1), 27: ("Review", 0)}
    for i in range(35):
        d = i - 3 + 1
        x, y = 40 + (i % 7) * 170, 166 + (i // 7) * 104
        cell = c.box(c.screen, x, y, 162, 96, p["card"] if 1 <= d <= 31 else p["bg"], 12, f"Day{i+1}", stroke=p["line"] if 1 <= d <= 31 else None)
        if 1 <= d <= 31:
            c.text(cell, 10, 6, 60, 22, str(d), 14, p["accent"] if d == 23 else p["fg"], d == 23, name="DayNum")
            if d in ev:
                c.button(cell, 8, 54, 146, 28, ev[d][0], (p["accent"], p["accent2"])[ev[d][1]], "#FFFFFF", 8, name="Event", size=12)


def a_kpi_mobile(c, title="Fitness", **k):
    p = c.p
    c.text(c.screen, 24, 36, 300, 32, "Today", 28, bold=True, name="Title")
    c.text(c.screen, 24, 70, 300, 22, "Friday, Oct 23", 13, p["muted"], name="Date")
    c.box(c.screen, 70, 120, 250, 250, p["panel"], 125, "RingOuter", stroke=p["accent"])
    c.box(c.screen, 100, 150, 190, 190, p["bg"], 95, "RingInner", stroke=p["accent2"])
    c.text(c.screen, 100, 200, 190, 56, "6,840", 40, bold=True, align="Center", name="Steps")
    c.text(c.screen, 100, 256, 190, 24, "of 10,000 steps", 13, p["muted"], align="Center", name="Goal")
    for i, (a, b, col) in enumerate((("Calories", "540 kcal", p["accent"]), ("Distance", "5.2 km", p["accent2"]), ("Active", "48 min", "#22C55E"))):
        cd = c.card(c.screen, 24 + i * 116, 400, 106, 90, "Metric", 16)
        c.text(cd, 0, 12, 106, 24, a, 12, p["muted"], align="Center", name="MetricLabel")
        c.text(cd, 0, 40, 106, 30, b, 15, col, True, "Center", "MetricValue")
    c.text(c.screen, 24, 512, 200, 26, "This week", 18, bold=True, name="WeekTitle")
    for i, v in enumerate((40, 70, 55, 90, 62, 100, 30)):
        c.box(c.screen, 34 + i * 48, 650 - v * 1.0, 30, v * 1.0, p["accent"] if i != 5 else p["accent2"], 8, "WeekBar")
        c.text(c.screen, 28 + i * 48, 656, 42, 20, "MTWTFSS"[i], 12, p["muted"], align="Center", name="WeekDay")
    c.button(c.screen, 24, 710, 342, 54, "Start workout", name="StartBtn", grad=(p["accent"], p["accent2"], 0), size=16)


def a_smart_home(c, title="Smart Home", **k):
    p = c.p
    c.topbar(title, "")
    for i, r_ in enumerate(("Living room", "Kitchen", "Bedroom", "Garden")):
        c.button(c.screen, 30 + i * 150, 84, 140, 38, r_, p["accent"] if i == 0 else p["card"], "#FFFFFF" if i == 0 else p["muted"], 19, name=f"Room{i+1}")
    for i, (n, st, on) in enumerate((("Ceiling light", "On • 80%", True), ("Smart TV", "Off", False), ("Air conditioner", "24°C", True), ("Speaker", "Off", False), ("Curtains", "Open", True), ("Camera", "Recording", True))):
        x, y = 30 + (i % 3) * 300, 140 + (i // 3) * 190
        cd = c.card(c.screen, x, y, 284, 174, f"Device{i+1}", 20)
        c.dot(cd, 18, 18, 46, p["accent"] if on else p["line"], "◉", "DeviceIcon")
        c.toggle(cd, 190, 24, 80, 34, "", on, "DeviceSwitch")
        c.text(cd, 18, 80, 250, 26, n, 17, bold=True, name="DeviceName")
        c.text(cd, 18, 108, 250, 22, st, 13, p["muted"], name="DeviceState")
        c.slider(cd, 12, 134, 260, 80 if on else 0, "Level")
    cl = c.card(c.screen, 940, 140, 310, 364, "ClimateCard", 20)
    c.text(cl, 0, 24, 310, 24, "Climate", 14, p["muted"], align="Center", name="ClimateLabel")
    c.text(cl, 0, 60, 310, 110, "24°", 84, bold=True, align="Center", name="ClimateTemp")
    c.text(cl, 0, 176, 310, 22, "Cooling • Humidity 46%", 13, p["muted"], align="Center", name="ClimateInfo")
    c.slider(cl, 20, 224, 270, 60, "Thermostat")
    c.button(cl, 20, 290, 130, 44, "−", p["bg"], p["fg"], 12, name="TempDown", size=20, stroke=p["line"])
    c.button(cl, 160, 290, 130, 44, "+", name="TempUp", r=12, size=20)


def a_portfolio(c, name="Jordan Lee", **k):
    p = c.p
    c.text(c.screen, 60, 24, 300, 40, name, 20, bold=True, name="Logo")
    for i, t in enumerate(("Work", "About", "Blog", "Contact")):
        c.button(c.screen, 780 + i * 110, 26, 100, 36, t, p["bg"], p["muted"], 18, name=f"Nav{i+1}", alpha=1)
    c.text(c.screen, 60, 120, 700, 130, "I design & build\ndigital products.", 62, bold=True, name="HeroTitle")
    c.text(c.screen, 60, 270, 560, 60, "Independent designer and developer crafting simple, delightful interfaces for startups and teams.", 17, p["muted"], name="HeroText")
    c.button(c.screen, 60, 350, 190, 54, "View my work", r=27, name="CtaBtn", grad=(p["accent"], p["accent2"], 0), size=15)
    c.button(c.screen, 264, 350, 170, 54, "Contact me", p["card"], p["fg"], 27, name="ContactBtn", stroke=p["line"], size=15)
    c.box(c.screen, 820, 110, 390, 320, p["accent"], 36, "HeroArt", grad=(p["accent"], p["accent2"], 135))
    for i in range(3):
        cd = c.card(c.screen, 60 + i * 400, 470, 380, 210, f"Project{i+1}", 20)
        c.thumb(cd, 12, 12, 356, 120, "◆", "ProjectImg", 14, (p["accent"], p["accent2"], 40 + i * 60))
        c.text(cd, 18, 144, 340, 26, ("Brand identity", "Mobile app UI", "Dashboard system")[i], 16, bold=True, name="ProjTitle")
        c.text(cd, 18, 172, 340, 22, "2026 • Design & development", 12, p["muted"], name="ProjMeta")


def a_news(c, title="Daily Brief", **k):
    p = c.p
    c.topbar(title, "Friday, 23 October")
    hero = c.box(c.screen, 40, 88, 760, 330, p["accent"], 22, "TopStory", grad=(p["accent"], p["accent2"], 150))
    c.text(hero, 30, 190, 700, 80, "Global markets rally as new technology reshapes the industry", 30, "#FFFFFF", True, name="TopHeadline")
    c.text(hero, 30, 272, 500, 24, "Business • 8 min read", 13, "#FFFFFFC0", name="TopMeta")
    for i, (t, cat) in enumerate((("City unveils new public transport plan", "Local"), ("Scientists announce battery breakthrough", "Science"), ("Championship final set for Sunday", "Sports"))):
        cd = c.card(c.screen, 830, 88 + i * 112, 410, 100, "SideStory", 16)
        c.thumb(cd, 10, 10, 80, 80, "▣", "SideImg", 12, (p["accent2"], p["accent"], 60 * i))
        c.text(cd, 102, 10, 296, 54, t, 15, bold=True, name="SideTitle")
        c.text(cd, 102, 68, 296, 20, cat + " • 3h ago", 12, p["muted"], name="SideMeta")
    for i in range(4):
        cd = c.card(c.screen, 40 + i * 306, 440, 290, 250, f"Article{i+1}", 18)
        c.thumb(cd, 10, 10, 270, 120, "▣", "ArtImg", 12, (p["accent"], p["accent2"], 20 + i * 50))
        c.text(cd, 14, 140, 262, 50, ("Tech giants announce partnership", "Health: new study on sleep", "Travel: hidden gems of Asia", "Culture: the year in film")[i], 15, bold=True, name="ArtTitle")
        c.text(cd, 14, 206, 262, 22, "5 min read", 12, p["muted"], name="ArtMeta")


def a_school(c, title="Campus", **k):
    p = c.p
    c.sidebar(("Dashboard", "Courses", "Assignments", "Grades", "Schedule"), 230, 0, 0, title)
    c.text(c.screen, 262, 24, 600, 40, "Welcome back, Layla", 28, bold=True, name="Welcome")
    c.text(c.screen, 262, 66, 600, 22, "You have 3 assignments due this week.", 14, p["muted"], name="Sub")
    for i, (n, pr) in enumerate((("Mathematics", 82), ("Physics", 64), ("Literature", 91), ("Computer Science", 47))):
        x, y = 262 + (i % 2) * 360, 112 + (i // 2) * 170
        cd = c.card(c.screen, x, y, 344, 154, f"Course{i+1}", 18)
        c.thumb(cd, 16, 16, 48, 48, "∑", "CourseIcon", 12, (p["accent"], p["accent2"], 40 * i))
        c.text(cd, 76, 18, 250, 26, n, 17, bold=True, name="CourseName")
        c.text(cd, 76, 44, 250, 20, "Prof. Smith • Mon, Wed", 12, p["muted"], name="CourseMeta")
        c.bar(cd, 16, 100, 312, 8, pr, p["accent"], "CourseProgress")
        c.text(cd, 16, 116, 312, 22, f"{pr}% complete", 12, p["muted"], name="CourseText")
    asg = c.card(c.screen, 990, 112, 262, 324, "Assignments", 18)
    c.text(asg, 18, 14, 220, 26, "Due soon", 17, bold=True, name="DueTitle")
    for i, (t, d) in enumerate((("Calculus set 5", "Tomorrow"), ("Lab report", "Thu"), ("Essay draft", "Fri"), ("Project demo", "Next week"))):
        c.toggle(asg, 16, 56 + i * 64, 230, 28, t, i == 3, "Assign")
        c.text(asg, 52, 82 + i * 64, 190, 18, d, 11, p["muted"], name="AssignDue")
    c.card(c.screen, 262, 460, 990, 230, "Schedule", 18)
    c.text(c.screen, 286, 474, 300, 26, "Today's schedule", 17, bold=True, name="SchedTitle")
    for i, (t, s_) in enumerate((("09:00", "Mathematics"), ("11:00", "Physics Lab"), ("14:00", "Literature"), ("16:00", "Study group"))):
        r = c.box(c.screen, 286 + i * 236, 516, 224, 150, p["bg"], 14, "Slot", stroke=p["line"])
        c.text(r, 14, 12, 190, 24, t, 13, p["accent"], True, name="SlotTime")
        c.text(r, 14, 44, 196, 50, s_, 16, bold=True, name="SlotName")


def a_vault(c, title="Vault", **k):
    p = c.p
    c.topbar(title, "Local interface prototype • no passwords are stored")
    c.sidebar(("All items", "Logins", "Cards", "Notes", "Generator"), 230, 0, 64)
    c.inp(c.screen, 262, 86, 540, 44, "Search vault…", "Search", 22)
    for i, (n, u) in enumerate((("Email account", "name@mail.com"), ("Social network", "@username"), ("Bank portal", "customer-id"), ("Cloud storage", "name@mail.com"), ("Streaming", "family-plan"), ("Work VPN", "employee-id"))):
        x, y = 262 + (i % 2) * 484, 150 + (i // 2) * 106
        cd = c.card(c.screen, x, y, 468, 92, f"Entry{i+1}", 16)
        c.dot(cd, 16, 22, 48, (p["accent"], p["accent2"])[i % 2], n[0], "EntryIcon")
        c.text(cd, 76, 16, 260, 26, n, 16, bold=True, name="EntryName")
        c.text(cd, 76, 44, 260, 22, u + "  •  ••••••••••", 13, p["muted"], name="EntryUser")
        c.button(cd, 360, 24, 88, 42, "Copy", p["bg"], p["accent"], 12, name="CopyBtn", stroke=p["line"], size=13)
    g = c.card(c.screen, 262, 480, 968, 200, "Generator", 18)
    c.text(g, 24, 16, 400, 26, "Password generator", 17, bold=True, name="GenTitle")
    c.inp(g, 24, 58, 640, 52, "Generated password appears here", "GenOutput", 12)
    c.button(g, 680, 58, 150, 52, "Generate", name="GenBtn", r=12)
    c.slider(g, 24, 126, 400, 60, "LengthSlider")
    c.toggle(g, 450, 128, 150, 30, "Symbols", True, "SymbolsToggle")
    c.toggle(g, 620, 128, 150, 30, "Numbers", True, "NumbersToggle")


def a_api(c, title="API Tester", **k):
    p = c.p
    c.topbar(title, "Design an API workflow")
    c.add(c.screen, "Dropdown", "Method", 24, 84, 120, 48, Text="GET, POST, PUT, DELETE", TextColor3=p["fg"], BackgroundColor3=p["card"], BackgroundTransparency=0).add(Node("UICorner", "UICorner", CornerRadius=10))
    c.inp(c.screen, 156, 84, 920, 48, "https://api.example.com/v1/items", "UrlInput")
    c.button(c.screen, 1090, 84, 166, 48, "Send", name="SendBtn", grad=(p["accent"], p["accent2"], 0), r=10, size=15)
    for i, t in enumerate(("Params", "Headers", "Body", "Auth")):
        c.button(c.screen, 24 + i * 100, 148, 92, 34, t, p["accent"] if i == 1 else p["panel"], "#FFFFFF" if i == 1 else p["muted"], 17, name=f"Tab{i+1}", size=13)
    req = c.card(c.screen, 24, 192, 610, 500, "Request", 16)
    for i, (k_, v) in enumerate((("Content-Type", "application/json"), ("Accept", "*/*"), ("Authorization", "Bearer ••••••"), ("X-Request-Id", "demo-123"))):
        c.inp(req, 16, 16 + i * 60, 240, 44, k_, "HeaderKey", 10); c.inp(req, 268, 16 + i * 60, 326, 44, v, "HeaderValue", 10)
    c.button(req, 16, 270, 160, 40, "＋ Add header", p["bg"], p["accent"], 10, name="AddHeader", stroke=p["line"], size=13)
    res = c.box(c.screen, 650, 192, 606, 500, "#0A0D14", 16, "Response", stroke=p["line"])
    c.text(res, 18, 12, 300, 22, "Response", 12, p["muted"], True, name="ResTitle")
    c.box(res, 480, 12, 108, 26, "#16A34A", 13, "StatusPill", alpha=.3)
    c.text(res, 480, 12, 108, 26, "200 OK", 12, "#22C55E", True, "Center", "StatusText")
    c.text(res, 18, 54, 570, 420, '{\n  "id": 42,\n  "name": "Example item",\n  "tags": ["demo", "ui"],\n  "price": 19.9,\n  "available": true\n}', 15, "#C3E88D", name="ResBody")


def a_todo(c, title="Tasks", **k):
    p = c.p
    c.text(c.screen, 24, 40, 300, 38, title, 30, bold=True, name="Title")
    c.text(c.screen, 24, 80, 300, 22, "3 of 7 completed", 13, p["muted"], name="Progress")
    c.bar(c.screen, 24, 112, 342, 8, 43, p["accent"], "OverallBar")
    c.inp(c.screen, 24, 140, 270, 50, "Add a new task…", "NewTask", 14)
    c.button(c.screen, 306, 140, 60, 50, "＋", name="AddBtn", r=14, size=24)
    for i, (t, done) in enumerate((("Plan the week", True), ("Reply to emails", True), ("Design new landing page", False), ("Gym session", False), ("Read 20 pages", True), ("Buy groceries", False), ("Call mom", False))):
        r = c.card(c.screen, 24, 210 + i * 72, 342, 62, "TaskRow", 14)
        c.toggle(r, 16, 14, 300, 34, t, done, "TaskCheck")
    c.button(c.screen, 24, 730, 342, 54, "Clear completed", p["card"], p["accent"], 14, name="ClearBtn", stroke=p["line"])


def a_gallery(c, title="Gallery", **k):
    p = c.p
    c.topbar(title, "")
    c.sidebar(("All photos", "Albums", "Favorites", "People", "Places"), 230, 0, 64)
    for i, ch in enumerate(("All", "Nature", "City", "Travel", "Family")):
        c.button(c.screen, 262 + i * 100, 84, 92, 34, ch, p["accent"] if i == 0 else p["card"], "#FFFFFF" if i == 0 else p["muted"], 17, name=f"Chip{i+1}")
    c.button(c.screen, 1090, 82, 150, 38, "＋ Add photos", r=19, name="AddPhotos")
    sizes = ((240, 180), (240, 240), (240, 160), (240, 210))
    for i in range(12):
        col = i % 4
        y0 = 140 + (i // 4) * 190
        c.thumb(c.screen, 262 + col * 246, y0, 236, 176 if (i + col) % 2 else 150, "▣", f"Photo{i+1}", 14, (p["accent"], p["accent2"], 25 * i))


def a_course(c, title="Learn", **k):
    return a_school(c, title)


def a_game_menu(c, title="Arcade", **k):
    p = c.p
    c.box(c.screen, 0, 0, 1280, 720, p["bg"], name="Backdrop", grad=(p["bg"], p["accent2"], 160))
    c.text(c.screen, 0, 90, 1280, 90, title.upper(), 76, "#FFFFFF", True, "Center", "GameTitle")
    c.text(c.screen, 0, 182, 1280, 30, "A customizable game menu interface", 16, "#FFFFFFB0", align="Center", name="Tagline")
    for i, t in enumerate(("Play", "Continue", "Leaderboard", "Settings", "Quit")):
        c.button(c.screen, 480, 270 + i * 74, 320, 58, t, p["accent"] if i == 0 else p["card"], "#FFFFFF" if i == 0 else p["fg"], 29, name=f"Menu{i+1}", size=18,
                 grad=(p["accent"], p["accent2"], 0) if i == 0 else None, stroke=None if i == 0 else p["line"])
    c.text(c.screen, 0, 676, 1280, 22, "v1.0 • Press any button to continue", 12, "#FFFFFF90", align="Center", name="Version")


A = {k[2:]: v for k, v in list(globals().items()) if k.startswith("a_")}

def a_lua_workshop(c, **_opts):
    """Embed the complete self-contained Lua Workshop web app as an editable WebView node."""
    import base64
    from pathlib import Path
    html_path = Path(__file__).resolve().parent.parent / "starter_apps" / "lua_workshop" / "index.html"
    if not html_path.is_file():
        raise FileNotFoundError(f"Lua Workshop Starter App asset is missing: {html_path}")
    data_url = "data:text/html;base64," + base64.b64encode(html_path.read_bytes()).decode("ascii")
    c.add(c.screen, "WebView", "LuaWorkshopApp", 0, 0, c.W, c.H, Url=data_url)

# (الفئة, الاسم, القالب, اللوحة, خيارات)
TEMPLATES = [
    ("⚡ Working Apps", "Login & Sign In (validates)", "login", "midnight", {}),
    ("Authentication", "Studio Sign In (Light)", "login", "light", dict(brand="Lumen", tagline="Create. Share. Grow.", bullets=("Beautiful templates", "Team workspaces", "Export anywhere"))),
    ("Dashboard", "Analytics Dashboard", "dashboard", "midnight", {}),
    ("Dashboard", "Sales Dashboard (Light)", "dashboard", "light", dict(title="Salesly", nav=("Overview", "Deals", "Contacts", "Forecast", "Settings"))),
    ("Dashboard", "Admin Console", "admin", "slate", {}),
    ("Downloads", "Download Manager", "downloader", "ocean", {}),
    ("Downloads", "Media Grabber UI", "downloader", "violet", dict(title="Media Grabber")),
    ("Messaging", "Chat Messenger", "chat", "midnight", {}),
    ("Messaging", "Community Chat", "chat", "violet", dict(title="Community")),
    ("Messaging", "Team Messenger (Light)", "chat", "ice", dict(title="TeamChat")),
    ("Media", "Music Player", "music", "violet", {}),
    ("Media", "Podcast Player", "music", "sunset", dict(title="The Daily Talk", artist="Episode 128")),
    ("Media", "Streaming Service", "streaming", "graphite", {}),
    ("Media", "Image Gallery", "gallery", "slate", {}),
    ("Games", "Game Hub", "hub", "midnight", {}),
    ("Games", "Game Launcher", "hub", "graphite", dict(title="Launcher")),
    ("Games", "Arcade Menu", "game_menu", "violet", {}),
    ("Developer", "Script Library Workspace", "script_lib", "slate", {}),
    ("Developer", "API Tester", "api", "midnight", {}),
    ("Productivity", "Notes App", "notes", "amber", {}),
    ("Productivity", "Calendar Planner", "calendar", "ocean", {}),
    ("Productivity", "Project Board (Kanban)", "kanban", "midnight", {}),
    ("Productivity", "To-do List", "todo", "mint", {}),
    ("Productivity", "File Manager", "files", "slate", {}),
    ("⚡ Working Apps", "Calculator", "calculator", "graphite", {}),
    ("Tools", "Calculator (Light)", "calculator", "light", {}),
    ("Settings", "Settings Center", "settings", "midnight", {}),
    ("Settings", "Preferences (Light)", "settings", "light", dict(title="Preferences")),
    ("Profile", "User Profile", "profile", "violet", {}),
    ("Profile", "Creator Profile (Light)", "profile", "rose", dict(name="Mia Torres", handle="@mia")),
    ("Shopping", "Digital Store", "store", "midnight", {}),
    ("Shopping", "Fashion Shop (Light)", "store", "rose", dict(title="Atelier")),
    ("Finance", "Wallet", "wallet", "emerald", {}),
    ("Finance", "Bank App (Light)", "wallet", "ice", dict(title="Bankly")),
    ("Lifestyle", "Food Delivery", "food", "sunset", {}),
    ("Lifestyle", "Weather", "weather", "ocean", {}),
    ("Lifestyle", "Fitness Tracker", "kpi_mobile", "emerald", {}),
    ("Lifestyle", "Smart Home Panel", "smart_home", "slate", {}),
    ("Travel", "Ride Booking", "ride", "midnight", {}),
    ("Web", "Portfolio Website", "portfolio", "midnight", {}),
    ("Web", "News Reader", "news", "light", dict(title="Daily Brief")),
    ("Education", "School Portal", "school", "ice", {}),
    ("Security", "Password Vault UI", "vault", "graphite", {}),
]
PHONE = {"music", "wallet", "food", "weather", "ride", "kpi_mobile", "todo"}
SIZE = {"calculator": (380, 640)}


def template_names():
    return TEMPLATES


def create_template(index):
    category, title, arch, pal, opts = TEMPLATES[index]
    pal = PAL[pal]
    w, h = SIZE.get(arch, (390, 844) if arch in PHONE else (1280, 720))
    project = Project()
    project.settings["AppTitle"] = title
    project.settings["PackageId"] = "com.guistudio." + "".join(ch.lower() for ch in title if ch.isalnum())
    screen = Node("ScreenGui", "MainScreen", DisplaySize="Custom" if (w, h) not in ((390, 844),) else "Phone", Width=w, Height=h, BackgroundColor3=pal["bg"])
    project.screens.append(screen)
    ctx = Ctx(project, screen, pal)
    A[arch](ctx, **opts)
    return project


# ===== التطبيقات التي تعمل فعلاً (تُعرض أولاً) =====
from . import working_apps as _W
A.update(_W.ARCH)
PHONE |= _W.PHONE_W
TEMPLATES[:0] = _W.TEMPLATES_W
TEMPLATES.append(("Developer", "Lua Workshop (Complete App)", "lua_workshop", "graphite", {}))
A["lua_workshop"] = a_lua_workshop
