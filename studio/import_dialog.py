"""نافذة استيراد موقع / ملفات HTML / مجلد / ZIP."""
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QComboBox, QCheckBox,
                               QFileDialog, QDialogButtonBox)

DEVICES = {"Desktop  1280×720": (1280, 720), "Laptop  1440×900": (1440, 900), "Tablet  820×1180": (820, 1180),
           "Phone  390×844": (390, 844), "Full HD  1920×1080": (1920, 1080)}


class ImportDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Smart Import  •  استيراد ذكي لأي موقع / تطبيق / مشروع")
        self.setMinimumWidth(620)
        v = QVBoxLayout(self)
        t = QLabel("<b>أعطني أي شي وأنا أفهمه وأبنيه قدامك:</b><br>"
                   "• رابط موقع • ملف HTML • مجلد مشروع • ZIP • APK • EXE (تطبيقات Electron / PyInstaller / ملفات ويب مدمجة)<br>"
                   "• مشاريع بأي لغة: TypeScript / React / Vue / Angular / CSS / HTML ← تُبنى وتُقرأ<br>"
                   "• C# WinForms/WPF(XAML) • Java Swing/JavaFX • Python (Tkinter/PyQt/PySide) • Qt Designer • Android XML<br>"
                   "• <b>SQL</b> ← يبني لك تطبيق إدارة بيانات كامل يشتغل (إضافة/تعديل/حذف/بحث)<br>"
                   "• أي ملف ثنائي ← أستخرج الصور والأيقونات المدمجة فيه")
        t.setWordWrap(True)
        v.addWidget(t)
        row = QHBoxLayout()
        self.src = QLineEdit()
        self.src.setPlaceholderText("https://example.com   أو   C:\\project   أو   app.exe / app.apk / schema.sql")
        row.addWidget(self.src, 1)
        b1 = QPushButton("File…"); b1.clicked.connect(self._pick_file)
        b2 = QPushButton("Folder…"); b2.clicked.connect(self._pick_dir)
        row.addWidget(b1); row.addWidget(b2)
        v.addLayout(row)
        r2 = QHBoxLayout()
        r2.addWidget(QLabel("Screen size:"))
        self.dev = QComboBox(); self.dev.addItems(list(DEVICES))
        r2.addWidget(self.dev)
        self.full = QCheckBox("Capture the whole page (full height)  •  التقاط الصفحة كاملة")
        self.full.setChecked(True)
        r2.addWidget(self.full, 1)
        v.addLayout(r2)
        self.build = QCheckBox("Auto-build projects that need it (npm install + npm run build)  •  ابنِ المشروع تلقائياً إذا يحتاج")
        self.build.setChecked(True)
        v.addWidget(self.build)
        note = QLabel("ملاحظة: التطبيقات المبنية (EXE/APK) أقدر أقرأ منها اللي مخزّن بصيغة قابلة للقراءة (واجهات ويب، ملفات XML، صور). "
                      "الكود المترجم لتطبيقات Native/.NET/C++ ما يرجع لتصميم نوافذ. المحتوى المحمي بحقوق نشر ملكيته لأصحابه — استخدمه لتصاميمك أو بإذن.")
        note.setObjectName("hint"); note.setWordWrap(True)
        v.addWidget(note)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.button(QDialogButtonBox.Ok).setText("Import")
        bb.accepted.connect(self._ok); bb.rejected.connect(self.reject)
        v.addWidget(bb)

    def _pick_file(self):
        p, _ = QFileDialog.getOpenFileName(self, "Choose a file", "", "All supported (*.*)")
        if p:
            self.src.setText(p)

    def _pick_dir(self):
        p = QFileDialog.getExistingDirectory(self, "Choose the website folder")
        if p:
            self.src.setText(p)

    def _ok(self):
        if self.src.text().strip():
            self.accept()

    def values(self):
        w, h = DEVICES[self.dev.currentText()]
        return self.src.text().strip(), w, h, self.full.isChecked(), self.build.isChecked()
