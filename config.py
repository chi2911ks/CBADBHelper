"""Cấu hình ứng dụng - theme, constants"""

import os

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ICONS_DIR = os.path.join(BASE_DIR, "icons")

# UI Theme - Dark mode hiện đại
THEME = {
    "bg_dark": "#1a1b26",
    "bg_medium": "#24283b",
    "bg_light": "#2d3142",
    "accent": "#7dcfff",
    "accent_hover": "#98d4ff",
    "text": "#c0caf5",
    "text_dim": "#565f89",
    "border": "#3b4261",
    "success": "#9ece6a",
    "error": "#f7768e",
}

STYLESHEET = f"""
QMainWindow {{
    background-color: {THEME["bg_dark"]};
    border: 1px solid {THEME["border"]};
    border-radius: 12px;
}}

QWidget {{
    background-color: {THEME["bg_dark"]};
    color: {THEME["text"]};
}}

QGroupBox {{
    font-weight: 600;
    font-size: 12px;
    border: 1px solid {THEME["border"]};
    border-radius: 8px;
    margin-top: 12px;
    padding: 12px 12px 8px 12px;
    background-color: {THEME["bg_medium"]};
}}

QGroupBox::title {{
    subcontrol-origin: margin;
    subcontrol-position: top left;
    left: 12px;
    padding: 0 8px;
    color: {THEME["accent"]};
}}

QPushButton {{
    background-color: {THEME["bg_light"]};
    color: {THEME["text"]};
    border: 1px solid {THEME["border"]};
    border-radius: 6px;
    padding: 8px 16px;
    min-height: 20px;
    font-size: 13px;
}}

QPushButton:hover {{
    background-color: {THEME["bg_medium"]};
    border-color: {THEME["accent"]};
}}

QPushButton:pressed {{
    background-color: {THEME["accent"]};
    color: {THEME["bg_dark"]};
}}

QPushButton:disabled {{
    background-color: {THEME["bg_medium"]};
    color: {THEME["text_dim"]};
    border-color: {THEME["border"]};
}}

QComboBox {{
    background-color: {THEME["bg_light"]};
    color: {THEME["text"]};
    border: 1px solid {THEME["border"]};
    border-radius: 6px;
    padding: 8px 12px;
    min-height: 20px;
}}

QComboBox:hover {{
    border-color: {THEME["accent"]};
}}

QComboBox::drop-down {{
    border: none;
    padding-right: 8px;
}}

QComboBox QAbstractItemView {{
    background-color: {THEME["bg_light"]};
    color: {THEME["text"]};
    border: 1px solid {THEME["border"]};
    border-radius: 6px;
    padding: 4px;
    selection-background-color: {THEME["accent"]};
    selection-color: {THEME["bg_dark"]};
}}

QComboBox QAbstractItemView::item {{
    min-height: 28px;
    padding: 4px 12px;
}}

QScrollArea {{
    border: none;
    background-color: {THEME["bg_dark"]};
}}

QScrollBar:vertical {{
    background: {THEME["bg_medium"]};
    width: 10px;
    border-radius: 5px;
    margin: 0;
}}

QScrollBar::handle:vertical {{
    background: {THEME["border"]};
    border-radius: 5px;
    min-height: 30px;
}}

QScrollBar::handle:vertical:hover {{
    background: {THEME["accent"]};
}}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0;
}}

QStatusBar {{
    background-color: {THEME["bg_medium"]};
    color: {THEME["text_dim"]};
    font-size: 12px;
    padding: 4px 8px;
}}

QToolButton {{
    background-color: transparent;
    border: 1px solid {THEME["border"]};
    border-radius: 6px;
    padding: 6px 10px;
}}

QToolButton:hover {{
    background-color: {THEME["bg_light"]};
    border-color: {THEME["accent"]};
}}

QMenu {{
    background-color: {THEME["bg_light"]};
    color: {THEME["text"]};
    border: 1px solid {THEME["border"]};
    border-radius: 6px;
}}

QMenu::item:selected {{
    background-color: {THEME["accent"]};
    color: {THEME["bg_dark"]};
}}

QLabel {{
    color: {THEME["text"]};
}}
"""
