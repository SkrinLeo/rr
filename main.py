import sys
import os
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QFrame, QGridLayout, QScrollArea,
    QSizePolicy, QGraphicsDropShadowEffect, QTextEdit
)
from PyQt5.QtCore import Qt, QSize, QRectF
from PyQt5.QtGui import (
    QFont, QColor, QPainter, QPen, QBrush, QIcon, QPixmap,
    QPainterPath, QLinearGradient, QRadialGradient, QFontDatabase
)
from PyQt5.QtSvg import QSvgRenderer


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")


class ToggleSwitch(QWidget):
    def __init__(self, checked=True, parent=None):
        super().__init__(parent)
        self._checked = checked
        self.setFixedSize(52, 26)
        self.setCursor(Qt.PointingHandCursor)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)

        if self._checked:
            track_color = QColor("#E74C3C")
            knob_color = QColor("#FFFFFF")
        else:
            track_color = QColor("#95A5A6")
            knob_color = QColor("#FFFFFF")

        p.setBrush(QBrush(track_color))
        p.setPen(Qt.NoPen)
        p.drawRoundedRect(0, 0, self.width(), self.height(), 13, 13)

        knob_x = self.width() - 23 if self._checked else 3
        p.setBrush(QBrush(knob_color))
        shadow = QColor(0, 0, 0, 40)
        p.setPen(QPen(shadow, 1))
        p.drawEllipse(knob_x, 3, 20, 20)
        p.end()

    def mousePressEvent(self, event):
        self._checked = not self._checked
        self.update()


class CircularDiagram(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(220, 220)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)

        w = self.width()
        h = self.height()
        size = min(w, h) - 20
        x = (w - size) // 2
        y = (h - size) // 2

        gradient = QRadialGradient(w / 2, h / 2, size / 2)
        gradient.setColorAt(0, QColor(255, 255, 255, 30))
        gradient.setColorAt(1, QColor(255, 255, 255, 0))
        p.setBrush(QBrush(gradient))
        p.setPen(Qt.NoPen)
        p.drawEllipse(x - 5, y - 5, size + 10, size + 10)

        pen = QPen(QColor("#2C3E6B"), 6)
        pen.setCapStyle(Qt.RoundCap)
        p.setPen(pen)
        p.setBrush(Qt.NoBrush)
        p.drawEllipse(x, y, size, size)

        segments = [
            (0, 90, QColor("#3498DB")),
            (90, 60, QColor("#55B450")),
            (150, 45, QColor("#E74C3C")),
            (195, 30, QColor("#F39C12")),
            (225, 135, QColor("#9B59B6")),
        ]

        for start, span, color in segments:
            pen = QPen(color, 8)
            pen.setCapStyle(Qt.RoundCap)
            p.setPen(pen)
            p.drawArc(x + 4, y + 4, size - 8, size - 8, start * 16, span * 16)

        p.setPen(QColor("#2C3E50"))
        font = QFont("Segoe UI", 10)
        font.setBold(True)
        p.setFont(font)
        p.drawText(QRectF(x, y, size, size), Qt.AlignCenter, "0%")

        p.end()


class DataCard(QFrame):
    def __init__(self, title, color, bar_color, value1="0", value2="0 \u0413\u0411",
                 label2=None, parent=None):
        super().__init__(parent)
        self.setObjectName("DataCard")
        self.setMinimumSize(200, 160)
        self.setMaximumHeight(180)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

        self.setStyleSheet(f"""
            #DataCard {{
                background-color: {color};
                border-radius: 18px;
                border: 1px solid rgba(122, 99, 99, 0.2);
            }}
        """)

        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setOffset(0, 4)
        shadow.setColor(QColor(0, 0, 0, 60))
        self.setGraphicsEffect(shadow)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(10)

        title_label = QLabel(title)
        title_label.setFont(QFont("Segoe UI", 11, QFont.Bold))
        title_label.setStyleSheet("color: #2C3E50; background: transparent; border: none;")
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)

        bar1 = QFrame()
        bar1.setFixedHeight(32)
        bar1.setStyleSheet(f"""
            background-color: {bar_color};
            border-radius: 16px;
            border: 1px solid rgba(122, 99, 99, 0.2);
        """)
        bar1_layout = QHBoxLayout(bar1)
        bar1_layout.setContentsMargins(14, 0, 14, 0)
        val1_label = QLabel(value1)
        val1_label.setFont(QFont("Segoe UI", 12, QFont.Bold))
        val1_label.setStyleSheet("color: #2C3E50; background: transparent; border: none;")
        bar1_layout.addWidget(val1_label)
        layout.addWidget(bar1)

        bar2 = QFrame()
        bar2.setFixedHeight(32)
        bar2.setStyleSheet(f"""
            background-color: {bar_color};
            border-radius: 16px;
            border: 1px solid rgba(122, 99, 99, 0.2);
        """)
        bar2_layout = QHBoxLayout(bar2)
        bar2_layout.setContentsMargins(14, 0, 14, 0)
        display_text = label2 if label2 else value2
        val2_label = QLabel(display_text)
        val2_label.setFont(QFont("Segoe UI", 12, QFont.Bold))
        val2_label.setStyleSheet("color: #2C3E50; background: transparent; border: none;")
        bar2_layout.addWidget(val2_label)
        layout.addWidget(bar2)


class SettingsPanel(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("SettingsPanel")
        self.setStyleSheet("""
            #SettingsPanel {
                background-color: #FFFFFF;
                border-radius: 14px;
                border: 1px solid #D5D8DC;
            }
        """)

        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(15)
        shadow.setOffset(0, 3)
        shadow.setColor(QColor(0, 0, 0, 40))
        self.setGraphicsEffect(shadow)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(8)

        header = QLabel("\u0412\u043d\u0443\u0442\u0440\u0435\u043d\u043d\u0438\u0435 \u043d\u0430\u0441\u0442\u0440\u043e\u0439\u043a\u0438")
        header.setFont(QFont("Segoe UI", 12, QFont.Bold))
        header.setStyleSheet("color: #2C3E50; border: none;")
        header.setAlignment(Qt.AlignCenter)
        layout.addWidget(header)

        settings = [
            ("Secure Boot:", True),
            ("TPM:", True),
            ("Chassis Intrusion:", True),
        ]

        for name, checked in settings:
            row = QHBoxLayout()
            row.setContentsMargins(0, 4, 0, 4)

            setting_frame = QFrame()
            setting_frame.setStyleSheet("""
                background-color: #FDEDEC;
                border-radius: 8px;
                border: 1px solid #F5B7B1;
            """)
            setting_layout = QHBoxLayout(setting_frame)
            setting_layout.setContentsMargins(12, 6, 12, 6)

            label = QLabel(name)
            label.setFont(QFont("Segoe UI", 10, QFont.Bold))
            label.setStyleSheet("color: #2C3E50; background: transparent; border: none;")
            setting_layout.addWidget(label)
            setting_layout.addStretch()

            toggle = ToggleSwitch(checked)
            setting_layout.addWidget(toggle)

            row.addWidget(setting_frame)
            layout.addLayout(row)


class EventLog(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("EventLog")
        self.setStyleSheet("""
            #EventLog {
                background-color: #F8F9FA;
                border-radius: 14px;
                border: 1px solid #D5D8DC;
            }
        """)

        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(15)
        shadow.setOffset(0, 3)
        shadow.setColor(QColor(0, 0, 0, 40))
        self.setGraphicsEffect(shadow)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        header = QLabel("\u0416\u0443\u0440\u043d\u0430\u043b \u0441\u043e\u0431\u044b\u0442\u0438\u0439:")
        header.setFixedHeight(42)
        header.setFont(QFont("Segoe UI", 13, QFont.Bold))
        header.setStyleSheet("""
            color: #FFFFFF;
            background-color: #6B8E6B;
            border-top-left-radius: 14px;
            border-top-right-radius: 14px;
            border-bottom-left-radius: 0px;
            border-bottom-right-radius: 0px;
            padding-left: 16px;
        """)
        header.setAlignment(Qt.AlignVCenter | Qt.AlignLeft)
        layout.addWidget(header)

        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setStyleSheet("""
            QTextEdit {
                background-color: #FFFFFF;
                border: none;
                border-bottom-left-radius: 14px;
                border-bottom-right-radius: 14px;
                padding: 12px;
                color: #2C3E50;
                font-family: 'Consolas', 'Courier New', monospace;
                font-size: 11px;
            }
        """)
        self.log_text.setPlaceholderText(
            "\u0421\u043e\u0431\u044b\u0442\u0438\u044f \u0431\u0443\u0434\u0443\u0442 \u043e\u0442\u043e\u0431\u0440\u0430\u0436\u0430\u0442\u044c\u0441\u044f \u0437\u0434\u0435\u0441\u044c..."
        )
        layout.addWidget(self.log_text)


class KeyTypesPanel(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("KeyTypesPanel")
        self.setStyleSheet("""
            #KeyTypesPanel {
                background-color: #BDC3C7;
                border-radius: 14px;
                border: 1px solid #A6ACAF;
            }
        """)

        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(15)
        shadow.setOffset(0, 3)
        shadow.setColor(QColor(0, 0, 0, 40))
        self.setGraphicsEffect(shadow)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)

        header = QLabel("\u0422\u0438\u043f\u044b \u043a\u043b\u044e\u0447\u0435\u0439:")
        header.setFont(QFont("Segoe UI", 13, QFont.Bold))
        header.setStyleSheet("color: #2C3E50; background: transparent; border: none;")
        layout.addWidget(header)
        layout.addStretch()


class DiagramPanel(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("DiagramPanel")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(8)

        self.diagram = CircularDiagram()
        layout.addWidget(self.diagram, alignment=Qt.AlignCenter)

        label = QLabel("\u0414\u0438\u0430\u0433\u0440\u0430\u043c\u043c\u0430 \u0434\u0430\u043d\u043d\u044b\u0445")
        label.setFont(QFont("Segoe UI", 13, QFont.Bold))
        label.setStyleSheet("color: #2C3E50;")
        label.setAlignment(Qt.AlignCenter)
        layout.addWidget(label)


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
        self.resize(1280, 800)

        icon_path = os.path.join(ASSETS_DIR, "logo.svg")
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))

        central = QWidget()
        self.setCentralWidget(central)
        central.setStyleSheet("background-color: #C1C1C1;")

        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: #C1C1C1;
            }
            QScrollBar:vertical {
                background: #D5D8DC;
                width: 10px;
                border-radius: 5px;
            }
            QScrollBar::handle:vertical {
                background: #95A5A6;
                border-radius: 5px;
                min-height: 30px;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
            }
        """)
        main_layout.addWidget(scroll)

        content = QWidget()
        content.setStyleSheet("background-color: #C1C1C1;")
        scroll.setWidget(content)

        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(20, 16, 20, 16)
        content_layout.setSpacing(20)

        # === TOP BAR ===
        top_bar = QHBoxLayout()
        top_bar.setSpacing(16)

        logo_container = QHBoxLayout()
        logo_container.setSpacing(0)

        logo_path = os.path.join(ASSETS_DIR, "logo.svg")
        if os.path.exists(logo_path):
            logo_widget = LogoWidget()
            logo_container.addWidget(logo_widget)
        else:
            logo_placeholder = QLabel("Adventure")
            logo_placeholder.setFont(QFont("Segoe UI", 14, QFont.Bold))
            logo_placeholder.setStyleSheet("color: #2C3E50;")
            logo_container.addWidget(logo_placeholder)

        top_bar.addLayout(logo_container)
        top_bar.addSpacing(20)

        search_frame = QFrame()
        search_frame.setObjectName("SearchFrame")
        search_frame.setStyleSheet("""
            #SearchFrame {
                background-color: #FFFFFF;
                border-radius: 22px;
                border: 1px solid #BDC3C7;
            }
        """)
        search_shadow = QGraphicsDropShadowEffect()
        search_shadow.setBlurRadius(12)
        search_shadow.setOffset(0, 2)
        search_shadow.setColor(QColor(0, 0, 0, 30))
        search_frame.setGraphicsEffect(search_shadow)

        search_layout = QHBoxLayout(search_frame)
        search_layout.setContentsMargins(16, 6, 16, 6)

        search_icon = QLabel("\U0001F50D")
        search_icon.setFont(QFont("Segoe UI", 14))
        search_icon.setStyleSheet("border: none; background: transparent;")
        search_layout.addWidget(search_icon)

        search_input = QLineEdit()
        search_input.setPlaceholderText("\u041f\u043e\u0438\u0441\u043a:")
        search_input.setFont(QFont("Segoe UI", 13))
        search_input.setStyleSheet("""
            QLineEdit {
                border: none;
                background: transparent;
                color: #2C3E50;
                padding: 4px;
            }
        """)
        search_layout.addWidget(search_input)

        search_frame.setFixedHeight(44)
        top_bar.addWidget(search_frame, 1)
        top_bar.addSpacing(20)

        menu_btn = QPushButton("\u2630")
        menu_btn.setFixedSize(44, 44)
        menu_btn.setFont(QFont("Segoe UI", 20))
        menu_btn.setCursor(Qt.PointingHandCursor)
        menu_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #2C3E50;
                border: none;
                border-radius: 22px;
            }
            QPushButton:hover {
                background-color: rgba(0, 0, 0, 0.08);
            }
        """)
        top_bar.addWidget(menu_btn)

        content_layout.addLayout(top_bar)

        # === DATA CARDS ===
        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(16)

        card_encrypted = DataCard(
            "\u0417\u0430\u0448\u0438\u0444\u0440\u043e\u0432\u0430\u043d\u043d\u044b\u0445 \u0434\u0430\u043d\u043d\u044b\u0445:",
            "#566294", "#67BBD2"
        )
        card_decrypted = DataCard(
            "\u0414\u0435\u0448\u0438\u0444\u0440\u043e\u0432\u0430\u043d\u043d\u044b\u0445 \u0434\u0430\u043d\u043d\u044b\u0445",
            "#55B450", "#BDF1C1"
        )
        card_threats = DataCard(
            "\u041f\u0435\u0440\u0435\u0445\u0432\u0430\u0447\u0435\u043d\u043d\u044b\u0445 \u0443\u0433\u0440\u043e\u0437",
            "#A3A23A", "#E8E8B0"
        )
        card_keys = DataCard(
            "\u0410\u043a\u0442\u0438\u0432\u043d\u044b\u0445 \u043a\u043b\u044e\u0447\u0435\u0439",
            "#8E44AD", "#D2B4DE",
            value1="0", label2="\u0418\u0441\u043f:"
        )

        cards_layout.addWidget(card_encrypted)
        cards_layout.addWidget(card_decrypted)
        cards_layout.addWidget(card_threats)
        cards_layout.addWidget(card_keys)

        content_layout.addLayout(cards_layout)

        # === BOTTOM SECTION ===
        bottom_layout = QHBoxLayout()
        bottom_layout.setSpacing(16)

        # Left column: Settings + Key Types
        left_col = QVBoxLayout()
        left_col.setSpacing(16)

        settings_panel = SettingsPanel()
        settings_panel.setMaximumWidth(260)
        left_col.addWidget(settings_panel)

        key_types = KeyTypesPanel()
        key_types.setMaximumWidth(260)
        key_types.setMinimumHeight(140)
        left_col.addWidget(key_types)

        bottom_layout.addLayout(left_col)

        # Center: Event Log
        event_log = EventLog()
        event_log.setMinimumHeight(300)
        bottom_layout.addWidget(event_log, 2)

        # Right: Diagram
        diagram_panel = DiagramPanel()
        diagram_panel.setMinimumWidth(260)
        diagram_panel.setMaximumWidth(320)
        bottom_layout.addWidget(diagram_panel)

        content_layout.addLayout(bottom_layout)

        # === FOOTER ===
        footer = QLabel("2026 \u00a9 \u0412\u0441\u0435 \u043f\u0440\u0430\u0432\u0430 \u0437\u0430\u0449\u0438\u0449\u0435\u043d\u044b")
        footer.setFont(QFont("Segoe UI", 10))
        footer.setStyleSheet("color: #7F8C8D;")
        footer.setAlignment(Qt.AlignCenter)
        content_layout.addWidget(footer)


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    window = AdventureApp()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
