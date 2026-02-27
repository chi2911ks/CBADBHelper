"""Image utilities - PIL to QImage, SVG icons"""

import os

from PyQt5.QtGui import QImage, QPixmap, QIcon

from config import ICONS_DIR


def pil_to_qimage(pil_image):
    """Chuyển PIL Image sang QImage"""
    if pil_image.mode == "RGB":
        pil_image = pil_image.convert("RGBA")
    data = pil_image.tobytes("raw", "RGBA")
    qimage = QImage(data, pil_image.width, pil_image.height, QImage.Format_RGBA8888)
    return qimage.copy()


def load_svg_icon(name, size=20, tint_color="#f1f1f1"):
    """Tải icon SVG, hỗ trợ tint color và trả về QIcon"""
    path = os.path.join(ICONS_DIR, f"{name}.svg")
    if not os.path.exists(path):
        return QIcon()

    try:
        from PyQt5.QtSvg import QSvgRenderer
        from PyQt5.QtGui import QPainter, QImage, QPixmap, QColor
        from PyQt5.QtCore import Qt

        renderer = QSvgRenderer(path)
        img = QImage(size, size, QImage.Format_ARGB32)
        img.fill(Qt.transparent)

        # Render SVG
        painter = QPainter(img)
        renderer.render(painter)

        # Apply tint nếu có
        if tint_color:
            painter.setCompositionMode(QPainter.CompositionMode_SourceIn)
            painter.fillRect(img.rect(), QColor(tint_color))

        painter.end()

        return QIcon(QPixmap.fromImage(img))

    except Exception as e:
        print("SVG load error:", e)
        return QIcon()
