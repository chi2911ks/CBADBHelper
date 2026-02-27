"""Custom titlebar - dark theme"""

from PyQt5.QtWidgets import QWidget, QHBoxLayout, QLabel, QPushButton
from PyQt5.QtCore import Qt

from utils.image_utils import load_svg_icon
from config import THEME


class TitleBar(QWidget):
    """Titlebar tùy chỉnh - kéo di chuyển, minimize, maximize, close"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._parent = parent
        self._drag_pos = None

        # self.setFixedHeight(36)
        self.setAttribute(Qt.WA_StyledBackground)
        self.setStyleSheet(f"""
            background-color: {THEME["bg_medium"]};
            border-bottom: 1px solid {THEME["border"]};
            border-top-left-radius: 12px;
            border-top-right-radius: 12px;
        """)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 0, 4, 0)
        layout.setSpacing(0)

        self.lbl_title = QLabel("Screen Capture - uiautomator2")
        self.lbl_title.setStyleSheet(f"""
            color: {THEME["text"]};
            font-size: 13px;
            font-weight: 500;
        """)
        layout.addWidget(self.lbl_title)
        layout.addStretch()

        # Window buttons - nằm gọn trong titlebar, không tràn ra ngoài
        btn_style = f"""
            QPushButton {{
                background: transparent;
                border: none;
                color: {THEME["text"]};
       
            }}
            QPushButton:hover {{
                background-color: {THEME["bg_light"]};
            }}
            QPushButton#closeBtn:hover {{
                background-color: {THEME["error"]};
                color: white;
            }}
        """

        self.btn_minimize = QPushButton()
        self.btn_minimize.setIcon(load_svg_icon("minimize"))
        self.btn_minimize.setStyleSheet(btn_style)
        self.btn_minimize.clicked.connect(self._minimize)

        self.btn_maximize = QPushButton()
        self.btn_maximize.setIcon(load_svg_icon("maximize"))
        self.btn_maximize.setStyleSheet(btn_style)
        self.btn_maximize.clicked.connect(self._toggle_maximize)

        self.btn_close = QPushButton()
        self.btn_close.setObjectName("closeBtn")
        self.btn_close.setIcon(load_svg_icon("close"))
        self.btn_close.setStyleSheet(btn_style)
        self.btn_close.clicked.connect(self._close)

        layout.addWidget(self.btn_minimize)
        layout.addWidget(self.btn_maximize)
        layout.addWidget(self.btn_close)

        self.setMinimumWidth(200)

    def set_title(self, text):
        self.lbl_title.setText(text)

    def _minimize(self):
        if self._parent:
            self._parent.showMinimized()

    def _toggle_maximize(self):
        if not self._parent:
            return
        if self._parent.isMaximized():
            self._parent.showNormal()
        else:
            self._parent.showMaximized()
        self._update_maximize_icon()

    def _update_maximize_icon(self):
        if self._parent and self._parent.isMaximized():
            self.btn_maximize.setIcon(load_svg_icon("restore"))
        else:
            self.btn_maximize.setIcon(load_svg_icon("maximize"))

    def _close(self):
        if self._parent:
            self._parent.close()

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton and self._parent and not self._parent.isMaximized():
            self._drag_pos = event.globalPos() - self._parent.frameGeometry().topLeft()
        event.accept()

    def mouseMoveEvent(self, event):
        if (event.buttons() == Qt.LeftButton and self._drag_pos is not None
                and self._parent and not self._parent.isMaximized()):
            self._parent.move(event.globalPos() - self._drag_pos)
        event.accept()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._drag_pos = None
        event.accept()

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.LeftButton and self._parent:
            self._toggle_maximize()
        event.accept()
