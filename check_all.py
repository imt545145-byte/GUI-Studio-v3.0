"""فحص سريع: كل القوالب تُنشأ وتُرسم وتُصدَّر HTML بدون أخطاء.  التشغيل:  python check_all.py"""
import os, sys
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QImage, QPainter
app = QApplication([])
from studio.starter_projects import TEMPLATES, create_template
from studio.export import build_html
from studio.render import paint_screen, screen_size
from studio.model import Project
bad = []
for i, t in enumerate(TEMPLATES):
    try:
        p = create_template(i); build_html(p); Project.from_dict(p.to_dict())
        for s in p.screens:
            w, h = screen_size(s); img = QImage(int(w), int(h), QImage.Format_ARGB32)
            pa = QPainter(img); paint_screen(pa, s); pa.end()
    except Exception as e:
        bad.append((t[1], repr(e)))
print(f"{len(TEMPLATES)} templates —", "ALL OK" if not bad else f"FAILED: {bad}")


# ---- فحص قارئات الاستيراد على الملفات التجريبية ----
from pathlib import Path
from studio.extractors import detect_and_parse
from studio.sqlapp import parse_sql
bad2 = []
for f in sorted(Path("import_samples").rglob("*")):
    if f.is_file() and f.suffix.lower() in (".ui", ".cs", ".xaml", ".fxml", ".xml", ".java", ".py"):
        kind, specs = detect_and_parse(f)
        if kind and not specs:
            bad2.append(str(f))
tables = parse_sql(Path("import_samples/schema.sql").read_text())
print("import readers:", "OK" if not bad2 and len(tables) == 2 else f"FAILED {bad2}")

sys.exit(1 if (bad or bad2 or len(tables) != 2) else 0)
