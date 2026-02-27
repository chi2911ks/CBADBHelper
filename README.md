# Screen Capture App

Ứng dụng chụp màn hình thiết bị Android qua uiautomator2, giao diện PyQt5.

## Cấu trúc project

```
CBHelper/
├── main.py              # Entry point
├── screen_capture_app.py # Alias (chạy python screen_capture_app.py)
├── config.py            # Theme, constants
├── utils/
│   ├── __init__.py
│   └── image_utils.py   # PIL↔QImage, load SVG icons
├── widgets/
│   ├── __init__.py
│   ├── image_display.py # Widget hiển thị ảnh + crop
│   ├── main_window.py   # Cửa sổ chính
|   ├── titlebar.py 
├── icons/               # SVG icons
└── requirements.txt
```

## Cài đặt

```bash
pip install -r requirements.txt
```

## Chạy

```bash
python main.py
# hoặc
python screen_capture_app.py
```

## Yêu cầu

- Thiết bị Android kết nối USB
- Bật **USB debugging**
- ADB nhận thiết bị (`adb devices`)

## Chức năng

| Chức năng | Mô tả |
|-----------|-------|
| **Chụp màn hình** | Chụp màn hình thiết bị và hiển thị |
| **Lấy tọa độ** | Click vào ảnh → px và ratio |
| **Crop & Lưu** | Kéo chọn vùng → Lưu ảnh crop |

## Cách dùng

1. **Tải thiết bị** → Chọn thiết bị → **Kết nối**
2. **Chụp màn hình**
3. **Click** vào ảnh → xem tọa độ (px, ratio)
4. **Kéo** chọn vùng → **Crop & Lưu**
