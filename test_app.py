"""
Script kiểm thử tự động 8 Test Cases (TC01–TC08) cho Web Flask 5 Models + XAI SHAP.
Chạy lệnh: python test_app.py
"""
from app import app

client = app.test_client()

TC_PAYLOADS = {
    "TC01": {
        "Age": 50, "Sex": "M", "ChestPainType": "ASY", "RestingBP": 140, "Cholesterol": 341,
        "FastingBS": 0, "RestingECG": "ST", "MaxHR": 125, "ExerciseAngina": "Y", "Oldpeak": 2.5,
        "ST_Slope": "Flat", "model_key": "rf"
    },
    "TC02": {
        "Age": 52, "Sex": "F", "ChestPainType": "ATA", "RestingBP": 120, "Cholesterol": 210,
        "FastingBS": 0, "RestingECG": "Normal", "MaxHR": 148, "ExerciseAngina": "N", "Oldpeak": 0.0,
        "ST_Slope": "Up", "model_key": "rf"
    },
    "TC03": {
        "Age": 58, "Sex": "M", "ChestPainType": "NAP", "RestingBP": 132, "Cholesterol": 224,
        "FastingBS": 0, "RestingECG": "LVH", "MaxHR": 173, "ExerciseAngina": "N", "Oldpeak": 3.2,
        "ST_Slope": "Up", "model_key": "rf"
    },
    "TC04": {
        "Age": 60, "Sex": "M", "ChestPainType": "ASY", "RestingBP": 130, "Cholesterol": 0,
        "FastingBS": 1, "RestingECG": "Normal", "MaxHR": 130, "ExerciseAngina": "Y", "Oldpeak": 1.1,
        "ST_Slope": "Flat", "model_key": "rf"
    },
    "TC05": {
        "Age": 45, "Sex": "F", "ChestPainType": "ATA", "RestingBP": 118, "Cholesterol": 215,
        "FastingBS": 0, "RestingECG": "Normal", "MaxHR": 165, "ExerciseAngina": "N", "Oldpeak": -0.5,
        "ST_Slope": "Up", "model_key": "rf"
    },
    "TC06_INVALID": {
        "Age": 5, "Sex": "M", "ChestPainType": "ASY", "RestingBP": 999, "Cholesterol": 200,
        "FastingBS": 0, "RestingECG": "Normal", "MaxHR": 150, "ExerciseAngina": "N", "Oldpeak": 0.0,
        "ST_Slope": "Up", "model_key": "rf"
    }
}

def run_tests():
    print("=" * 72)
    print("KIỂM THỬ TỰ ĐỘNG WEB FLASK 5 MODELS + XAI SHAP (TC01 – TC08)")
    print("=" * 72)

    # TC01 - Nguy cơ cao
    r1 = client.post("/predict", json=TC_PAYLOADS["TC01"])
    d1 = r1.get_json()
    assert r1.status_code == 200 and d1["success"]
    assert d1["result"]["predicted_label"] == 1
    assert len(d1["result"]["all_11_factors"]) == 11
    print(f"[PASS] TC01 (Nguy cơ cao): Prob={d1['result']['risk_probability_pct']}%, Latency={d1['result']['latency_ms']} ms")

    # TC02 - Bình thường
    r2 = client.post("/predict", json=TC_PAYLOADS["TC02"])
    d2 = r2.get_json()
    assert r2.status_code == 200 and d2["success"]
    assert d2["result"]["predicted_label"] == 0
    print(f"[PASS] TC02 (Bình thường): Prob={d2['result']['risk_probability_pct']}%, Latency={d2['result']['latency_ms']} ms")

    # TC03 - Ca biên
    r3 = client.post("/predict", json=TC_PAYLOADS["TC03"])
    d3 = r3.get_json()
    assert r3.status_code == 200 and d3["success"]
    print(f"[PASS] TC03 (Ca biên): Prob={d3['result']['risk_probability_pct']}%, Latency={d3['result']['latency_ms']} ms")

    # TC04 - Cholesterol = 0 -> NaN + cảnh báo
    r4 = client.post("/predict", json=TC_PAYLOADS["TC04"])
    d4 = r4.get_json()
    assert r4.status_code == 200 and d4["success"]
    assert len(d4["warnings"]) >= 1
    print(f"[PASS] TC04 (Chol=0 -> NaN): Prob={d4['result']['risk_probability_pct']}%, Warnings={len(d4['warnings'])}")

    # TC05 - Oldpeak âm hợp lệ
    r5 = client.post("/predict", json=TC_PAYLOADS["TC05"])
    d5 = r5.get_json()
    assert r5.status_code == 200 and d5["success"]
    print(f"[PASS] TC05 (Oldpeak=-0.5): Prob={d5['result']['risk_probability_pct']}%, Latency={d5['result']['latency_ms']} ms")

    # TC06 - Validation chặn lỗi miền giá trị
    r6 = client.post("/predict", json=TC_PAYLOADS["TC06_INVALID"])
    d6 = r6.get_json()
    assert r6.status_code == 400 and not d6["success"]
    print(f"[PASS] TC06 (Validation lỗi): HTTP 400, Errors={d6['errors']}")

    # TC07 - Kiểm chứng đẳng thức cộng tính SHAP 15 -> 11 trên RF
    diff = abs(d1["result"]["additivity_sum"] - d1["result"]["risk_probability_pct"])
    assert diff <= 0.15, f"Sai lệch cộng tính quá lớn: {diff}"
    print(f"[PASS] TC07 (Cộng tính SHAP): base+sum={d1['result']['additivity_sum']}% vs prob={d1['result']['risk_probability_pct']}% (diff={diff:.2f}%)")

    # TC08 - Chế độ so sánh cả 5 mô hình
    tc8_payload = dict(TC_PAYLOADS["TC01"])
    tc8_payload["model_key"] = "all"
    r8 = client.post("/predict", json=tc8_payload)
    d8 = r8.get_json()
    assert r8.status_code == 200 and d8["success"] and d8["mode"] == "all"
    print(f"[PASS] TC08 (So sánh 5 mô hình): {d8['consensus']['text']}, Total Latency={d8['total_latency_ms']} ms")
    for mk, mres in d8["results"].items():
        print(f"       - {mres['model_name']}: {mres['risk_probability_pct']}% ({mres['latency_ms']} ms, {mres['explainer_label']})")

    print("=" * 72)
    print("TẤT CẢ 8 TEST CASES (TC01–TC08) ĐỀU ĐẠT!")

if __name__ == "__main__":
    run_tests()
