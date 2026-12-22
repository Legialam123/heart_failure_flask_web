# Ứng dụng Web Flask Dự báo Nguy cơ Suy tim (5 Mô hình + XAI SHAP)

## 1. Cấu trúc thư mục
```
heart_failure_flask_web/
├── app.py                          # Backend Flask (nạp 5 Pipeline .joblib + 5 SHAP Explainer)
├── test_app.py                     # Script kiểm thử tự động 8 Test Cases (TC01–TC08)
├── requirements.txt                # Danh sách thư viện Python
├── templates/
│   └── index.html                  # Giao diện chính (3 cụm nhập liệu + nút điền nhanh TC + Chart.js)
├── static/
│   ├── css/style.css               # Giao diện chuẩn y khoa, responsive
│   └── js/app.js                   # Xử lý form, nút điền nhanh TC01–TC05, vẽ biểu đồ SHAP Chart.js
├── models/                         # Đặt 5 tệp .joblib (và *_meta.json nếu có) tại đây
│   ├── best_random_forest.joblib
│   ├── best_svc.joblib
│   ├── best_knn.joblib
│   ├── best_logistic_regression.joblib
│   └── best_decision_tree.joblib
└── data/
    └── processed/
        └── heart_cleaned_for_cv.csv  # Tập nền (918 mẫu) cho LinearExplainer & KernelExplainer
```

## 2. Hướng dẫn cài đặt & chạy (Không cần mở `venv` thủ công)

### Cách 1: Chạy trực tiếp bằng `uv` (Khuyến nghị khi lập trình)
`uv` tự động quản lý đúng phiên bản Python (`3.11`) và môi trường cô lập theo `pyproject.toml` + `uv.lock`, bạn không cần chạy `activate`:
```bash
# Cài đặt / đồng bộ thư viện lần đầu (hoặc khi kéo code mới)
uv sync

# Chạy ứng dụng Flask
uv run app.py
```
Truy cập giao diện tại: `http://127.0.0.1:5000`

> **Thêm thư viện mới:** dùng `uv add <ten-thu-vien>` thay cho `pip install`.
>
> **Lưu ý khi chạy trong thư mục Google Drive (`G:\My Drive\...`):** Ổ ảo Google Drive có thể chặn tạo file `.exe` trong `.venv`. Hãy trỏ môi trường ảo ra ổ cục bộ trước khi chạy (hoặc chuyển mã nguồn ra ổ `C:\`):
> ```powershell
> $env:UV_PROJECT_ENVIRONMENT = "$env:LOCALAPPDATA\uv-venvs\heart_failure_flask_web"
> uv run app.py
> ```

### Cách 2: Chạy bằng Docker Compose (Khuyến nghị khi bàn giao / deploy)
Không cần cài Python trên máy, chỉ cần Docker Desktop:
```bash
docker compose up --build
```
Truy cập giao diện tại: `http://127.0.0.1:5000`

## 3. Chạy kiểm thử tự động 8 Test Cases (TC01–TC08)
```bash
uv run test_app.py
```
