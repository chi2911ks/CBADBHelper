"""Widget hiển thị ảnh - click lấy tọa độ, kéo chọn crop"""

from PyQt5.QtWidgets import QWidget
from PyQt5.QtCore import Qt, QRect, QPoint
from PyQt5.QtGui import QPainter, QColor, QPen, QPixmap

from utils.image_utils import pil_to_qimage


class ImageDisplayWidget(QWidget):
    """Click = tọa độ, kéo = chọn vùng crop"""

    DRAG_THRESHOLD = 5

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(400, 600)
        self.setStyleSheet("background-color: #24283b; border-radius: 8px; border: 1px solid #3b4261;")
        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.StrongFocus)

        self._original_image = None
        self._qimage = None
        self._pixmap = None
        self._scale_factor = 1.0

        self._crop_start = None
        self._crop_end = None
        self._is_drawing = False
        self._press_pos = None

        self._on_coord_callback = None
        self._on_crop_changed_callback = None

    def set_image(self, pil_image):
        if pil_image is None:
            self._original_image = None
            self._qimage = None
            self._pixmap = None
            self.update()
            return

        self._original_image = pil_image
        self._qimage = pil_to_qimage(pil_image)
        self._update_display()
        self._crop_start = None
        self._crop_end = None

    def _update_display(self):
        if self._qimage is None:
            return
        scaled = self._qimage.scaled(
            self.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation
        )
        self._scale_factor = scaled.width() / self._qimage.width()
        self._pixmap = QPixmap.fromImage(scaled)
        self._draw_crop_overlay()
        self.update()

    def _get_pixmap_offset(self):
        if self._pixmap is None:
            return 0, 0
        return (self.width() - self._pixmap.width()) // 2, (self.height() - self._pixmap.height()) // 2

    def _draw_crop_overlay(self):
        if self._pixmap is None:
            return
        painter = QPainter(self._pixmap)
        if self._crop_start and self._crop_end:
            ox, oy = self._get_pixmap_offset()
            p1 = QPoint(self._crop_start.x() - ox, self._crop_start.y() - oy)
            p2 = QPoint(self._crop_end.x() - ox, self._crop_end.y() - oy)
            rect = QRect(p1, p2).normalized()
            painter.setPen(QPen(QColor(126, 207, 255), 2, Qt.SolidLine))
            painter.setBrush(QColor(126, 207, 255, 40))
            painter.drawRect(rect)
        painter.end()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._update_display()

    def paintEvent(self, event):
        if self._pixmap:
            painter = QPainter(self)
            x = (self.width() - self._pixmap.width()) // 2
            y = (self.height() - self._pixmap.height()) // 2
            painter.drawPixmap(x, y, self._pixmap)
        else:
            painter = QPainter(self)
            painter.fillRect(self.rect(), QColor(0x24, 0x28, 0x3b))

    def _display_to_image_coords(self, x, y):
        if self._qimage is None or self._pixmap is None:
            return None, None
        ox, oy = self._get_pixmap_offset()
        img_x = int((x - ox) / self._scale_factor)
        img_y = int((y - oy) / self._scale_factor)
        img_x = max(0, min(img_x, self._qimage.width() - 1))
        img_y = max(0, min(img_y, self._qimage.height() - 1))
        return img_x, img_y

    def _image_to_ratio(self, x, y):
        if self._qimage is None:
            return None, None
        w, h = self._qimage.width(), self._qimage.height()
        return round(x / w, 4), round(y / h, 4)

    def _dist(self, p1, p2):
        return ((p1.x() - p2.x()) ** 2 + (p1.y() - p2.y()) ** 2) ** 0.5

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton and self._original_image:
            self._press_pos = event.pos()
            img_x, img_y = self._display_to_image_coords(event.x(), event.y())
            if img_x is not None:
                self._crop_start = event.pos()
                self._crop_end = event.pos()
                self._is_drawing = True
        event.accept()

    def mouseMoveEvent(self, event):
        if self._is_drawing and self._crop_start:
            self._crop_end = event.pos()
            self._update_display()
        event.accept()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton and self._is_drawing:
            self._is_drawing = False
            self._crop_end = event.pos()
            moved = self._press_pos and self._dist(event.pos(), self._press_pos) > self.DRAG_THRESHOLD

            if moved:
                self._update_display()
                if self._on_crop_changed_callback:
                    self._on_crop_changed_callback()
            else:
                img_x, img_y = self._display_to_image_coords(event.x(), event.y())
                if img_x is not None and self._on_coord_callback:
                    ratio_x, ratio_y = self._image_to_ratio(img_x, img_y)
                    self._on_coord_callback(img_x, img_y, ratio_x, ratio_y)
                self._crop_start = None
                self._crop_end = None
                self._update_display()
        event.accept()

    def set_coord_callback(self, callback):
        self._on_coord_callback = callback

    def set_crop_changed_callback(self, callback):
        self._on_crop_changed_callback = callback

    def get_crop_rect_image_coords(self):
        if not self._crop_start or not self._crop_end or not self._original_image:
            return None
        x1, y1 = self._display_to_image_coords(self._crop_start.x(), self._crop_start.y())
        x2, y2 = self._display_to_image_coords(self._crop_end.x(), self._crop_end.y())
        left, right = min(x1, x2), max(x1, x2)
        top, bottom = min(y1, y2), max(y1, y2)
        w, h = self._original_image.size
        left = max(0, min(left, w - 1))
        right = max(0, min(right, w))
        top = max(0, min(top, h - 1))
        bottom = max(0, min(bottom, h))
        if right <= left or bottom <= top:
            return None
        return (left, top, right, bottom)

    def clear_crop(self):
        self._crop_start = None
        self._crop_end = None
        self._update_display()
