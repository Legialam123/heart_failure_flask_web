import os
import json
import time
import warnings
import joblib
import numpy as np
import pandas as pd
import shap
from flask import Flask, render_template, request, jsonify

warnings.filterwarnings("ignore")

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODELS_DIR = os.path.join(BASE_DIR, "models")
BG_DATA_PATH = os.path.join(BASE_DIR, "data", "processed", "heart_cleaned_for_cv.csv")

FEATURE_ORDER = [
    "Age", "Sex", "ChestPainType", "RestingBP", "Cholesterol",
    "FastingBS", "RestingECG", "MaxHR", "ExerciseAngina", "Oldpeak", "ST_Slope"
]

FEATURE_LABELS_VI = {
    "Age": "Tuổi (năm)",
    "Sex": "Giới tính",
    "ChestPainType": "Loại đau ngực",
    "RestingBP": "Huyết áp nghỉ (mmHg)",
    "Cholesterol": "Cholesterol (mg/dL)",
    "FastingBS": "Đường huyết đói > 120",
    "RestingECG": "Điện tâm đồ lúc nghỉ",
    "MaxHR": "Nhịp tim tối đa (bpm)",
    "ExerciseAngina": "Đau thắt ngực gắng sức",
    "Oldpeak": "Độ chênh ST (Oldpeak)",
    "ST_Slope": "Độ dốc đoạn ST",
}

GROUP_MAP = {
    "Age": ["Age"],
    "Sex": ["Sex"],
    "ChestPainType": ["ChestPainType_ATA", "ChestPainType_NAP", "ChestPainType_TA"],
    "RestingBP": ["RestingBP"],
    "Cholesterol": ["Cholesterol"],
    "FastingBS": ["FastingBS"],
    "RestingECG": ["RestingECG_Normal", "RestingECG_ST"],
    "MaxHR": ["MaxHR"],
    "ExerciseAngina": ["ExerciseAngina"],
    "Oldpeak": ["Oldpeak"],
    "ST_Slope": ["ST_Slope_Flat", "ST_Slope_Up"],
}

MODEL_CONFIGS = {
    "rf": {
        "key": "rf",
        "name": "Random Forest (n=300)",
        "short_name": "Random Forest",
        "filename": "best_random_forest.joblib",
        "meta_filename": "best_random_forest_meta.json",
        "explainer_type": "tree",
        "explainer_label": "TreeExplainer",
        "shap_unit": "probability",
        "is_default": True,
        "cv_metrics": {
            "accuracy": "87,03 ± 2,64%",
            "recall": "90,56 ± 1,68%",
            "f1": "88,58 ± 2,16%",
            "roc_auc": "92,16 ± 2,64%",
            "rank": 1
        }
    },
    "svc": {
        "key": "svc",
        "name": "SVC (C=1,0, nhân RBF)",
        "short_name": "SVC (RBF)",
        "filename": "best_svc.joblib",
        "meta_filename": "best_svc_meta.json",
        "explainer_type": "kernel",
        "explainer_label": "KernelExplainer (kmeans=50)",
        "shap_unit": "probability",
        "is_default": False,
        "cv_metrics": {
            "accuracy": "86,93 ± 2,17%",
            "recall": "90,96 ± 2,56%",
            "f1": "88,53 ± 1,72%",
            "roc_auc": "91,84 ± 2,09%",
            "rank": 2
        }
    },
    "knn": {
        "key": "knn",
        "name": "KNN (k=11, Euclid)",
        "short_name": "KNN (k=11)",
        "filename": "best_knn.joblib",
        "meta_filename": "best_knn_meta.json",
        "explainer_type": "kernel",
        "explainer_label": "KernelExplainer (kmeans=50)",
        "shap_unit": "probability",
        "is_default": False,
        "cv_metrics": {
            "accuracy": "86,39 ± 2,40%",
            "recall": "90,17 ± 2,75%",
            "f1": "88,00 ± 2,08%",
            "roc_auc": "90,54 ± 2,69%",
            "rank": 3
        }
    },
    "lr": {
        "key": "lr",
        "name": "Logistic Regression (C=0,1)",
        "short_name": "Logistic Regression",
        "filename": "best_logistic_regression.joblib",
        "meta_filename": "best_logistic_regression_meta.json",
        "explainer_type": "linear",
        "explainer_label": "LinearExplainer",
        "shap_unit": "log_odds",
        "is_default": False,
        "cv_metrics": {
            "accuracy": "86,28 ± 1,76%",
            "recall": "89,97 ± 2,97%",
            "f1": "87,89 ± 1,52%",
            "roc_auc": "91,83 ± 2,31%",
            "rank": 4
        }
    },
    "dt": {
        "key": "dt",
        "name": "Decision Tree (depth=3)",
        "short_name": "Decision Tree",
        "filename": "best_decision_tree.joblib",
        "meta_filename": "best_decision_tree_meta.json",
        "explainer_type": "tree",
        "explainer_label": "TreeExplainer",
        "shap_unit": "probability",
        "is_default": False,
        "cv_metrics": {
            "accuracy": "82,46 ± 2,64%",
            "recall": "86,24 ± 5,79%",
            "f1": "84,42 ± 2,67%",
            "roc_auc": "87,76 ± 4,39%",
            "rank": 5
        }
    },
}

LOADED_MODELS = {}


def clean_feature_names(raw_names):
    """Loại bỏ tiền tố của ColumnTransformer (vd: num__, cat__, bin__) để khớp GROUP_MAP."""
    cleaned = []
    for name in raw_names:
        s = str(name)
        if "__" in s:
            s = s.split("__", 1)[1]
        cleaned.append(s)
    return cleaned


def load_background_df():
    """Nạp tập nền heart_cleaned_for_cv.csv (918 mẫu, đúng 11 cột đầu vào)."""
    if not os.path.exists(BG_DATA_PATH):
        raise FileNotFoundError(
            f"Không tìm thấy tập nền tại: {BG_DATA_PATH}. "
            "Vui lòng đặt heart_cleaned_for_cv.csv vào data/processed/."
        )
    df_bg = pd.read_csv(BG_DATA_PATH)
    return df_bg[FEATURE_ORDER].copy()


def init_all_models():
    """Nạp 1 lần duy nhất toàn bộ 5 Pipeline .joblib và 5 SHAP Explainer lúc khởi động server."""
    print("[INIT] Đang khởi tạo 5 mô hình và 5 bộ giải thích SHAP...")
    df_bg = None
    try:
        df_bg = load_background_df()
    except FileNotFoundError as e:
        print(f"[WARN] {e}")

    for key, cfg in MODEL_CONFIGS.items():
        model_path = os.path.join(MODELS_DIR, cfg["filename"])
        if not os.path.exists(model_path):
            print(f"[WARN] Bỏ qua {key}: không tìm thấy tệp {model_path}")
            continue

        pipe = joblib.load(model_path)

        # Tách preprocessor và classifier từ Pipeline
        pre = pipe.steps[0][1]
        clf = pipe.steps[-1][1]

        # Lấy tên 15 đặc trưng sau preprocessor
        if hasattr(pre, "get_feature_names_out"):
            feat_15 = clean_feature_names(pre.get_feature_names_out())
        else:
            feat_15 = [c for cols in GROUP_MAP.values() for c in cols]

        # Nạp thêm meta.json nếu có
        meta_path = os.path.join(MODELS_DIR, cfg["meta_filename"])
        meta_json = {}
        if os.path.exists(meta_path):
            try:
                with open(meta_path, "r", encoding="utf-8") as f:
                    meta_json = json.load(f)
            except Exception:
                meta_json = {}

        # Khởi tạo SHAP Explainer phù hợp cho từng họ thuật toán
        explainer = None
        exp_type = cfg["explainer_type"]

        if exp_type == "tree":
            explainer = shap.TreeExplainer(clf)
        elif exp_type == "linear":
            if df_bg is not None:
                x_bg = pre.transform(df_bg)
                if hasattr(x_bg, "toarray"):
                    x_bg = x_bg.toarray()
                explainer = shap.LinearExplainer(clf, x_bg)
        elif exp_type == "kernel":
            if df_bg is not None:
                x_bg = pre.transform(df_bg)
                if hasattr(x_bg, "toarray"):
                    x_bg = x_bg.toarray()
                bg_summary = shap.kmeans(x_bg, 50)
                explainer = shap.KernelExplainer(
                    lambda x, _clf=clf: _clf.predict_proba(x)[:, 1],
                    bg_summary
                )

        LOADED_MODELS[key] = {
            "config": cfg,
            "meta": meta_json,
            "pipeline": pipe,
            "preprocessor": pre,
            "classifier": clf,
            "feat_names_15": feat_15,
            "explainer": explainer,
        }
        print(f"[OK] Đã nạp mô hình '{key}' ({cfg['name']}) với {cfg['explainer_label']}.")

    print(f"[INIT] Hoàn tất nạp {len(LOADED_MODELS)}/5 mô hình.")


def extract_pos_shap(shap_vals, expected_val):
    """Trích xuất an toàn SHAP lớp dương tính (class 1) cho mọi loại Explainer."""
    if isinstance(shap_vals, list):
        sv = np.asarray(shap_vals[1], dtype=float)
    else:
        sv = np.asarray(shap_vals, dtype=float)
        if sv.ndim == 3:
            sv = sv[:, :, 1]
    if sv.ndim == 1:
        sv = sv.reshape(1, -1)

    ev_arr = np.asarray(expected_val, dtype=float).ravel()
    ev = float(ev_arr[1] if len(ev_arr) >= 2 else ev_arr[0])
    return sv, ev


def aggregate_shap_to_11(sv_vec_15, feat_names_15, raw_record, shap_unit):
    """Quy đổi cộng tính SHAP từ 15 đặc trưng mã hóa về đúng 11 thuộc tính lâm sàng gốc."""
    shap_map = dict(zip(feat_names_15, sv_vec_15))
    grouped = []
    for raw_col, sub_cols in GROUP_MAP.items():
        val_raw = raw_record[raw_col]
        if pd.isna(val_raw):
            med_txt = "237 mg/dL" if raw_col == "Cholesterol" else "130 mmHg"
            val_display = f"Khuyết (điền trung vị {med_txt})"
        elif raw_col == "Sex":
            val_display = "Nam" if int(val_raw) == 1 else "Nữ"
        elif raw_col == "ExerciseAngina":
            val_display = "Có" if int(val_raw) == 1 else "Không"
        elif raw_col == "FastingBS":
            val_display = "> 120 mg/dL" if int(val_raw) == 1 else "≤ 120 mg/dL"
        elif isinstance(val_raw, float):
            val_display = round(val_raw, 2)
        else:
            val_display = val_raw

        s_val = sum(float(shap_map[c]) for c in sub_cols if c in shap_map)
        grouped.append({
            "feature": raw_col,
            "label_vi": FEATURE_LABELS_VI[raw_col],
            "input_value": val_display,
            "shap_value": round(s_val, 4),
            "shap_display": round(s_val * 100.0, 2) if shap_unit == "probability" else round(s_val, 4),
        })
    grouped.sort(key=lambda d: abs(d["shap_value"]), reverse=True)
    return grouped


def validate_and_clean_input(payload: dict):
    """
    Thực hiện kiểm tra hợp lệ (Validation) và 4 bước làm sạch cố định nhẹ trước Pipeline:
    - Quy đổi Sex (M/1 -> 1, F/0 -> 0) và ExerciseAngina (Y/1 -> 1, N/0 -> 0)
    - Chuyển Cholesterol = 0/trống và RestingBP = 0/trống thành np.nan kèm cảnh báo
    - Cho phép Oldpeak < 0 trong miền [-3.0, 7.0]
    - Kiểm tra miền giá trị hợp lệ của 11 chỉ số
    """
    errors = []
    warnings_list = []
    record = {}

    # 1. Age
    age_raw = payload.get("Age")
    if age_raw is None or str(age_raw).strip() == "":
        errors.append("Vui lòng nhập Tuổi (Age).")
    else:
        try:
            age = int(float(age_raw))
            if not (18 <= age <= 120):
                errors.append("Tuổi (Age) phải nằm trong khoảng 18 – 120.")
            else:
                record["Age"] = age
        except (ValueError, TypeError):
            errors.append("Tuổi (Age) phải là số nguyên hợp lệ.")

    # 2. Sex
    sex_raw = str(payload.get("Sex", "")).strip().upper()
    if sex_raw in ("M", "1", "NAM"):
        record["Sex"] = 1
    elif sex_raw in ("F", "0", "NỮ", "NU"):
        record["Sex"] = 0
    else:
        errors.append("Giới tính (Sex) không hợp lệ (chấp nhận M/1 hoặc F/0).")

    # 3. ChestPainType
    cp_raw = str(payload.get("ChestPainType", "")).strip().upper()
    if cp_raw in ("ASY", "ATA", "NAP", "TA"):
        record["ChestPainType"] = cp_raw
    else:
        errors.append("Loại đau ngực (ChestPainType) phải thuộc {ASY, ATA, NAP, TA}.")

    # 4. RestingBP (0 hoặc trống -> NaN)
    rbp_raw = payload.get("RestingBP")
    if rbp_raw is None or str(rbp_raw).strip() == "":
        record["RestingBP"] = np.nan
        warnings_list.append("Huyết áp nghỉ (RestingBP) đang bỏ trống — Pipeline sẽ tự động điền trung vị (~130 mmHg).")
    else:
        try:
            rbp = float(rbp_raw)
            if rbp == 0:
                record["RestingBP"] = np.nan
                warnings_list.append("Huyết áp nghỉ (RestingBP) bằng 0 (phi sinh lý) — đã chuyển thành NaN để Pipeline điền trung vị (~130 mmHg).")
            elif not (50 <= rbp <= 250):
                errors.append("Huyết áp nghỉ (RestingBP) phải nằm trong khoảng 50 – 250 mmHg (hoặc 0/bỏ trống nếu khuyết).")
            else:
                record["RestingBP"] = rbp
        except (ValueError, TypeError):
            errors.append("Huyết áp nghỉ (RestingBP) phải là số hợp lệ.")

    # 5. Cholesterol (0 hoặc trống -> NaN)
    chol_raw = payload.get("Cholesterol")
    if chol_raw is None or str(chol_raw).strip() == "":
        record["Cholesterol"] = np.nan
        warnings_list.append("Cholesterol đang bỏ trống — Pipeline sẽ tự động điền trung vị (~237 mg/dL).")
    else:
        try:
            chol = float(chol_raw)
            if chol == 0:
                record["Cholesterol"] = np.nan
                warnings_list.append("Cholesterol bằng 0 (phi sinh lý) — đã chuyển thành NaN để Pipeline điền trung vị (~237 mg/dL).")
            elif not (50 <= chol <= 700):
                errors.append("Cholesterol phải nằm trong khoảng 50 – 700 mg/dL (hoặc 0/bỏ trống nếu khuyết).")
            else:
                record["Cholesterol"] = chol
        except (ValueError, TypeError):
            errors.append("Cholesterol phải là số hợp lệ.")

    # 6. FastingBS
    fbs_raw = str(payload.get("FastingBS", "")).strip()
    if fbs_raw in ("0", "1"):
        record["FastingBS"] = int(fbs_raw)
    else:
        errors.append("Đường huyết đói (FastingBS) phải là 0 hoặc 1.")

    # 7. RestingECG
    ecg_raw = str(payload.get("RestingECG", "")).strip()
    ecg_map = {"normal": "Normal", "st": "ST", "lvh": "LVH"}
    if ecg_raw.lower() in ecg_map:
        record["RestingECG"] = ecg_map[ecg_raw.lower()]
    else:
        errors.append("Điện tâm đồ lúc nghỉ (RestingECG) phải thuộc {Normal, ST, LVH}.")

    # 8. MaxHR
    mhr_raw = payload.get("MaxHR")
    if mhr_raw is None or str(mhr_raw).strip() == "":
        errors.append("Vui lòng nhập Nhịp tim tối đa (MaxHR).")
    else:
        try:
            mhr = int(float(mhr_raw))
            if not (50 <= mhr <= 230):
                errors.append("Nhịp tim tối đa (MaxHR) phải nằm trong khoảng 50 – 230 bpm.")
            else:
                record["MaxHR"] = mhr
        except (ValueError, TypeError):
            errors.append("Nhịp tim tối đa (MaxHR) phải là số nguyên hợp lệ.")

    # 9. ExerciseAngina
    ex_raw = str(payload.get("ExerciseAngina", "")).strip().upper()
    if ex_raw in ("Y", "1", "CÓ", "CO"):
        record["ExerciseAngina"] = 1
    elif ex_raw in ("N", "0", "KHÔNG", "KHONG"):
        record["ExerciseAngina"] = 0
    else:
        errors.append("Đau thắt ngực gắng sức (ExerciseAngina) không hợp lệ (chấp nhận Y/1 hoặc N/0).")

    # 10. Oldpeak (cho phép âm trong [-3.0, 7.0])
    op_raw = payload.get("Oldpeak")
    if op_raw is None or str(op_raw).strip() == "":
        errors.append("Vui lòng nhập Độ chênh ST (Oldpeak).")
    else:
        try:
            op = float(op_raw)
            if not (-3.0 <= op <= 7.0):
                errors.append("Độ chênh ST (Oldpeak) phải nằm trong khoảng -3.0 đến 7.0.")
            else:
                record["Oldpeak"] = op
        except (ValueError, TypeError):
            errors.append("Độ chênh ST (Oldpeak) phải là số thực hợp lệ.")

    # 11. ST_Slope
    slope_raw = str(payload.get("ST_Slope", "")).strip()
    slope_map = {"up": "Up", "flat": "Flat", "down": "Down"}
    if slope_raw.lower() in slope_map:
        record["ST_Slope"] = slope_map[slope_raw.lower()]
    else:
        errors.append("Độ dốc đoạn ST (ST_Slope) phải thuộc {Up, Flat, Down}.")

    return record, errors, warnings_list


def run_single_model(model_key: str, df_one: pd.DataFrame, record: dict):
    """Chạy dự đoán + SHAP 11 thuộc tính cho 1 mô hình cụ thể."""
    bundle = LOADED_MODELS[model_key]
    cfg = bundle["config"]
    pre = bundle["preprocessor"]
    clf = bundle["classifier"]
    explainer = bundle["explainer"]

    t0 = time.perf_counter()
    x_trans = pre.transform(df_one)
    if hasattr(x_trans, "toarray"):
        x_trans = x_trans.toarray()

    prob = float(clf.predict_proba(x_trans)[0, 1])

    all_11 = []
    base_val_display = None
    additivity_sum = None

    if explainer is not None:
        if cfg["explainer_type"] == "kernel":
            sv_raw = explainer.shap_values(x_trans, nsamples=100, silent=True)
        else:
            sv_raw = explainer.shap_values(x_trans)

        sv_pos, ev_pos = extract_pos_shap(sv_raw, explainer.expected_value)
        all_11 = aggregate_shap_to_11(sv_pos[0], bundle["feat_names_15"], record, cfg["shap_unit"])
        sum_11 = sum(d["shap_value"] for d in all_11)

        if cfg["shap_unit"] == "probability":
            base_val_display = round(ev_pos * 100.0, 2)
            additivity_sum = round((ev_pos + sum_11) * 100.0, 2)
        else:
            base_val_display = round(ev_pos, 4)
            additivity_sum = round(ev_pos + sum_11, 4)

    latency_ms = round((time.perf_counter() - t0) * 1000.0, 2)

    return {
        "model_key": model_key,
        "model_name": cfg["name"],
        "short_name": cfg["short_name"],
        "explainer_type": cfg["explainer_type"],
        "explainer_label": cfg["explainer_label"],
        "shap_unit": cfg["shap_unit"],
        "cv_metrics": cfg["cv_metrics"],
        "predicted_label": int(prob >= 0.5),
        "risk_level": "Nguy cơ cao" if prob >= 0.5 else "Nguy cơ thấp / Bình thường",
        "risk_probability_pct": round(prob * 100.0, 2),
        "base_value": base_val_display,
        "additivity_sum": additivity_sum,
        "all_11_factors": all_11,
        "top_risk_factors": [d for d in all_11 if d["shap_value"] > 0][:3],
        "top_protective_factors": [d for d in all_11 if d["shap_value"] < 0][:3],
        "latency_ms": latency_ms,
    }


@app.route("/", methods=["GET"])
def index():
    available_models = [
        {
            "key": k,
            "name": v["config"]["name"],
            "short_name": v["config"]["short_name"],
            "is_default": v["config"]["is_default"],
            "cv_metrics": v["config"]["cv_metrics"],
            "explainer_label": v["config"]["explainer_label"],
            "shap_unit": v["config"]["shap_unit"],
        }
        for k, v in LOADED_MODELS.items()
    ]
    return render_template("index.html", models=available_models)


@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "ok",
        "loaded_models": list(LOADED_MODELS.keys()),
        "total_loaded": len(LOADED_MODELS),
    })


@app.route("/predict", methods=["POST"])
def predict():
    payload = request.get_json(silent=True) or request.form.to_dict()
    model_key = str(payload.get("model_key", "rf")).strip().lower()

    if not LOADED_MODELS:
        return jsonify({
            "success": False,
            "errors": ["Chưa nạp được tệp mô hình .joblib nào trong thư mục models/."]
        }), 500

    record, errors, warnings_list = validate_and_clean_input(payload)
    if errors:
        return jsonify({"success": False, "errors": errors}), 400

    df_one = pd.DataFrame([record], columns=FEATURE_ORDER)

    if model_key == "all":
        t_all = time.perf_counter()
        results = {}
        ordered_keys = [k for k in ["rf", "svc", "knn", "lr", "dt"] if k in LOADED_MODELS]
        for k in ordered_keys:
            results[k] = run_single_model(k, df_one, record)

        high_risk_votes = sum(1 for r in results.values() if r["predicted_label"] == 1)
        total_models = len(results)
        consensus_label = 1 if high_risk_votes >= (total_models / 2) else 0
        consensus_text = (
            f"{high_risk_votes}/{total_models} mô hình dự đoán Nguy cơ cao"
            if consensus_label == 1
            else f"{total_models - high_risk_votes}/{total_models} mô hình dự đoán Bình thường"
        )

        return jsonify({
            "success": True,
            "mode": "all",
            "warnings": warnings_list,
            "total_latency_ms": round((time.perf_counter() - t_all) * 1000.0, 2),
            "consensus": {
                "high_risk_votes": high_risk_votes,
                "total_models": total_models,
                "label": consensus_label,
                "text": consensus_text
            },
            "results": results,
            "ordered_keys": ordered_keys
        })

    if model_key not in LOADED_MODELS:
        return jsonify({
            "success": False,
            "errors": [f"Mô hình '{model_key}' không khả dụng. Các mô hình hiện có: {list(LOADED_MODELS.keys())}"]
        }), 400

    res = run_single_model(model_key, df_one, record)
    return jsonify({
        "success": True,
        "mode": "single",
        "warnings": warnings_list,
        "result": res
    })


init_all_models()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
