"""Main window - Screen Capture App"""

from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QScrollArea, QStatusBar, QFileDialog,
    QMessageBox, QGroupBox, QComboBox, QToolButton, QMenu
)
from PyQt5.QtCore import Qt, QEvent, QRectF
from PyQt5.QtGui import QPalette, QColor, QPainterPath, QRegion
from PyQt5.QtWidgets import QApplication

try:
    import uiautomator2 as u2
except ImportError:
    u2 = None

from utils.image_utils import load_svg_icon
from .image_display import ImageDisplayWidget
from .titlebar import TitleBar
from config import STYLESHEET


class ScreenCaptureApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.device = None
        self.current_image = None
        self.window_size = (1080, 1920)
        self._last_px = self._last_ratio = None

        self.setWindowFlags(Qt.Window | Qt.FramelessWindowHint)
        self.setWindowTitle("Screen Capture - uiautomator2")
        # self.setMinimumSize(900, 700)
        self.resize(1000, 750)
        self.setStyleSheet(STYLESHEET)
        self._radius = 12

        self._setup_ui()
        self._load_devices()
        self._apply_rounded_mask()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._apply_rounded_mask()

    def _apply_rounded_mask(self):
        """Áp dụng mask bo góc - bỏ qua khi maximize"""
        if self.isMaximized():
            self.clearMask()
            return
        path = QPainterPath()
        path.addRoundedRect(QRectF(self.rect()), self._radius, self._radius)
        region = QRegion(path.toFillPolygon().toPolygon())
        self.setMask(region)

    def changeEvent(self, event):
        if event.type() == QEvent.WindowStateChange:
            if hasattr(self, "title_bar"):
                self.title_bar._update_maximize_icon()
            self._apply_rounded_mask()
        super().changeEvent(event)

    def _setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setSpacing(0)
        layout.setContentsMargins(0, 0, 0, 0)

        # Custom titlebar - dùng QFrame để tách biệt, tránh bị content đè
        self.title_bar = TitleBar(self)
        layout.addWidget(self.title_bar, 0)

        # Content
        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setSpacing(16)
        content_layout.setContentsMargins(16, 16, 16, 16)

        # Toolbar
        toolbar = QHBoxLayout()
        toolbar.setSpacing(12)
        self.combo_devices = QComboBox()
        self.combo_devices.setMinimumWidth(200)
        self.combo_devices.currentIndexChanged.connect(self._on_device_selected)
        self._style_combobox_popup()

        _gap = "   "
        self.btn_refresh = QPushButton(_gap + "Tải thiết bị")
        self.btn_refresh.setIcon(load_svg_icon("refresh"))
        self.btn_refresh.clicked.connect(self._load_devices)

        self.btn_connect = QPushButton(_gap + "Kết nối")
        self.btn_connect.setIcon(load_svg_icon("link"))
        self.btn_connect.clicked.connect(self._connect_device)

        self.btn_screenshot = QPushButton(_gap + "Chụp màn hình")
        self.btn_screenshot.setIcon(load_svg_icon("camera"))
        self.btn_screenshot.clicked.connect(self._capture_screen)
        self.btn_screenshot.setEnabled(False)

        self.btn_clear_crop = QPushButton(_gap + "Xóa vùng chọn")
        self.btn_clear_crop.setIcon(load_svg_icon("eraser"))
        self.btn_clear_crop.clicked.connect(self._clear_crop)
        self.btn_clear_crop.setEnabled(False)

        self.btn_save_crop = QPushButton(_gap + "Crop & Lưu")
        self.btn_save_crop.setIcon(load_svg_icon("save"))
        self.btn_save_crop.clicked.connect(self._save_cropped)
        self.btn_save_crop.setEnabled(False)

        toolbar.addWidget(QLabel("Thiết bị:"))
        toolbar.addWidget(self.combo_devices)
        toolbar.addWidget(self.btn_refresh)
        toolbar.addWidget(self.btn_connect)
        toolbar.addWidget(self.btn_screenshot)
        toolbar.addWidget(self.btn_clear_crop)
        toolbar.addWidget(self.btn_save_crop)
        toolbar.addStretch()
        content_layout.addLayout(toolbar)

        # Image display
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(scroll.NoFrame)
        self.image_widget = ImageDisplayWidget()
        self.image_widget.set_coord_callback(self._on_coord_click)
        self.image_widget.set_crop_changed_callback(self._update_crop_buttons)
        scroll.setWidget(self.image_widget)
        content_layout.addWidget(scroll, 1)

        # Coord info
        coord_group = QGroupBox("Tọa độ (click = lấy tọa độ, kéo = chọn crop)")
        coord_layout = QHBoxLayout()
        self.lbl_coord = QLabel("px: (--, --)  |  ratio: (--, --)")
        self.lbl_coord.setStyleSheet("font-family: 'Consolas', 'JetBrains Mono', monospace; font-size: 13px; padding: 8px;")

        self.btn_copy = QToolButton()
        self.btn_copy.setIcon(load_svg_icon("copy"))
        self.btn_copy.setToolTip("Copy tọa độ")
        copy_menu = QMenu()
        act_px = copy_menu.addAction("Copy px")
        act_px.triggered.connect(lambda: self._copy_coord("px"))
        act_ratio = copy_menu.addAction("Copy ratio")
        act_ratio.triggered.connect(lambda: self._copy_coord("ratio"))
        act_all = copy_menu.addAction("Copy cả hai")
        act_all.triggered.connect(lambda: self._copy_coord("all"))
        self.btn_copy.setMenu(copy_menu)
        self.btn_copy.setPopupMode(QToolButton.InstantPopup)

        coord_layout.addWidget(self.lbl_coord)
        coord_layout.addWidget(self.btn_copy)
        coord_group.setLayout(coord_layout)
        content_layout.addWidget(coord_group)

        layout.addWidget(content, 1)

        # Titlebar luôn vẽ trên content (tránh bị đè)
        self.title_bar.raise_()

        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Click lấy tọa độ, kéo chọn vùng crop")

    def _style_combobox_popup(self):
        """Fix combobox dropdown - dark theme, không viền trắng"""
        from config import THEME
        view = self.combo_devices.view()
        view.setStyleSheet(f"""
            QListView {{
                background-color: {THEME["bg_light"]};
                color: {THEME["text"]};
                border: 1px solid {THEME["border"]};
                border-radius: 6px;
                outline: none;
            }}
        """)
        palette = view.palette()
        palette.setColor(QPalette.Base, QColor(THEME["bg_light"]))
        palette.setColor(QPalette.Text, QColor(THEME["text"]))
        palette.setColor(QPalette.Highlight, QColor(THEME["accent"]))
        palette.setColor(QPalette.HighlightedText, QColor(THEME["bg_dark"]))
        view.setPalette(palette)

    def _load_devices(self):
        if u2 is None:
            QMessageBox.critical(self, "Lỗi", "Chưa cài uiautomator2. Chạy: pip install uiautomator2")
            return

        self.combo_devices.blockSignals(True)
        self.combo_devices.clear()
        self.combo_devices.addItem("-- Chọn thiết bị --", None)
        try:
            adb = u2.adbutils.AdbClient()
            devices = adb.device_list()
            for d in devices:
                self.combo_devices.addItem(d.serial, d.serial)
            if len(devices) == 1:
                self.combo_devices.setCurrentIndex(1)
            self.status_bar.showMessage(f"Đã tải {len(devices)} thiết bị")
        except Exception as e:
            self.status_bar.showMessage(f"Lỗi: {e}")
            QMessageBox.warning(self, "Lỗi", f"Không thể tải thiết bị:\n{e}")
        self.combo_devices.blockSignals(False)
        self._connect_device()

    def _on_device_selected(self, index):
        if index > 0:
            self._connect_device()

    def _connect_device(self):
        if u2 is None:
            return
        serial = self.combo_devices.currentData() if self.combo_devices.currentIndex() > 0 else None
        if not serial:
            self.device = None
            self.btn_screenshot.setEnabled(False)
            self.status_bar.showMessage("Chọn thiết bị để kết nối")
            return
        try:
            self.device = u2.connect(serial)
            self.window_size = self.device.window_size()
            self.btn_screenshot.setEnabled(True)
            self.status_bar.showMessage(f"Đã kết nối {serial} | {self.window_size[0]}x{self.window_size[1]}")
        except Exception as e:
            self.device = None
            self.btn_screenshot.setEnabled(False)
            QMessageBox.warning(self, "Không kết nối được", f"Không thể kết nối tới {serial}\n\n{e}")
            self.status_bar.showMessage(f"Lỗi: {e}")

    def _capture_screen(self):
        if not self.device:
            QMessageBox.warning(self, "Lỗi", "Chưa kết nối thiết bị")
            return
        try:
            self.status_bar.showMessage("Đang chụp...")
            QApplication.processEvents()
            img = self.device.screenshot()
            self.current_image = img
            self.image_widget.set_image(img)
            self.image_widget.clear_crop()
            self._update_crop_buttons()
            self.status_bar.showMessage("Đã chụp xong")
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Chụp thất bại:\n{e}")
            self.status_bar.showMessage("Lỗi chụp màn hình")

    def _on_coord_click(self, px_x, px_y, ratio_x, ratio_y):
        self._last_px = (px_x, px_y)
        self._last_ratio = (ratio_x, ratio_y)
        self.lbl_coord.setText(f"px: ({px_x}, {px_y})  |  ratio: ({ratio_x}, {ratio_y})")
        self.status_bar.showMessage(f"Tọa độ: px({px_x}, {px_y}) = ratio({ratio_x}, {ratio_y})")

    def _copy_coord(self, mode):
        cb = QApplication.clipboard()
        if self._last_px is None or self._last_ratio is None:
            self.status_bar.showMessage("Chưa có tọa độ để copy")
            return
        px, ratio = self._last_px, self._last_ratio
        if mode == "px":
            text = f"({px[0]}, {px[1]})"
        elif mode == "ratio":
            text = f"({ratio[0]}, {ratio[1]})"
        else:
            text = f"px: ({px[0]}, {px[1]})  |  ratio: ({ratio[0]}, {ratio[1]})"
        cb.setText(text)
        self.status_bar.showMessage("Đã copy tọa độ")

    def _clear_crop(self):
        self.image_widget.clear_crop()
        self._update_crop_buttons()
        self.status_bar.showMessage("Đã xóa vùng chọn")

    def _save_cropped(self):
        rect = self.image_widget.get_crop_rect_image_coords()
        if not rect or not self.current_image:
            QMessageBox.warning(self, "Lỗi", "Kéo chọn vùng crop trước khi lưu.")
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "Lưu ảnh crop", "cropped.png", "Images (*.png *.jpg *.jpeg *.bmp)"
        )
        if not path:
            return
        try:
            self.current_image.crop(rect).save(path)
            self.status_bar.showMessage(f"Đã lưu: {path}")
            QMessageBox.information(self, "Thành công", f"Đã lưu:\n{path}")
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Lưu thất bại:\n{e}")

    def _update_crop_buttons(self):
        has_crop = self.image_widget.get_crop_rect_image_coords() is not None
        has_image = self.current_image is not None
        self.btn_save_crop.setEnabled(has_crop)
        self.btn_clear_crop.setEnabled(has_crop and has_image)
