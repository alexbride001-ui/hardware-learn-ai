"""
Pelatihan model prediksi HARDWARE LEARN AI
Dataset: dataset_simulasi_hardware_learn_ai.csv
Catatan: dataset bersifat sintetis/simulasi, bukan data siswa nyata.
"""

import pandas as pd
import joblib
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

DATASET_FILE = "dataset_simulasi_hardware_learn_ai.csv"
MODEL_FILE = "model_hardware_learn_ai.pkl"

FEATURES = [
    "pretest_score",
    "practice_score",
    "study_time_minutes",
    "quiz_attempts",
    "completion_rate",
]
TARGET = "learning_level"


def main():
    print("Membaca dataset...")
    data = pd.read_csv(DATASET_FILE)

    required_columns = FEATURES + [TARGET]
    missing = [column for column in required_columns if column not in data.columns]
    if missing:
        raise ValueError(f"Kolom berikut tidak ditemukan: {missing}")

    X = data[FEATURES]
    y = data[TARGET]

    print(f"Jumlah data: {len(data)}")
    print("\nDistribusi kategori:")
    print(y.value_counts())

    # 80% data untuk pelatihan, 20% untuk pengujian.
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42, stratify=y
    )

    print("\nMelatih Random Forest Classifier...")
    model = RandomForestClassifier(
        n_estimators=200,
        random_state=42,
        class_weight="balanced",
        min_samples_leaf=2
    )
    model.fit(X_train, y_train)

    predictions = model.predict(X_test)
    accuracy = accuracy_score(y_test, predictions)

    print("\n=== HASIL PENGUJIAN MODEL ===")
    print(f"Akurasi data uji: {accuracy:.2%}")
    print("\nClassification report:")
    print(classification_report(y_test, predictions, zero_division=0))
    print("Confusion matrix (urutan kelas: Rendah, Sedang, Tinggi):")
    labels = ["Rendah", "Sedang", "Tinggi"]
    print(confusion_matrix(y_test, predictions, labels=labels))

    # Simpan model beserta urutan fitur agar bisa digunakan oleh aplikasi Flask.
    joblib.dump(
        {"model": model, "features": FEATURES, "labels": labels},
        MODEL_FILE
    )
    print(f"\nModel berhasil disimpan sebagai: {MODEL_FILE}")
    print("Ingat: hasil ini hanya mengukur pembelajaran pada dataset simulasi.")


if __name__ == "__main__":
    main()
