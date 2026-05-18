import sys
import os
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QFrame, QGridLayout, QScrollArea,
    QSizePolicy, QGraphicsDropShadowEffect, QTextEdit, QGraphicsOpacityEffect
)
from PyQt5.QtCore import (
    Qt, QSize, QRectF, QPropertyAnimation, QSequentialAnimationGroup,
    QParallelAnimationGroup, QEasingCurve, QTimer
)
from PyQt5.QtGui import (
    QFont, QColor, QPainter, QPen, QBrush, QIcon, QPixmap,
    QPainterPath, QLinearGradient, QRadialGradient, QFontDatabase,
    QConicalGradient
)
from PyQt5.QtSvg import QSvgRenderer


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")

COLORS = {
    "bg": "#E8ECF1",
    "card_bg": "#FFFFFF",
    "text_primary": "#1A2332",
    "text_secondary": "#5A6B7F",
    "text_muted": "#8E99A8",
    "border": "#DDE2E8",
    "card_blue": "#566294",
    "card_green": "#55B450",
    "card_olive": "#A3A23A",
    "card_purple": "#8E44AD",
    "bar_cyan": "#67BBD2",
    "bar_green": "#BDF1C1",
    "bar_yellow": "#E8E8B0",
    "bar_purple": "#D2B4DE",
}


def make_shadow(blur=20, offset_y=4, alpha=50):
    shadow = QGraphicsDropShadowEffect()
    shadow.setBlurRadius(blur)
    shadow.setOffset(0, offset_y)
    shadow.setColor(QColor(0, 0, 0, alpha))
    return shadow


def fade_in(widget, duration=500, delay=0):
    effect = QGraphicsOpacityEffect(widget)
    widget.setGraphicsEffect(effect)
    effect.setOpacity(0.0)
    anim = QPropertyAnimation(effect, b"opacity")
    anim.setDuration(duration)
    anim.setStartValue(0.0)
    anim.setEndValue(1.0)
    anim.setEasingCurve(QEasingCurve.OutCubic)
    QTimer.singleShot(delay, anim.start)
    widget._fade_anim = anim
    widget._fade_effect = effect


class ToggleSwitch(QWidget):
    def __init__(self, checked=True, parent=None):
        super().__init__(parent)
        self._checked = checked
        self.setFixedSize(48, 24)
        self.setCursor(Qt.PointingHandCursor)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        if self._checked:
            track_grad = QLinearGradient(0, 0, self.width(), 0)
            track_grad.setColorAt(0, QColor("#E74C3C"))
            track_grad.setColorAt(1, QColor("#FF6B6B"))
        else:
            track_grad = QLinearGradient(0, 0, self.width(), 0)
            track_grad.setColorAt(0, QColor("#B0B8C4"))
            track_grad.setColorAt(1, QColor("#C8CED6"))
        p.setBrush(QBrush(track_grad))
        p.setPen(Qt.NoPen)
        p.drawRoundedRect(0, 0, self.width(), self.height(), 12, 12)
        knob_x = self.width() - 21 if self._checked else 3
        p.setBrush(QBrush(QColor("#FFFFFF")))
        p.setPen(Qt.NoPen)
        p.drawEllipse(knob_x, 3, 18, 18)
        p.end()

    def mousePressEvent(self, event):
        self._checked = not self._checked
        self.update()


class CircularDiagram(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(200, 200)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w = self.width()
        h = self.height()
        size = min(w, h) - 30
        x = (w - size) // 2
        y = (h - size) // 2
        bg_pen = QPen(QColor("#E8ECF1"), 12)
        bg_pen.setCapStyle(Qt.RoundCap)
        p.setPen(bg_pen)
        p.setBrush(Qt.NoBrush)
        p.drawEllipse(x, y, size, size)
        segments = [
            (90, 100, QColor("#4A7CFF")),
            (190, 70, QColor("#22C55E")),
            (260, 50, QColor("#EF4444")),
            (310, 35, QColor("#F59E0B")),
            (345, 105, QColor("#8B5CF6")),
        ]
        for start, span, color in segments:
            pen = QPen(color, 14)
            pen.setCapStyle(Qt.RoundCap)
            p.setPen(pen)
            p.drawArc(x + 2, y + 2, size - 4, size - 4, start * 16, span * 16)
        p.setPen(QColor(COLORS["text_primary"]))
        font = QFont("Segoe UI", 18)
        font.setBold(True)
        p.setFont(font)
        p.drawText(QRectF(x, y - 8, size, size), Qt.AlignCenter, "0%")
        p.setPen(QColor(COLORS["text_muted"]))
        small_font = QFont("Segoe UI", 8)
        p.setFont(small_font)
        p.drawText(QRectF(x, y + 14, size, size), Qt.AlignCenter, "\u0438\u0441\u043f\u043e\u043b\u044c\u0437\u043e\u0432\u0430\u043d\u043e")
        p.end()


class DataCard(QFrame):
    def __init__(self, title, color, bar_color, value1="0", value2="0 ГБ",
                 label2=None, trend="+0%", trend_positive=True, extra_info="",
                 parent=None):
        super().__init__(parent)
        self.setObjectName("DataCard")
        self.setMinimumSize(200, 180)
        self.setMaximumHeight(200)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setStyleSheet(f"""
            #DataCard {{
                background-color: {color};
                border-radius: 16px;
                border: 1px solid rgba(0, 0, 0, 0.1);
            }}
        """)
        self.setGraphicsEffect(make_shadow(24, 6, 50))
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(8)
        top_row = QHBoxLayout()
        title_label = QLabel(title)
        title_label.setFont(QFont("Segoe UI", 10, QFont.Bold))
        title_label.setStyleSheet("color: #2C3E50; background: transparent; border: none;")
        top_row.addWidget(title_label)
        trend_label = QLabel(trend)
        trend_label.setFont(QFont("Segoe UI", 9, QFont.Bold))
        trend_color = "#FFFFFF" if trend_positive else "#FFD0D0"
        trend_bg = "rgba(255,255,255,0.3)" if trend_positive else "rgba(255,0,0,0.2)"
        trend_label.setStyleSheet(f"""
            color: {trend_color}; background: {trend_bg};
            border: none; border-radius: 8px; padding: 2px 8px;
        """)
        trend_label.setAlignment(Qt.AlignCenter)
        top_row.addWidget(trend_label)
        layout.addLayout(top_row)
        bar1 = QFrame()
        bar1.setFixedHeight(30)
        bar1.setStyleSheet(f"""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 {bar_color}, stop:1 rgba(255,255,255,0.4));
            border-radius: 15px; border: 1px solid rgba(0, 0, 0, 0.08);
        """)
        bar1_layout = QHBoxLayout(bar1)
        bar1_layout.setContentsMargins(14, 0, 14, 0)
        val1_label = QLabel(value1)
        val1_label.setFont(QFont("Segoe UI", 12, QFont.Bold))
        val1_label.setStyleSheet("color: #2C3E50; background: transparent; border: none;")
        bar1_layout.addWidget(val1_label)
        layout.addWidget(bar1)
        bar2 = QFrame()
        bar2.setFixedHeight(30)
        bar2.setStyleSheet(f"""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 {bar_color}, stop:1 rgba(255,255,255,0.4));
            border-radius: 15px; border: 1px solid rgba(0, 0, 0, 0.08);
        """)
        bar2_layout = QHBoxLayout(bar2)
        bar2_layout.setContentsMargins(14, 0, 14, 0)
        display_text = label2 if label2 else value2
        val2_label = QLabel(display_text)
        val2_label.setFont(QFont("Segoe UI", 12, QFont.Bold))
        val2_label.setStyleSheet("color: #2C3E50; background: transparent; border: none;")
        bar2_layout.addWidget(val2_label)
        layout.addWidget(bar2)
        if extra_info:
            info_label = QLabel(extra_info)
            info_label.setFont(QFont("Segoe UI", 8))
            info_label.setStyleSheet("color: rgba(255,255,255,0.7); background: transparent; border: none;")
            info_label.setAlignment(Qt.AlignRight)
            layout.addWidget(info_label)


class SettingsPanel(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("SettingsPanel")
        self.setStyleSheet("""
            #SettingsPanel {
                background-color: #FFFFFF;
                border-radius: 14px;
                border: 1px solid #DDE2E8;
            }
        """)
        self.setGraphicsEffect(make_shadow(18, 4, 35))
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(6)
        header = QLabel("⚙  Внутренние настройки")
        header.setFont(QFont("Segoe UI", 12, QFont.Bold))
        header.setStyleSheet("color: #1A2332; border: none;")
        header.setAlignment(Qt.AlignLeft)
        layout.addWidget(header)
        settings = [
            ("🔒", "Secure Boot:", "Защита загрузки системы", True),
            ("🛡️", "TPM:", "Модуль доверенной платформы", True),
            ("📟", "Chassis Intrusion:", "Обнаружение вскрытия корпуса", True),
        ]
        for icon, name, desc, checked in settings:
            setting_frame = QFrame()
            setting_frame.setStyleSheet("""
                background-color: #FEF2F2;
                border-radius: 10px;
                border: 1px solid #FECACA;
            """)
            setting_layout = QHBoxLayout(setting_frame)
            setting_layout.setContentsMargins(10, 8, 10, 8)
            icon_label = QLabel(icon)
            icon_label.setFont(QFont("Segoe UI", 14))
            icon_label.setFixedWidth(28)
            icon_label.setStyleSheet("background: transparent; border: none;")
            setting_layout.addWidget(icon_label)
            text_col = QVBoxLayout()
            text_col.setSpacing(1)
            name_label = QLabel(name)
            name_label.setFont(QFont("Segoe UI", 10, QFont.Bold))
            name_label.setStyleSheet("color: #1A2332; background: transparent; border: none;")
            text_col.addWidget(name_label)
            desc_label = QLabel(desc)
            desc_label.setFont(QFont("Segoe UI", 7))
            desc_label.setStyleSheet("color: #8E99A8; background: transparent; border: none;")
            text_col.addWidget(desc_label)
            setting_layout.addLayout(text_col)
            setting_layout.addStretch()
            toggle = ToggleSwitch(checked)
            setting_layout.addWidget(toggle)
            layout.addWidget(setting_frame)


class EventLog(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("EventLog")
        self.setStyleSheet("""
            #EventLog {
                background-color: #FFFFFF;
                border-radius: 14px;
                border: 1px solid #DDE2E8;
            }
        """)
        self.setGraphicsEffect(make_shadow(18, 4, 35))
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        header = QLabel("  📋  Журнал событий")
        header.setFixedHeight(44)
        header.setFont(QFont("Segoe UI", 13, QFont.Bold))
        header.setStyleSheet("""
            color: #FFFFFF;
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 #4A8C5C, stop:1 #6BAF7B);
            border-top-left-radius: 14px;
            border-top-right-radius: 14px;
            border-bottom-left-radius: 0px;
            border-bottom-right-radius: 0px;
            padding-left: 12px;
        """)
        header.setAlignment(Qt.AlignVCenter | Qt.AlignLeft)
        layout.addWidget(header)
        events_widget = QWidget()
        events_widget.setStyleSheet("background: #FFFFFF; border: none;")
        events_layout = QVBoxLayout(events_widget)
        events_layout.setContentsMargins(12, 10, 12, 10)
        events_layout.setSpacing(6)
        events_data = [
            ("Успех", "#22C55E", "#F0FDF4", "Шифрование завершено — AES-256, 2.4 ГБ"),
            ("Инфо", "#4A7CFF", "#EFF6FF", "Подключён новый USB-токен SafeNet 5110"),
            ("Внимание", "#F59E0B", "#FFFBEB", "Срок действия ключа RSA-2048 истекает через 7 дней"),
            ("Угроза", "#EF4444", "#FEF2F2", "Обнаружена попытка несанкционированного доступа"),
            ("Успех", "#22C55E", "#F0FDF4", "Резервное копирование ключей выполнено"),
            ("Инфо", "#4A7CFF", "#EFF6FF", "Обновление модуля TPM до версии 2.0.4"),
            ("Внимание", "#F59E0B", "#FFFBEB", "Высокая нагрузка на модуль дешифрования"),
        ]
        for tag, tag_color, bg_color, text in events_data:
            row = QFrame()
            row.setStyleSheet(f"""
                background-color: {bg_color};
                border-radius: 8px;
                border: 1px solid rgba(0,0,0,0.04);
            """)
            row_layout = QHBoxLayout(row)
            row_layout.setContentsMargins(10, 6, 10, 6)
            badge = QLabel(tag)
            badge.setFont(QFont("Segoe UI", 8, QFont.Bold))
            badge.setFixedWidth(70)
            badge.setAlignment(Qt.AlignCenter)
            badge.setStyleSheet(f"""
                color: #FFFFFF; background-color: {tag_color};
                border-radius: 6px; padding: 3px 6px; border: none;
            """)
            row_layout.addWidget(badge)
            msg = QLabel(text)
            msg.setFont(QFont("Segoe UI", 9))
            msg.setStyleSheet("color: #1A2332; background: transparent; border: none;")
            msg.setWordWrap(True)
            row_layout.addWidget(msg, 1)
            time_label = QLabel("09:41")
            time_label.setFont(QFont("Segoe UI", 8))
            time_label.setStyleSheet("color: #8E99A8; background: transparent; border: none;")
            row_layout.addWidget(time_label)
            events_layout.addWidget(row)
        events_layout.addStretch()
        scroll = QScrollArea()
        scroll.setWidget(events_widget)
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("""
            QScrollArea { border: none; background: #FFFFFF;
                border-bottom-left-radius: 14px; border-bottom-right-radius: 14px; }
            QScrollBar:vertical { background: #F1F3F5; width: 6px; border-radius: 3px; }
            QScrollBar::handle:vertical { background: #C8CED6; border-radius: 3px; min-height: 30px; }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0px; }
        """)
        layout.addWidget(scroll)


class KeyTypesPanel(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("KeyTypesPanel")
        self.setStyleSheet("""
            #KeyTypesPanel {
                background-color: #FFFFFF;
                border-radius: 14px;
                border: 1px solid #DDE2E8;
            }
        """)
        self.setGraphicsEffect(make_shadow(18, 4, 35))
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(8)
        header = QLabel("🔑  Типы ключей")
        header.setFont(QFont("Segoe UI", 12, QFont.Bold))
        header.setStyleSheet("color: #1A2332; background: transparent; border: none;")
        layout.addWidget(header)
        grid = QGridLayout()
        grid.setSpacing(8)
        keys = [
            ("🔐", "RSA", "#4A7CFF", "#EFF6FF"),
            ("🔏", "AES", "#22C55E", "#F0FDF4"),
            ("🗝️", "ECC", "#F59E0B", "#FFFBEB"),
            ("🔓", "DES", "#8B5CF6", "#F5F3FF"),
            ("🛡️", "HMAC", "#06B6D4", "#ECFEFF"),
            ("⚡", "ChaCha", "#EF4444", "#FEF2F2"),
        ]
        for i, (icon, name, accent, bg) in enumerate(keys):
            card = QFrame()
            card.setStyleSheet(f"""
                background-color: {bg};
                border-radius: 10px;
                border: 1px solid rgba(0,0,0,0.06);
            """)
            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(8, 8, 8, 8)
            card_layout.setSpacing(2)
            card_layout.setAlignment(Qt.AlignCenter)
            icon_lbl = QLabel(icon)
            icon_lbl.setFont(QFont("Segoe UI", 18))
            icon_lbl.setAlignment(Qt.AlignCenter)
            icon_lbl.setStyleSheet("background: transparent; border: none;")
            card_layout.addWidget(icon_lbl)
            name_lbl = QLabel(name)
            name_lbl.setFont(QFont("Segoe UI", 9, QFont.Bold))
            name_lbl.setAlignment(Qt.AlignCenter)
            name_lbl.setStyleSheet(f"color: {accent}; background: transparent; border: none;")
            card_layout.addWidget(name_lbl)
            row = i // 3
            col = i % 3
            grid.addWidget(card, row, col)
        layout.addLayout(grid)


class DiagramPanel(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("DiagramPanel")
        self.setStyleSheet("""
            #DiagramPanel {
                background-color: #FFFFFF;
                border-radius: 14px;
                border: 1px solid #DDE2E8;
            }
        """)
        self.setGraphicsEffect(make_shadow(18, 4, 35))
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)
        header = QLabel("📊  Диаграмма данных")
        header.setFont(QFont("Segoe UI", 12, QFont.Bold))
        header.setStyleSheet("color: #1A2332; border: none;")
        header.setAlignment(Qt.AlignLeft)
        layout.addWidget(header)
        self.diagram = CircularDiagram()
        layout.addWidget(self.diagram, alignment=Qt.AlignCenter)
        legend_items = [
            ("Шифрование", "#4A7CFF"),
            ("Дешифрование", "#22C55E"),
            ("Угрозы", "#EF4444"),
            ("Ключи", "#F59E0B"),
            ("Прочее", "#8B5CF6"),
        ]
        legend_grid = QGridLayout()
        legend_grid.setSpacing(4)
        for i, (name, color) in enumerate(legend_items):
            row_layout = QHBoxLayout()
            row_layout.setSpacing(4)
            dot = QLabel("●")
            dot.setFont(QFont("Segoe UI", 8))
            dot.setStyleSheet(f"color: {color}; background: transparent; border: none;")
            dot.setFixedWidth(12)
            row_layout.addWidget(dot)
            lbl = QLabel(name)
            lbl.setFont(QFont("Segoe UI", 8))
            lbl.setStyleSheet("color: #5A6B7F; background: transparent; border: none;")
            row_layout.addWidget(lbl)
            row_layout.addStretch()
            r = i // 2
            c = i % 2
            legend_grid.addLayout(row_layout, r, c)
        layout.addLayout(legend_grid)


class LogoWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(60, 70)
        self._renderer = QSvgRenderer(os.path.join(ASSETS_DIR, "logo.svg"))

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        if self._renderer.isValid():
            self._renderer.render(p, QRectF(0, 0, 60, 70))
        p.end()


class AdventureApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Adventure")
        self.setMinimumSize(1100, 750)
        self.resize(1280, 850)
        icon_path = os.path.join(ASSETS_DIR, "logo.svg")
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))
        central = QWidget()
        self.setCentralWidget(central)
        central.setStyleSheet(f"background-color: {COLORS['bg']};")
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet(f"""
            QScrollArea {{
                border: none;
                background-color: {COLORS['bg']};
            }}
            QScrollBar:vertical {{
                background: #E8ECF1; width: 8px; border-radius: 4px;
            }}
            QScrollBar::handle:vertical {{
                background: #B0B8C4; border-radius: 4px; min-height: 30px;
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0px;
            }}
        """)
        main_layout.addWidget(scroll)
        content = QWidget()
        content.setStyleSheet(f"background-color: {COLORS['bg']};")
        scroll.setWidget(content)
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(24, 16, 24, 16)
        content_layout.setSpacing(20)

        # === TOP BAR ===
        top_bar = QHBoxLayout()
        top_bar.setSpacing(16)
        logo_path = os.path.join(ASSETS_DIR, "logo.svg")
        if os.path.exists(logo_path):
            logo_widget = LogoWidget()
            top_bar.addWidget(logo_widget)
        else:
            logo_placeholder = QLabel("Adventure")
            logo_placeholder.setFont(QFont("Segoe UI", 14, QFont.Bold))
            logo_placeholder.setStyleSheet(f"color: {COLORS['text_primary']};")
            top_bar.addWidget(logo_placeholder)
        top_bar.addSpacing(12)
        search_frame = QFrame()
        search_frame.setObjectName("SearchFrame")
        search_frame.setStyleSheet(f"""
            #SearchFrame {{
                background-color: #FFFFFF;
                border-radius: 22px;
                border: 1px solid {COLORS['border']};
            }}
        """)
        search_frame.setGraphicsEffect(make_shadow(10, 2, 25))
        search_layout = QHBoxLayout(search_frame)
        search_layout.setContentsMargins(16, 6, 16, 6)
        search_icon = QLabel("🔍")
        search_icon.setFont(QFont("Segoe UI", 14))
        search_icon.setStyleSheet("border: none; background: transparent;")
        search_layout.addWidget(search_icon)
        search_input = QLineEdit()
        search_input.setPlaceholderText("Поиск:")
        search_input.setFont(QFont("Segoe UI", 13))
        search_input.setStyleSheet(f"""
            QLineEdit {{
                border: none; background: transparent;
                color: {COLORS['text_primary']}; padding: 4px;
            }}
        """)
        search_layout.addWidget(search_input)
        search_frame.setFixedHeight(44)
        top_bar.addWidget(search_frame, 1)
        top_bar.addSpacing(12)
        menu_btn = QPushButton("☰")
        menu_btn.setFixedSize(44, 44)
        menu_btn.setFont(QFont("Segoe UI", 20))
        menu_btn.setCursor(Qt.PointingHandCursor)
        menu_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: #FFFFFF;
                color: {COLORS['text_primary']};
                border: 1px solid {COLORS['border']};
                border-radius: 22px;
            }}
            QPushButton:hover {{
                background-color: #F1F3F5;
            }}
        """)
        top_bar.addWidget(menu_btn)
        content_layout.addLayout(top_bar)

        # === DATA CARDS ===
        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(16)
        card_encrypted = DataCard(
            "Зашифрованных данных:",
            COLORS["card_blue"], COLORS["bar_cyan"],
            trend="+2.3%", trend_positive=True,
            extra_info="Последнее: 2 мин. назад"
        )
        card_decrypted = DataCard(
            "Дешифрованных данных",
            COLORS["card_green"], COLORS["bar_green"],
            trend="+1.1%", trend_positive=True,
            extra_info="Последнее: 5 мин. назад"
        )
        card_threats = DataCard(
            "Перехваченных угроз",
            COLORS["card_olive"], COLORS["bar_yellow"],
            trend="-0.5%", trend_positive=False,
            extra_info="За последний час"
        )
        card_keys = DataCard(
            "Активных ключей",
            COLORS["card_purple"], COLORS["bar_purple"],
            value1="0", label2="Исп:",
            trend="+4", trend_positive=True,
            extra_info="RSA, AES, ECC"
        )
        cards_layout.addWidget(card_encrypted)
        cards_layout.addWidget(card_decrypted)
        cards_layout.addWidget(card_threats)
        cards_layout.addWidget(card_keys)
        content_layout.addLayout(cards_layout)

        # === BOTTOM SECTION ===
        bottom_layout = QHBoxLayout()
        bottom_layout.setSpacing(16)
        left_col = QVBoxLayout()
        left_col.setSpacing(16)
        settings_panel = SettingsPanel()
        settings_panel.setMaximumWidth(280)
        left_col.addWidget(settings_panel)
        key_types = KeyTypesPanel()
        key_types.setMaximumWidth(280)
        key_types.setMinimumHeight(180)
        left_col.addWidget(key_types)
        bottom_layout.addLayout(left_col)
        event_log = EventLog()
        event_log.setMinimumHeight(350)
        bottom_layout.addWidget(event_log, 2)
        diagram_panel = DiagramPanel()
        diagram_panel.setMinimumWidth(260)
        diagram_panel.setMaximumWidth(320)
        bottom_layout.addWidget(diagram_panel)
        content_layout.addLayout(bottom_layout)

        # === FOOTER ===
        footer = QLabel("2026 © Все права защищены")
        footer.setFont(QFont("Segoe UI", 10))
        footer.setStyleSheet(f"color: {COLORS['text_muted']};")
        footer.setAlignment(Qt.AlignCenter)
        content_layout.addWidget(footer)

        # === ANIMATIONS ===
        self._animatable = []
        for i, card in enumerate([card_encrypted, card_decrypted, card_threats, card_keys]):
            fade_in(card, duration=400, delay=100 + i * 80)
            self._animatable.append(card)
        fade_in(settings_panel, duration=500, delay=500)
        fade_in(key_types, duration=500, delay=600)
        fade_in(event_log, duration=500, delay=550)
        fade_in(diagram_panel, duration=500, delay=650)
        self._animatable.extend([settings_panel, key_types, event_log, diagram_panel])


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    window = AdventureApp()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
