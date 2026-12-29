import json
import math
import os
import sys
import keyboard
from PySide6.QtCore import Qt, QPoint, QPointF, QRectF, Signal, QObject, QTimer
from PySide6.QtGui import (
    QAction,
    QColor,
    QFont,
    QIcon,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
    QRadialGradient,
)
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMenu,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSizeGrip,
    QSlider,
    QSystemTrayIcon,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)


def get_app_dir() -> str:
    """Хранит конфиг и базу статей в AppData, чтобы рядом с .exe не создавались лишние файлы."""
    base = os.environ.get("APPDATA") or os.path.expanduser("~")
    app_dir = os.path.join(base, "GTA5_RP_Helper")
    os.makedirs(app_dir, exist_ok=True)
    return app_dir


APP_DIR = get_app_dir()
CONFIG_PATH = os.path.join(APP_DIR, "config.json")
ARTICLES_PATH = os.path.join(APP_DIR, "articles.json")

DEFAULT_CONFIG = {
    "hotkey": "f2",
    "opacity": 0.92,
    "width": 510,
    "height": 630,
    "x": None,
    "y": 60,
}

DEFAULT_ARTICLES = [
    {
        "category": "УК",
        "code": "17.1 УК",
        "title": "Посягательство на жизнь сотрудника гос. структур",
        "punishment": "5 ★ | До 50 мес. | Судимость",
        "desc": "Вооруженное нападение или покушение на жизнь сотрудника при исполнении.",
    },
    {
        "category": "УК",
        "code": "17.2 УК",
        "title": "Применение насилия к представителю власти",
        "punishment": "3 ★ | До 30 мес.",
        "desc": "Применение насилия, не опасного для жизни, либо угроза его применения.",
    },
    {
        "category": "УК",
        "code": "17.3 УК",
        "title": "Оскорбление представителя власти",
        "punishment": "2 ★ | Штраф / до 20 мес.",
        "desc": "Публичное оскорбление сотрудника при исполнении служебных обязанностей.",
    },
    {
        "category": "УК",
        "code": "17.6 УК",
        "title": "Неповиновение законному требованию",
        "punishment": "3 ★ | До 30 мес.",
        "desc": "Отказ выполнить законное требование (остановка, документы, снятие маски).",
    },
    {
        "category": "УК",
        "code": "12.8 УК",
        "title": "Незаконный оборот оружия и спецсредств",
        "punishment": "4 ★ | Изъятие | Судимость",
        "desc": "Ношение, хранение или сбыт оружия без лицензии, со сбитыми номерами или гос. образца.",
    },
    {
        "category": "УК",
        "code": "12.7 УК",
        "title": "Проникновение на закрытую территорию",
        "punishment": "3 ★ | До 30 мес.",
        "desc": "Нахождение на охраняемом объекте (LSPD, FIB, SANG, КПЗ) без разрешения.",
    },
    {
        "category": "УК",
        "code": "10.7 УК",
        "title": "Неправомерное завладение ТС (Угон)",
        "punishment": "3 ★ | До 30 мес.",
        "desc": "Угон транспортного средства или передвижение на угнанном авто.",
    },
    {
        "category": "АК",
        "code": "2.1 АК",
        "title": "Мелкое хулиганство",
        "punishment": "Штраф до $5 000",
        "desc": "Нецензурная брань в общественном месте, нарушение общественного порядка.",
    },
    {
        "category": "ДК",
        "code": "14 ДК",
        "title": "Опасное вождение / встречная полоса",
        "punishment": "Штраф / Лишение прав",
        "desc": "Выезд на встречную полосу, агрессивные маневры, создание аварийной ситуации.",
    },
    {
        "category": "ПК / Миранда",
        "code": "Миранда",
        "title": "Правило Миранды (клик — скопировать)",
        "punishment": "Зачитать 2 раза при непонимании",
        "desc": "Вы имеете право хранить молчание. Всё, что вы скажете, может и будет использовано против вас в суде. Вы имеете право на один телефонный звонок и на адвоката. Если вы не можете оплатить услуги адвоката, он будет предоставлен вам государством. Вам ясны ваши права?",
    },
    {
        "category": "ПК / Миранда",
        "code": "Порядок ПК",
        "title": "Базовый порядок задержания",
        "punishment": "Чек-лист",
        "desc": "1. Наручники + представиться (жетон/удостоверение).\n2. Озвучить статьи.\n3. Первичный обыск + документы.\n4. Миранда.\n5. КПЗ + реализация прав (адвокат/звонок).\n6. Вторичный обыск, изъятие, розыск, арест.",
    },
]

# Гармоничные пастельно-розовые акценты под стиль Liquid Pink
CATEGORY_COLORS = {
    "УК": ("#fb7185", "#e11d48"),            # малиново-розовый
    "АК": ("#f9a8d4", "#db2777"),            # нежная сакура
    "ДК": ("#c084fc", "#9333ea"),            # лавандовый
    "ПК / Миранда": ("#fda4af", "#f43f5e"),  # кораллово-розовый
}

RU_TO_EN = {
    "й": "q", "ц": "w", "у": "e", "к": "r", "е": "t", "н": "y", "г": "u", "ш": "i", "щ": "o", "з": "p",
    "ф": "a", "ы": "s", "в": "d", "а": "f", "п": "g", "р": "h", "о": "j", "л": "k", "д": "l",
    "я": "z", "ч": "x", "с": "c", "м": "v", "и": "b", "т": "n", "ь": "m",
}

MODIFIERS = {
    "ctrl", "left ctrl", "right ctrl",
    "shift", "left shift", "right shift",
    "alt", "left alt", "right alt",
    "windows", "left windows", "right windows",
}


def load_json(path: str, default):
    if not os.path.exists(path):
        save_json(path, default)
        return json.loads(json.dumps(default))
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return json.loads(json.dumps(default))


def save_json(path: str, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def make_app_icon() -> QIcon:
    pixmap = QPixmap(64, 64)
    pixmap.fill(Qt.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.Antialiasing)

    grad = QLinearGradient(0, 0, 64, 64)
    grad.setColorAt(0.0, QColor("#f472b6"))
    grad.setColorAt(1.0, QColor("#db2777"))

    painter.setBrush(grad)
    painter.setPen(QPen(QColor(255, 225, 240, 200), 2))
    painter.drawRoundedRect(4, 4, 56, 56, 18, 18)

    # Лёгкий стеклянный блик сверху иконки
    gloss = QLinearGradient(0, 4, 0, 32)
    gloss.setColorAt(0.0, QColor(255, 255, 255, 115))
    gloss.setColorAt(1.0, QColor(255, 255, 255, 0))
    painter.setBrush(gloss)
    painter.setPen(Qt.NoPen)
    painter.drawRoundedRect(8, 6, 48, 22, 12, 12)

    painter.setPen(QColor("#ffffff"))
    painter.setFont(QFont("Segoe UI", 21, QFont.Bold))
    painter.drawText(pixmap.rect(), Qt.AlignCenter, "RP")
    painter.end()
    return QIcon(pixmap)


class LiquidGlassContainer(QWidget):
    """Основная панель с эффектом розового «жидкого стекла» и плавными бликами."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._phase = 0.0
        self._anim_timer = QTimer(self)
        self._anim_timer.timeout.connect(self._tick)

    def start_liquid(self):
        if not self._anim_timer.isActive():
            self._anim_timer.start(33)  # ~30 FPS только пока меню открыто

    def stop_liquid(self):
        if self._anim_timer.isActive():
            self._anim_timer.stop()

    def _tick(self):
        self._phase += 0.022
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        rect = QRectF(self.rect()).adjusted(1, 1, -1, -1)
        radius = 22.0

        clip = QPainterPath()
        clip.addRoundedRect(rect, radius, radius)
        painter.setClipPath(clip)

        # 1. Базовый полупрозрачный розово-ягодный градиент стекла
        base_grad = QLinearGradient(rect.topLeft(), rect.bottomRight())
        base_grad.setColorAt(0.0, QColor(62, 22, 48, 215))
        base_grad.setColorAt(0.5, QColor(42, 15, 36, 222))
        base_grad.setColorAt(1.0, QColor(54, 18, 44, 218))
        painter.fillRect(rect, base_grad)

        # 2. Жидкие перетекающие цветовые пятна (blobs)
        w, h = rect.width(), rect.height()
        t = self._phase

        blobs = [
            # (cx, cy, radius, color)
            (
                w * (0.25 + 0.16 * math.sin(t * 0.9)),
                h * (0.20 + 0.12 * math.cos(t * 0.7)),
                w * 0.62,
                QColor(244, 114, 182, 105),  # нежный розовый
            ),
            (
                w * (0.78 + 0.14 * math.cos(t * 0.8 + 1.4)),
                h * (0.45 + 0.18 * math.sin(t * 0.65 + 0.5)),
                w * 0.58,
                QColor(236, 72, 153, 88),   # сочный розовый
            ),
            (
                w * (0.35 + 0.18 * math.sin(t * 0.6 + 2.6)),
                h * (0.82 + 0.10 * math.cos(t * 0.85)),
                w * 0.60,
                QColor(192, 132, 252, 72),  # мягкий лавандовый перелив
            ),
            (
                w * (0.75 + 0.12 * math.sin(t * 1.1 + 4.1)),
                h * (0.14 + 0.08 * math.cos(t * 0.9)),
                w * 0.42,
                QColor(253, 164, 175, 78),  # персиково-розовый блик
            ),
        ]

        for cx, cy, br, color in blobs:
            rg = QRadialGradient(QPointF(cx, cy), br)
            rg.setColorAt(0.0, color)
            rg.setColorAt(0.55, QColor(color.red(), color.green(), color.blue(), int(color.alpha() * 0.35)))
            rg.setColorAt(1.0, QColor(color.red(), color.green(), color.blue(), 0))
            painter.fillRect(rect, rg)

        # 3. Верхний глянцевый блик «жидкого стекла»
        sheen = QLinearGradient(rect.topLeft(), QPointF(rect.left(), rect.top() + 130))
        sheen.setColorAt(0.0, QColor(255, 240, 248, 52))
        sheen.setColorAt(0.35, QColor(255, 215, 235, 16))
        sheen.setColorAt(1.0, QColor(255, 255, 255, 0))
        painter.fillRect(QRectF(rect.left(), rect.top(), w, 130), sheen)

        # 4. Лёгкий световой рефлекс вдоль нижнего края
        bottom_glow = QLinearGradient(QPointF(rect.left(), rect.bottom() - 60), rect.bottomLeft())
        bottom_glow.setColorAt(0.0, QColor(255, 200, 230, 0))
        bottom_glow.setColorAt(1.0, QColor(255, 200, 235, 28))
        painter.fillRect(QRectF(rect.left(), rect.bottom() - 60, w, 60), bottom_glow)

        # 5. Стеклянная окантовка с переливом от светло-розового к прозрачному
        painter.setClipping(False)
        border_grad = QLinearGradient(rect.topLeft(), rect.bottomRight())
        border_grad.setColorAt(0.0, QColor(255, 228, 242, 185))
        border_grad.setColorAt(0.45, QColor(244, 114, 182, 120))
        border_grad.setColorAt(1.0, QColor(255, 210, 235, 150))

        painter.setPen(QPen(border_grad, 1.5))
        painter.setBrush(Qt.NoBrush)
        painter.drawRoundedRect(rect, radius, radius)


class HotkeyBridge(QObject):
    toggle_requested = Signal()


class HotkeyDialog(QDialog):
    captured = Signal(str)

    def __init__(self, current_hotkey: str, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Настройка бинда")
        self.setWindowFlags(Qt.Dialog | Qt.WindowStaysOnTopHint)
        self.setFixedSize(350, 160)
        self.setStyleSheet("""
            QDialog {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #35142b, stop:1 #220c1d);
                color: #fff1f7;
            }
            QLabel { color: #fce7f3; font-size: 13px; }
            QPushButton {
                background: rgba(244, 114, 182, 75);
                color: #ffffff;
                border: 1px solid rgba(255, 210, 235, 130);
                border-radius: 12px;
                padding: 7px 18px;
                font-weight: bold;
            }
            QPushButton:hover { background: rgba(244, 114, 182, 130); }
        """)

        self.result_hotkey = None
        self._hook = None

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 16)

        info = QLabel(
            f"Текущий бинд: [{current_hotkey.upper()}]\n\n"
            "Нажмите новую клавишу или комбинацию\n"
            "(например: F2, Alt+1, Ctrl+Q, Insert)..."
        )
        info.setAlignment(Qt.AlignCenter)
        layout.addWidget(info)

        cancel_btn = QPushButton("Отмена")
        cancel_btn.setCursor(Qt.PointingHandCursor)
        cancel_btn.clicked.connect(self.reject)
        layout.addWidget(cancel_btn, alignment=Qt.AlignCenter)

        self.captured.connect(self._finish_capture)
        self._hook = keyboard.hook(self._on_key_event)

    def _on_key_event(self, event):
        if event.event_type != "down":
            return
        name = (event.name or "").lower().strip()
        if not name or name in MODIFIERS or name == "esc":
            return

        if name in RU_TO_EN:
            name = RU_TO_EN[name]

        parts = []
        if keyboard.is_pressed("ctrl"):
            parts.append("ctrl")
        if keyboard.is_pressed("alt"):
            parts.append("alt")
        if keyboard.is_pressed("shift"):
            parts.append("shift")
        parts.append(name)

        combo = "+".join(parts)
        self._unhook()
        self.captured.emit(combo)

    def _finish_capture(self, combo: str):
        self.result_hotkey = combo
        self.accept()

    def _unhook(self):
        if self._hook is not None:
            try:
                keyboard.unhook(self._hook)
            except Exception:
                pass
            self._hook = None

    def closeEvent(self, event):
        self._unhook()
        super().closeEvent(event)

    def reject(self):
        self._unhook()
        super().reject()


class ArticleDialog(QDialog):
    def __init__(self, categories: list[str], article: dict | None = None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Редактировать статью" if article else "Новая статья")
        self.setWindowFlags(Qt.Dialog | Qt.WindowStaysOnTopHint)
        self.setFixedWidth(430)
        self.setStyleSheet("""
            QDialog {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #36142c, stop:1 #220b1d);
                color: #fff1f7;
            }
            QLabel { color: #f9a8d4; font-size: 12px; font-weight: bold; }
            QLineEdit, QComboBox, QTextEdit {
                background: rgba(255, 228, 242, 24);
                color: #ffffff;
                border: 1px solid rgba(244, 114, 182, 110);
                border-radius: 10px;
                padding: 7px 10px;
                font-size: 13px;
            }
            QLineEdit:focus, QComboBox:focus, QTextEdit:focus {
                border: 1px solid #f472b6;
                background: rgba(255, 228, 242, 36);
            }
            QComboBox QAbstractItemView {
                background: #2c1125;
                color: #fff1f7;
                selection-background-color: #db2777;
            }
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #f472b6, stop:1 #db2777);
                color: #ffffff;
                border: 1px solid rgba(255, 228, 242, 140);
                border-radius: 12px;
                padding: 8px 18px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #f9a8d4, stop:1 #ec4899);
            }
            QPushButton#cancelBtn {
                background: rgba(255, 228, 242, 24);
                color: #fbcfe8;
                border: 1px solid rgba(255, 210, 235, 70);
            }
            QPushButton#cancelBtn:hover { background: rgba(255, 228, 242, 45); }
        """)

        layout = QVBoxLayout(self)
        layout.setSpacing(8)
        layout.setContentsMargins(18, 18, 18, 18)

        layout.addWidget(QLabel("Категория (можно ввести свою):"))
        self.cat_box = QComboBox()
        self.cat_box.setEditable(True)
        self.cat_box.addItems(categories)
        layout.addWidget(self.cat_box)

        layout.addWidget(QLabel("Номер / Код (например, 17.1 УК):"))
        self.code_edit = QLineEdit()
        layout.addWidget(self.code_edit)

        layout.addWidget(QLabel("Название:"))
        self.title_edit = QLineEdit()
        layout.addWidget(self.title_edit)

        layout.addWidget(QLabel("Наказание / Пометка:"))
        self.punish_edit = QLineEdit()
        layout.addWidget(self.punish_edit)

        layout.addWidget(QLabel("Описание / Текст для зачитывания:"))
        self.desc_edit = QTextEdit()
        self.desc_edit.setFixedHeight(100)
        layout.addWidget(self.desc_edit)

        if article:
            self.cat_box.setCurrentText(article.get("category", "УК"))
            self.code_edit.setText(article.get("code", ""))
            self.title_edit.setText(article.get("title", ""))
            self.punish_edit.setText(article.get("punishment", ""))
            self.desc_edit.setPlainText(article.get("desc", ""))

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        cancel_btn = QPushButton("Отмена")
        cancel_btn.setObjectName("cancelBtn")
        cancel_btn.setCursor(Qt.PointingHandCursor)
        cancel_btn.clicked.connect(self.reject)

        save_btn = QPushButton("Сохранить")
        save_btn.setCursor(Qt.PointingHandCursor)
        save_btn.clicked.connect(self._validate_and_accept)

        btn_row.addWidget(cancel_btn)
        btn_row.addWidget(save_btn)
        layout.addLayout(btn_row)

    def _validate_and_accept(self):
        if not self.code_edit.text().strip() or not self.title_edit.text().strip():
            QMessageBox.warning(self, "Ошибка", "Заполните хотя бы код и название статьи.")
            return
        self.accept()

    def get_article(self) -> dict:
        return {
            "category": self.cat_box.currentText().strip() or "УК",
            "code": self.code_edit.text().strip(),
            "title": self.title_edit.text().strip(),
            "punishment": self.punish_edit.text().strip(),
            "desc": self.desc_edit.toPlainText().strip(),
        }


class ArticleCard(QFrame):
    copy_clicked = Signal(str)
    edit_requested = Signal(int)
    delete_requested = Signal(int)

    def __init__(self, index: int, article: dict):
        super().__init__()
        self.index = index
        self.article = article
        self.setObjectName("articleCard")
        self.setCursor(Qt.PointingHandCursor)

        c1, c2 = CATEGORY_COLORS.get(article.get("category", ""), ("#f472b6", "#db2777"))

        self.setStyleSheet("""
            QFrame#articleCard {
                background: qlineargradient(
                    x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(255, 224, 240, 34),
                    stop:1 rgba(244, 114, 182, 18)
                );
                border: 1px solid rgba(255, 214, 236, 78);
                border-radius: 15px;
            }
            QFrame#articleCard:hover {
                background: qlineargradient(
                    x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(255, 228, 244, 58),
                    stop:1 rgba(244, 114, 182, 36)
                );
                border: 1px solid rgba(255, 230, 245, 165);
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(5)

        top = QHBoxLayout()
        badge = QLabel(article["code"])
        badge.setStyleSheet(
            f"background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 {c1}, stop:1 {c2});"
            "color: #ffffff; border: 1px solid rgba(255, 240, 248, 120);"
            "border-radius: 9px; padding: 2px 9px; font-size: 11px; font-weight: bold;"
        )
        top.addWidget(badge)
        top.addStretch()

        if article.get("punishment"):
            punish = QLabel(article["punishment"])
            punish.setStyleSheet(
                "color: #fde68a; background: rgba(45, 12, 36, 95);"
                "border: 1px solid rgba(253, 230, 138, 65);"
                "border-radius: 8px; padding: 2px 8px; font-size: 11px; font-weight: bold;"
            )
            top.addWidget(punish)

        layout.addLayout(top)

        title = QLabel(article["title"])
        title.setWordWrap(True)
        title.setStyleSheet("color: #fff5fa; font-size: 13px; font-weight: bold; background: transparent;")
        layout.addWidget(title)

        if article.get("desc"):
            desc = QLabel(article["desc"])
            desc.setWordWrap(True)
            desc.setStyleSheet("color: rgba(252, 231, 243, 210); font-size: 12px; background: transparent;")
            layout.addWidget(desc)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            if self.article["code"].lower() == "миранда":
                text = self.article["desc"]
            else:
                text = f"{self.article['code']} — {self.article['title']}"
                if self.article.get("punishment"):
                    text += f" ({self.article['punishment']})"
            self.copy_clicked.emit(text)
        super().mousePressEvent(event)

    def contextMenuEvent(self, event):
        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu {
                background: #2f1227;
                color: #fff1f7;
                border: 1px solid rgba(244, 114, 182, 140);
                border-radius: 10px;
                padding: 4px;
            }
            QMenu::item { padding: 6px 16px; border-radius: 6px; }
            QMenu::item:selected { background: #db2777; }
        """)
        edit_act = menu.addAction("Редактировать")
        del_act = menu.addAction("Удалить")
        chosen = menu.exec(event.globalPos())
        if chosen == edit_act:
            self.edit_requested.emit(self.index)
        elif chosen == del_act:
            self.delete_requested.emit(self.index)


class OverlayApp(QWidget):
    def __init__(self):
        super().__init__()
        self.config = {**DEFAULT_CONFIG, **load_json(CONFIG_PATH, DEFAULT_CONFIG)}
        self.articles = load_json(ARTICLES_PATH, DEFAULT_ARTICLES)
        self.current_category = "Все"
        self.hotkey_handle = None
        self._drag_pos: QPoint | None = None

        self.app_icon = make_app_icon()
        self.setWindowIcon(self.app_icon)
        self.setWindowTitle("GTA 5 RP Helper — Pink Liquid")
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)

        self.resize(self.config["width"], self.config["height"])
        self._restore_position()
        self.setWindowOpacity(float(self.config["opacity"]))

        self._build_ui()
        self._setup_tray()

        self.bridge = HotkeyBridge()
        self.bridge.toggle_requested.connect(self.toggle_overlay)
        self._register_hotkey(self.config["hotkey"])

        self.refresh_tabs()
        self.render_articles()

    def _restore_position(self):
        screen = QApplication.primaryScreen().availableGeometry()
        x = self.config.get("x")
        y = self.config.get("y", 60)
        if x is None:
            x = max(20, screen.width() - self.width() - 30)
        self.move(int(x), int(y))

    def _build_ui(self):
        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(0, 0, 0, 0)

        self.container = LiquidGlassContainer(self)
        self.container.setStyleSheet("""
            QScrollBar:vertical {
                background: transparent;
                width: 7px;
                margin: 4px 2px 4px 0px;
            }
            QScrollBar::handle:vertical {
                background: rgba(249, 168, 212, 130);
                border-radius: 3px;
                min-height: 28px;
            }
            QScrollBar::handle:vertical:hover {
                background: rgba(249, 168, 212, 200);
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0px; }
            QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical { background: transparent; }

            QSlider::groove:horizontal {
                height: 5px;
                border-radius: 2px;
                background: rgba(255, 224, 240, 55);
            }
            QSlider::sub-page:horizontal {
                height: 5px;
                border-radius: 2px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #f9a8d4, stop:1 #ec4899);
            }
            QSlider::handle:horizontal {
                width: 13px;
                height: 13px;
                margin: -4px 0;
                border-radius: 6px;
                background: #fff1f7;
                border: 2px solid #f472b6;
            }
        """)
        root_layout.addWidget(self.container)

        main_layout = QVBoxLayout(self.container)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # --- Стеклянная шапка ---
        self.header = QFrame()
        self.header.setFixedHeight(48)
        self.header.setStyleSheet("""
            QFrame {
                background: qlineargradient(
                    x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(255, 228, 244, 42),
                    stop:1 rgba(255, 210, 236, 14)
                );
                border-top-left-radius: 22px;
                border-top-right-radius: 22px;
                border-bottom: 1px solid rgba(255, 214, 236, 65);
            }
        """)
        header_layout = QHBoxLayout(self.header)
        header_layout.setContentsMargins(16, 0, 12, 0)
        header_layout.setSpacing(7)

        title_lbl = QLabel("✦ ШПАРГАЛКА ГОС")
        title_lbl.setStyleSheet(
            "color: #fff1f7; font-size: 12px; font-weight: bold; "
            "letter-spacing: 0.5px; border: none; background: transparent;"
        )
        header_layout.addWidget(title_lbl)

        self.hotkey_btn = QPushButton(f"Бинд: {self.config['hotkey'].upper()}")
        self.hotkey_btn.setCursor(Qt.PointingHandCursor)
        self.hotkey_btn.setToolTip("Нажмите, чтобы сменить бинд")
        self.hotkey_btn.setStyleSheet("""
            QPushButton {
                background: rgba(244, 114, 182, 65);
                color: #ffe4f3;
                border: 1px solid rgba(255, 214, 236, 130);
                border-radius: 11px;
                padding: 3px 10px;
                font-size: 11px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: rgba(244, 114, 182, 135);
                color: #ffffff;
            }
        """)
        self.hotkey_btn.clicked.connect(self.change_hotkey)
        header_layout.addWidget(self.hotkey_btn)

        header_layout.addStretch()

        self.alpha_slider = QSlider(Qt.Horizontal)
        self.alpha_slider.setRange(35, 100)
        self.alpha_slider.setValue(int(float(self.config["opacity"]) * 100))
        self.alpha_slider.setFixedWidth(68)
        self.alpha_slider.setToolTip("Прозрачность окна")
        self.alpha_slider.valueChanged.connect(self._on_opacity_change)
        header_layout.addWidget(self.alpha_slider)

        add_btn = QPushButton("+")
        add_btn.setFixedSize(28, 28)
        add_btn.setCursor(Qt.PointingHandCursor)
        add_btn.setToolTip("Добавить статью")
        add_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #f9a8d4, stop:1 #ec4899);
                color: #ffffff;
                border: 1px solid rgba(255, 240, 248, 150);
                border-radius: 14px;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #fbcfe8, stop:1 #f472b6);
            }
        """)
        add_btn.clicked.connect(self.add_article)
        header_layout.addWidget(add_btn)

        hide_btn = QPushButton("✕")
        hide_btn.setFixedSize(28, 28)
        hide_btn.setCursor(Qt.PointingHandCursor)
        hide_btn.setToolTip("Свернуть (Esc)")
        hide_btn.setStyleSheet("""
            QPushButton {
                background: rgba(255, 224, 240, 25);
                color: #fbcfe8;
                border: 1px solid rgba(255, 214, 236, 70);
                border-radius: 14px;
                font-size: 12px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: rgba(244, 63, 94, 185);
                color: #ffffff;
                border-color: rgba(255, 220, 230, 150);
            }
        """)
        hide_btn.clicked.connect(self.hide_overlay)
        header_layout.addWidget(hide_btn)

        main_layout.addWidget(self.header)

        # --- Капсульный поиск ---
        search_wrap = QWidget()
        search_wrap.setStyleSheet("background: transparent;")
        search_layout = QVBoxLayout(search_wrap)
        search_layout.setContentsMargins(12, 10, 12, 8)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Поиск по номеру, статье или слову...")
        self.search_input.setClearButtonEnabled(True)
        self.search_input.setStyleSheet("""
            QLineEdit {
                background: rgba(255, 228, 244, 30);
                color: #ffffff;
                border: 1px solid rgba(255, 214, 236, 95);
                border-radius: 16px;
                padding: 8px 14px;
                font-size: 13px;
            }
            QLineEdit:focus {
                background: rgba(255, 228, 244, 46);
                border: 1px solid rgba(255, 230, 245, 195);
            }
        """)
        self.search_input.textChanged.connect(self.render_articles)
        search_layout.addWidget(self.search_input)
        main_layout.addWidget(search_wrap)

        # --- Капсульные вкладки категорий ---
        self.tabs_widget = QWidget()
        self.tabs_widget.setStyleSheet("background: transparent;")
        self.tabs_layout = QHBoxLayout(self.tabs_widget)
        self.tabs_layout.setContentsMargins(12, 0, 12, 10)
        self.tabs_layout.setSpacing(6)
        main_layout.addWidget(self.tabs_widget)

        # --- Список статей ---
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.NoFrame)
        self.scroll.setStyleSheet("background: transparent;")

        self.cards_container = QWidget()
        self.cards_container.setStyleSheet("background: transparent;")
        self.cards_layout = QVBoxLayout(self.cards_container)
        self.cards_layout.setContentsMargins(12, 0, 12, 12)
        self.cards_layout.setSpacing(8)
        self.cards_layout.addStretch()

        self.scroll.setWidget(self.cards_container)
        main_layout.addWidget(self.scroll, 1)

        # --- Стеклянный футер ---
        footer = QFrame()
        footer.setFixedHeight(32)
        footer.setStyleSheet("""
            QFrame {
                background: rgba(34, 11, 28, 95);
                border-bottom-left-radius: 22px;
                border-bottom-right-radius: 22px;
                border-top: 1px solid rgba(255, 214, 236, 55);
            }
        """)
        footer_layout = QHBoxLayout(footer)
        footer_layout.setContentsMargins(14, 0, 8, 0)

        self.status_lbl = QLabel("ЛКМ — копировать  •  ПКМ — изменить  •  Esc — скрыть")
        self.status_lbl.setStyleSheet(
            "color: rgba(251, 207, 232, 180); font-size: 11px; border: none; background: transparent;"
        )
        footer_layout.addWidget(self.status_lbl)
        footer_layout.addStretch()

        grip = QSizeGrip(self)
        grip.setFixedSize(16, 16)
        grip.setStyleSheet("background: transparent;")
        footer_layout.addWidget(grip, alignment=Qt.AlignBottom | Qt.AlignRight)

        main_layout.addWidget(footer)

    def _setup_tray(self):
        self.tray = QSystemTrayIcon(self.app_icon, self)
        self.tray.setToolTip(f"GTA 5 RP Helper [{self.config['hotkey'].upper()}]")

        menu = QMenu()
        act_toggle = QAction("Показать / Скрыть", self)
        act_toggle.triggered.connect(self.toggle_overlay)
        act_bind = QAction("Сменить бинд...", self)
        act_bind.triggered.connect(self.change_hotkey)
        act_add = QAction("Добавить статью...", self)
        act_add.triggered.connect(self.add_article)
        act_quit = QAction("Выход", self)
        act_quit.triggered.connect(self.quit_app)

        menu.addAction(act_toggle)
        menu.addAction(act_bind)
        menu.addAction(act_add)
        menu.addSeparator()
        menu.addAction(act_quit)

        self.tray.setContextMenu(menu)
        self.tray.activated.connect(self._on_tray_activated)
        self.tray.show()
        self.tray.showMessage(
            "GTA 5 RP Helper запущен",
            f"Нажмите [{self.config['hotkey'].upper()}], чтобы открыть шпаргалку.",
            QSystemTrayIcon.Information,
            3000,
        )

    def _on_tray_activated(self, reason):
        if reason == QSystemTrayIcon.Trigger:
            self.toggle_overlay()

    def _register_hotkey(self, hotkey: str) -> bool:
        if self.hotkey_handle is not None:
            try:
                keyboard.remove_hotkey(self.hotkey_handle)
            except Exception:
                pass
            self.hotkey_handle = None

        try:
            self.hotkey_handle = keyboard.add_hotkey(hotkey, self.bridge.toggle_requested.emit)
            self.config["hotkey"] = hotkey
            save_json(CONFIG_PATH, self.config)
            self.hotkey_btn.setText(f"Бинд: {hotkey.upper()}")
            if hasattr(self, "tray"):
                self.tray.setToolTip(f"GTA 5 RP Helper [{hotkey.upper()}]")
            return True
        except Exception as exc:
            QMessageBox.warning(self, "Ошибка бинда", f"Не удалось назначить клавишу '{hotkey}':\n{exc}")
            return False

    def change_hotkey(self):
        old_hotkey = self.config["hotkey"]
        if self.hotkey_handle is not None:
            try:
                keyboard.remove_hotkey(self.hotkey_handle)
            except Exception:
                pass
            self.hotkey_handle = None

        dlg = HotkeyDialog(old_hotkey, self)
        if dlg.exec() == QDialog.Accepted and dlg.result_hotkey:
            if not self._register_hotkey(dlg.result_hotkey):
                self._register_hotkey(old_hotkey)
            else:
                self._flash_status(f"Новый бинд установлен: {dlg.result_hotkey.upper()}", "#f9a8d4")
        else:
            self._register_hotkey(old_hotkey)

    def _get_categories(self) -> list[str]:
        seen = []
        for a in self.articles:
            cat = a.get("category", "УК")
            if cat not in seen:
                seen.append(cat)
        return seen or ["УК", "АК", "ДК", "ПК / Миранда"]

    def refresh_tabs(self):
        while self.tabs_layout.count():
            item = self.tabs_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        categories = ["Все"] + self._get_categories()
        if self.current_category not in categories:
            self.current_category = "Все"

        for cat in categories:
            btn = QPushButton(cat)
            btn.setCursor(Qt.PointingHandCursor)
            active = cat == self.current_category
            btn.setStyleSheet(
                """
                QPushButton {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #f472b6, stop:1 #db2777);
                    color: #ffffff;
                    border: 1px solid rgba(255, 240, 248, 175);
                    border-radius: 13px;
                    padding: 5px 12px;
                    font-size: 12px;
                    font-weight: bold;
                }
                """
                if active
                else """
                QPushButton {
                    background: rgba(255, 224, 240, 28);
                    color: #fce7f3;
                    border: 1px solid rgba(255, 214, 236, 70);
                    border-radius: 13px;
                    padding: 5px 12px;
                    font-size: 12px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background: rgba(255, 224, 240, 56);
                    border: 1px solid rgba(255, 224, 240, 130);
                }
                """
            )
            btn.clicked.connect(lambda checked=False, c=cat: self._select_category(c))
            self.tabs_layout.addWidget(btn)
        self.tabs_layout.addStretch()

    def _select_category(self, category: str):
        self.current_category = category
        self.refresh_tabs()
        self.render_articles()

    def render_articles(self):
        while self.cards_layout.count() > 1:
            item = self.cards_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        query = self.search_input.text().strip().lower()
        found = 0

        for idx, art in enumerate(self.articles):
            if self.current_category != "Все" and art.get("category") != self.current_category:
                continue

            haystack = f"{art.get('code', '')} {art.get('title', '')} {art.get('punishment', '')} {art.get('desc', '')}".lower()
            if query and query not in haystack:
                continue

            card = ArticleCard(idx, art)
            card.copy_clicked.connect(self._copy_text)
            card.edit_requested.connect(self.edit_article)
            card.delete_requested.connect(self.delete_article)
            self.cards_layout.insertWidget(self.cards_layout.count() - 1, card)
            found += 1

        if found == 0:
            empty = QLabel("Ничего не найдено")
            empty.setAlignment(Qt.AlignCenter)
            empty.setStyleSheet("color: rgba(252, 231, 243, 150); padding: 30px; font-size: 13px;")
            self.cards_layout.insertWidget(0, empty)

    def add_article(self):
        dlg = ArticleDialog(self._get_categories(), None, self)
        if dlg.exec() == QDialog.Accepted:
            self.articles.append(dlg.get_article())
            save_json(ARTICLES_PATH, self.articles)
            self.refresh_tabs()
            self.render_articles()
            self._flash_status("Статья добавлена ✦", "#fbcfe8")

    def edit_article(self, index: int):
        dlg = ArticleDialog(self._get_categories(), self.articles[index], self)
        if dlg.exec() == QDialog.Accepted:
            self.articles[index] = dlg.get_article()
            save_json(ARTICLES_PATH, self.articles)
            self.refresh_tabs()
            self.render_articles()
            self._flash_status("Статья обновлена ✦", "#f9a8d4")

    def delete_article(self, index: int):
        code = self.articles[index]["code"]
        reply = QMessageBox.question(
            self,
            "Удалить статью",
            f"Удалить '{code}' из базы?",
            QMessageBox.Yes | QMessageBox.No,
        )
        if reply == QMessageBox.Yes:
            self.articles.pop(index)
            save_json(ARTICLES_PATH, self.articles)
            self.refresh_tabs()
            self.render_articles()
            self._flash_status(f"Удалено: {code}", "#fda4af")

    def _copy_text(self, text: str):
        QApplication.clipboard().setText(text)
        self._flash_status("Скопировано в буфер обмена ✦", "#fde68a")

    def _flash_status(self, message: str, color: str):
        self.status_lbl.setText(message)
        self.status_lbl.setStyleSheet(
            f"color: {color}; font-size: 11px; font-weight: bold; border: none; background: transparent;"
        )
        QTimer.singleShot(
            2000,
            lambda: (
                self.status_lbl.setText("ЛКМ — копировать  •  ПКМ — изменить  •  Esc — скрыть"),
                self.status_lbl.setStyleSheet(
                    "color: rgba(251, 207, 232, 180); font-size: 11px; border: none; background: transparent;"
                ),
            ),
        )

    def _on_opacity_change(self, val: int):
        opacity = round(val / 100.0, 2)
        self.setWindowOpacity(opacity)
        self.config["opacity"] = opacity
        save_json(CONFIG_PATH, self.config)

    def _save_geometry(self):
        self.config["x"] = self.x()
        self.config["y"] = self.y()
        self.config["width"] = self.width()
        self.config["height"] = self.height()
        save_json(CONFIG_PATH, self.config)

    def show_overlay(self):
        self.container.start_liquid()
        self.show()
        self.raise_()
        self.activateWindow()
        self.search_input.setFocus()
        self.search_input.selectAll()

    def hide_overlay(self):
        self._save_geometry()
        self.container.stop_liquid()
        self.hide()

    def toggle_overlay(self):
        if self.isVisible():
            self.hide_overlay()
        else:
            self.show_overlay()

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape:
            self.hide_overlay()
        super().keyPressEvent(event)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton and self.header.geometry().contains(event.position().toPoint()):
            self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._drag_pos is not None and event.buttons() == Qt.LeftButton:
            self.move(event.globalPosition().toPoint() - self._drag_pos)
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if self._drag_pos is not None:
            self._drag_pos = None
            self._save_geometry()
        super().mouseReleaseEvent(event)

    def quit_app(self):
        self._save_geometry()
        self.container.stop_liquid()
        keyboard.unhook_all()
        self.tray.hide()
        QApplication.quit()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    app.setFont(QFont("Segoe UI", 10))
    window = OverlayApp()
    sys.exit(app.exec())