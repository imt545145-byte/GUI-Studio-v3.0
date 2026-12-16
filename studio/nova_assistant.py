"""Nova AI: project-aware Arabic assistant with automatic providers and safe plans."""
import base64
import html
import json
import os
import re
import urllib.request
from PySide6.QtCore import Signal
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTextBrowser,
                               QLineEdit, QPushButton, QComboBox, QCheckBox)

PROVIDERS = {
    "Nova Auto (مدمج)": {"base": None, "model": "", "key": ""},
    "Local actions": {"base": None, "model": "", "key": ""},
    "Local Ollama": {"base": "http://localhost:11434/v1", "model": "qwen3", "key": "ollama"},
    "OpenRouter Free": {"base": "https://openrouter.ai/api/v1", "model": "openrouter/free", "key": "OPENROUTER_API_KEY"},
    "Groq": {"base": "https://api.groq.com/openai/v1", "model": "llama-3.3-70b-versatile", "key": "GROQ_API_KEY"},
    "OpenAI-compatible": {"base": "", "model": "", "key": "OPENAI_API_KEY"},
}

SYSTEM = """You are Nova, the embedded AI assistant inside GUI Studio.
Speak Arabic or the user's language naturally. You understand ScreenGui > containers > widgets,
JavaScript Script Host, Auto Layout, Responsive Design, Components, Play Here, exports,
ScreenSharing and RemoteDesktop. Understand app types such as dashboards, CRUD/data apps,
landing pages, forms, media apps, games, tools, and admin panels. Understand JavaScript
Script Host events, GUI properties, browser APIs, and the difference between source code,
preview runtime, and exported HTML/EXE/APK.
Use the supplied project context and never invent a node name. Answer normal conversation,
questions, debugging, architecture, and coding requests. For project changes return JSON only:
{"reply":"short explanation","actions":[{"tool":"set_property|set_action|create_node|delete_node|add_layout|inspect_project","args":{}}]}
Use actions only when the user asks to change the project. Device control, network access,
and destructive operations remain proposals requiring consent.
"""


class NovaAssistant(QWidget):
    planReady = Signal(object)
    message = Signal(str)
    inspectRequested = Signal()

    def __init__(self, context_provider=None, image_provider=None, parent=None):
        super().__init__(parent)
        self.context_provider, self.image_provider = context_provider, image_provider
        self.history, self._last_plan = [], []
        self.setObjectName("novaAssistant")
        root = QVBoxLayout(self); root.setContentsMargins(8, 8, 8, 8); root.setSpacing(6)
        title = QLabel("NOVA AI  •  مساعد التطبيق الكامل"); title.setObjectName("cat"); root.addWidget(title)
        intro = QLabel("تكلم معه طبيعيًا عن التطبيق، التصميم، البرمجة، الأخطاء، أو اطلب تنفيذ تعديل.")
        intro.setWordWrap(True); intro.setObjectName("hint"); root.addWidget(intro)
        self.chat = QTextBrowser(); self.chat.setOpenExternalLinks(True); self.chat.setPlaceholderText("محادثة Nova وسياق المشروع…"); root.addWidget(self.chat, 1)
        self.input = QLineEdit(); self.input.setPlaceholderText("مثال: هلا، أو اجعل زر X يفتح ويغلق SS"); self.input.returnPressed.connect(self.ask); root.addWidget(self.input)
        row = QHBoxLayout()
        self.provider = QComboBox(); self.provider.addItems(list(PROVIDERS)); self.provider.currentTextChanged.connect(self._provider_changed); row.addWidget(self.provider, 1)
        self.model = QLineEdit(""); self.model.setPlaceholderText("يُختار تلقائيًا"); row.addWidget(self.model, 1); root.addLayout(row)
        row = QHBoxLayout()
        self.include_canvas = QCheckBox("أرسل لقطة اللوحة"); self.include_canvas.setChecked(True); row.addWidget(self.include_canvas)
        ask = QPushButton("إرسال"); ask.setObjectName("primary"); ask.clicked.connect(self.ask); row.addWidget(ask)
        clear = QPushButton("مسح المحادثة"); clear.clicked.connect(self.clear_chat); row.addWidget(clear)
        inspect = QPushButton("حلّل اللوحة"); inspect.clicked.connect(self.inspect_canvas); row.addWidget(inspect)
        apply = QPushButton("نفّذ الخطة"); apply.clicked.connect(self.apply_plan); row.addWidget(apply); root.addLayout(row)
        self._provider_changed(self.provider.currentText())

    def _provider_changed(self, name):
        self.model.setText(PROVIDERS.get(name, {}).get("model", ""))
        auto = name == "Nova Auto (مدمج)"
        self.model.setEnabled(not auto)
        self.model.setPlaceholderText("Nova يختار تلقائيًا" if auto else "model")

    def append(self, who, text):
        safe = html.escape(str(text)).replace("\n", "<br>")
        mine = who == "أنت"
        color = "#2563EB" if mine else "#334155"
        bg = "#E8F1FF" if mine else "#E8EAF0"
        fg = "white" if mine else "#111827"
        align = "right" if mine else "left"
        self.chat.append(f'<div style="margin:7px 2px;text-align:{align};"><span style="display:inline-block;max-width:88%;padding:9px 12px;border-radius:14px;background:{bg};color:{fg};"><b style="color:{"#DBEAFE" if mine else color}">{html.escape(who)}</b><br>{safe}</span></div>')

    def clear_chat(self):
        self.history.clear(); self._last_plan = []; self.chat.clear()

    def _context(self):
        try: return self.context_provider() if self.context_provider else {"screens": [], "selection": None}
        except Exception as exc: return {"error": str(exc)}

    def inspect_canvas(self):
        self.input.setText("حلّل اللوحة الحالية واشرح لي ما الذي يمكن تحسينه")
        self.ask()

    def ask(self):
        text = self.input.text().strip()
        if not text: return
        self.input.clear(); self.append("أنت", text); self.history.append({"role": "user", "content": text})
        remote = self.remote_chat(text)
        reply, actions = remote if remote else self.local_agent(text)
        self._last_plan = actions; self.history.append({"role": "assistant", "content": reply}); self.append("Nova", reply)
        if actions: self.append("Nova", "خطة التنفيذ: " + "; ".join(a.get("tool", "?") for a in actions) + " — اضغط «نفّذ الخطة»." )
        self.message.emit(reply)

    def apply_plan(self):
        if self._last_plan:
            self.planReady.emit(self._last_plan); self.append("Nova", "تم إرسال الخطة للاستوديو مع دعم التراجع.")
        else: self.append("Nova", "ما فيه خطة معلقة. اطلب تعديلًا واضحًا على المشروع أولًا.")

    @staticmethod
    def _names(text):
        s = re.search(r"(?:زر|button)\s*[اسم:\-]*\s*[\"“]?([^\"”،,؛;\s]+)", text, re.I)
        t = re.search(r"(?:فريم|frame|عنصر|element)\s*(?:باسم|اسمه|named|name)?\s*[\"“]?([^\"”،,؛;\s]+)", text, re.I)
        return (s.group(1) if s else None, t.group(1) if t else None)

    def local_agent(self, text):
        low = text.lower(); src, target = self._names(text)
        if re.search(r"^(هلا|هلا والله|السلام عليكم|سلام|مرحبا|أهلًا|اهلا|hello|hi|hey)\b", text.strip(), re.I):
            return "هلا والله. أنا Nova داخل GUI Studio. أقدر أتكلم معك عن التصميم والبرمجة والمشاكل، وأشوف سياق مشروعك، أو أنفذ تعديلًا بعد موافقتك. وش تبي تسوي؟", []
        if any(k in low for k in ("وش تقدر", "ماذا تستطيع", "وش تسوي", "what can you do", "help")):
            return "أقدر أشرح لك GUI Studio، أراجع الشاشة والعناصر، أكتب JavaScript، أساعدك في الأخطاء والتصدير، وأجهز خطة تعديلات مثل ربط زر بفتح وإغلاق Frame أو إنشاء عناصر وترتيبها.", []
        if any(k in low for k in ("نوع التطبيق", "نوع تطبيق", "app type", "فكرة تطبيق")):
            return "حدد الهدف أولًا: لوحة تحكم، تطبيق بيانات CRUD، نموذج تسجيل، متجر، مشغل وسائط، لعبة، أداة، أو صفحة هبوط. بعدها أقدر أقترح الشاشات والعناصر والسكربتات المناسبة.", []
        if any(k in low for k in ("نوع السكربت", "سكربت", "javascript", "script")) and not src:
            return "داخل GUI Studio استخدم JavaScript Script Host. اربطه بزر عبر parent.onClick، أو شغّله عند بدء الشاشة. تقدر تتعامل مع العناصر عبر gui.find(\"اسم العنصر\") وتقرأ وتغير Text وVisible وValue وتشغل الأحداث.", []
        if src and target and any(k in low for k in ("يغلق", "يفتح", "يبدل", "يظهر", "يخفي", "toggle", "open", "close", "show", "hide")):
            return f"فهمت: سأجعل {src} يبدّل ظهور {target}.", [{"tool": "set_action", "args": {"source": src, "action": "Toggle visibility", "value": target}}]
        if any(k in low for k in ("رتب", "رتّب", "عمودي", "vertical", "auto layout", "تخطيط تلقائي")):
            return "سأضيف Auto Layout عموديًا داخل العنصر المحدد.", [{"tool": "add_layout", "args": {"mode": "Vertical", "parent": "selection"}}]
        m = re.search(r"(?:أنشئ|انشئ|أضف|add|create)\s+(?:زر|button)\s*(?:باسم|اسمه|name)?\s*([\w\-]+)?", text, re.I)
        if m: return f"سأضيف زرًا باسم {m.group(1) or 'Button'}.", [{"tool": "create_node", "args": {"class": "TextButton", "name": m.group(1) or "Button", "parent": "selection"}}]
        if any(k in low for k in ("احذف", "delete", "remove")):
            return "سأقترح حذف العنصر المحدد.", [{"tool": "delete_node", "args": {"target": "selection"}}]
        return "فهمت سؤالك. أقدر أجاوبك كمساعد داخل GUI Studio حتى لو ما كان الطلب تعديلًا مباشرًا. عطِني التفاصيل عن هدف التطبيق أو الشاشة أو المشكلة أو السكربت الذي تبي نكتبه.", []

    def _image_part(self):
        if not self.include_canvas.isChecked() or not self.image_provider: return None
        try:
            image = self.image_provider()
            from PySide6.QtCore import QBuffer, QIODevice
            buf = QBuffer(); buf.open(QIODevice.WriteOnly); image.save(buf, "PNG")
            return "data:image/png;base64," + base64.b64encode(bytes(buf.data())).decode()
        except Exception: return None

    def remote_chat(self, text):
        selected = self.provider.currentText()
        if selected == "Local actions": return None
        if selected == "Nova Auto (مدمج)":
            candidates = []
            if os.getenv("OLLAMA_ENABLED") or os.getenv("OLLAMA_HOST"): candidates.append("Local Ollama")
            if os.getenv("OPENROUTER_API_KEY"): candidates.append("OpenRouter Free")
            if os.getenv("GROQ_API_KEY"): candidates.append("Groq")
            if os.getenv("NOVA_AI_API_BASE") and os.getenv("NOVA_AI_API_KEY"): candidates.append("OpenAI-compatible")
            for name in candidates:
                result = self._remote_once(name, text)
                if result: return result
            return None
        return self._remote_once(selected, text)

    def _remote_once(self, provider_name, text):
        cfg = PROVIDERS.get(provider_name, {})
        base = cfg.get("base") or os.getenv("NOVA_AI_API_BASE") or os.getenv("OPENAI_API_BASE")
        if provider_name == "Local Ollama": key = os.getenv("OLLAMA_API_KEY", "ollama")
        else: key = os.getenv(cfg.get("key", "OPENAI_API_KEY")) or os.getenv("NOVA_AI_API_KEY")
        if provider_name == "OpenAI-compatible" and not os.getenv("NOVA_AI_API_BASE"): return None
        if not base or not key: return None
        context = json.dumps(self._context(), ensure_ascii=False)[:50000]
        content = [{"type": "text", "text": f"Project context:\n{context}\n\nUser request:\n{text}"}]
        image = self._image_part()
        if image: content.append({"type": "image_url", "image_url": {"url": image, "detail": "auto"}})
        payload = {"model": self.model.text().strip() or cfg.get("model"), "temperature": 0.15,
                   "messages": [{"role": "system", "content": SYSTEM}] + self.history[-8:] + [{"role": "user", "content": content}],
                   "response_format": {"type": "json_object"}}
        try:
            req = urllib.request.Request(base.rstrip("/") + "/chat/completions", data=json.dumps(payload).encode(), headers={"Authorization": "Bearer " + key, "Content-Type": "application/json", "HTTP-Referer": "https://gui-studio.local"})
            with urllib.request.urlopen(req, timeout=12) as res: data = json.loads(res.read().decode())
            raw = data["choices"][0]["message"].get("content", "")
            obj = json.loads(raw) if isinstance(raw, str) else raw
            return str(obj.get("reply", raw)), list(obj.get("actions", []))
        except Exception as exc:
            self.append("Nova", f"تعذر الاتصال بـ {provider_name}؛ رجعت للوضع المحلي.")
            return None
