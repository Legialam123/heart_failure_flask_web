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

## 2. Hướng dẫn cài đặt & chạy (Python 3.10.x)
```bash
pip install -r requirements.txt
```
> **Lưu ý:** Đảm bảo phiên bản `scikit-learn` khớp với phiên bản lúc bạn xuất 5 tệp `.joblib`.

Chép 5 tệp `.joblib` vào thư mục `models/` và tệp `heart_cleaned_for_cv.csv` vào `data/processed/`, sau đó chạy:
```bash
python app.py
```
Truy cập giao diện tại: `http://127.0.0.1:5000`

## 3. Chạy kiểm thử tự động 8 Test Cases (TC01–TC08)
```bash
python test_app.py
```
