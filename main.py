"""
Screen Capture - Ứng dụng chụp màn hình thiết bị Android
uiautomator2 + PyQt5
"""

import sys

from PyQt5.QtWidgets import QApplication

from widgets.main_window import ScreenCaptureApp


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setApplicationName("Screen Capture")
    win = ScreenCaptureApp()
    win.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
