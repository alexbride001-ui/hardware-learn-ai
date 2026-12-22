from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from pathlib import Path
from functools import wraps
from datetime import datetime
import sqlite3
import joblib
import pandas as pd

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "kunci-lokal-untuk-pengembangan")
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "hardware_learn.db"
MODEL_PATH = BASE_DIR / "model_hardware_learn_ai.pkl"

QUESTIONS = [
    ("Apa yang dimaksud perangkat keras komputer?", ["Program untuk menjalankan komputer", "Komponen fisik komputer yang dapat dilihat dan disentuh", "Kumpulan data di internet", "Bahasa pemrograman"], 1),
    ("Komponen yang berfungsi sebagai pusat pemrosesan instruksi adalah ...", ["Monitor", "Keyboard", "CPU/Processor", "Speaker"], 2),
    ("RAM digunakan untuk ...", ["Menyimpan data sementara saat komputer bekerja", "Mencetak dokumen", "Menampilkan gambar", "Menghubungkan komputer ke listrik"], 0),
    ("Perangkat yang digunakan untuk memasukkan teks adalah ...", ["Monitor", "Keyboard", "Speaker", "Proyektor"], 1),
    ("Manakah yang termasuk perangkat output?", ["Mouse", "Scanner", "Mikrofon", "Monitor"], 3),
    ("Motherboard berfungsi untuk ...", ["Mendinginkan ruangan", "Menghubungkan berbagai komponen komputer", "Mencetak gambar", "Menyimpan file secara daring"], 1),
    ("Contoh media penyimpanan data adalah ...", ["SSD", "Mouse", "Webcam", "Keyboard"], 0),
    ("Perangkat yang mengubah dokumen fisik menjadi bentuk digital adalah ...", ["Speaker", "Scanner", "Printer", "Monitor"], 1),
    ("GPU terutama berperan dalam pemrosesan ...", ["Suara", "Jaringan", "Grafis atau gambar", "Ketikan"], 2),
    ("Manakah pasangan perangkat input yang benar?", ["Monitor dan speaker", "Printer dan proyektor", "Keyboard dan mouse", "Monitor dan printer"], 2),
]
TOPICS = {
    "input": ("Perangkat Input", "Perangkat input digunakan untuk memasukkan data atau instruksi ke komputer.", ["Keyboard", "Mouse", "Scanner", "Mikrofon"]),
    "process": ("Perangkat Proses", "Perangkat proses mengolah data dan menjalankan instruksi.", ["Processor (CPU)", "RAM", "Motherboard", "GPU"]),
    "output": ("Perangkat Output", "Perangkat output menyajikan hasil pengolahan data kepada pengguna.", ["Monitor", "Printer", "Speaker", "Proyektor"]),
    "storage": ("Perangkat Penyimpanan", "Perangkat penyimpanan menyimpan data, baik sementara maupun jangka panjang.", ["Hard disk (HDD)", "Solid State Drive (SSD)", "Flash drive", "Kartu memori"]),
}

# Load the trained model once when the application starts.
MODEL_BUNDLE = None
MODEL_ERROR = None
try:
    if MODEL_PATH.exists():
        MODEL_BUNDLE = joblib.load(MODEL_PATH)
    else:
        MODEL_ERROR = f"File model tidak ditemukan: {MODEL_PATH.name}"
except Exception as exc:
    MODEL_ERROR = f"Model gagal dimuat: {exc}"


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_db() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL, password TEXT NOT NULL)""")
        db.execute("""CREATE TABLE IF NOT EXISTS attempts (
            id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
            test_type TEXT NOT NULL, score INTEGER NOT NULL, correct INTEGER NOT NULL,
            total INTEGER NOT NULL, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id))""")
        db.execute("""CREATE TABLE IF NOT EXISTS material_progress (
            id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
            topic TEXT NOT NULL, total_seconds INTEGER NOT NULL DEFAULT 0,
            completed INTEGER NOT NULL DEFAULT 0,
            UNIQUE(user_id, topic), FOREIGN KEY(user_id) REFERENCES users(id))""")
        db.commit()


def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            flash("Silakan masuk terlebih dahulu.", "warning")
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper


def get_student_features(user_id, current_test_type, current_score):
    with get_db() as db:
        pre = db.execute("SELECT score FROM attempts WHERE user_id=? AND test_type='pretest' ORDER BY id DESC LIMIT 1", (user_id,)).fetchone()
        attempts = db.execute("SELECT score, test_type FROM attempts WHERE user_id=? ORDER BY id", (user_id,)).fetchall()
        progress = db.execute("SELECT total_seconds, completed FROM material_progress WHERE user_id=?", (user_id,)).fetchall()
    pretest_score = int(pre["score"]) if pre else int(current_score)
    # Practice score uses the latest non-pretest assessment; when none exists, use the current assessment.
    practice_rows = [row for row in attempts if row["test_type"] != "pretest"]
    practice_score = int(practice_rows[-1]["score"]) if practice_rows else int(current_score)
    study_time_minutes = int(sum(row["total_seconds"] for row in progress) // 60)
    quiz_attempts = max(1, len(attempts))
    completion_rate = round(sum(1 for row in progress if row["completed"]) / len(TOPICS) * 100)
    # Keep extreme values inside the numeric range represented in the synthetic training set.
    features = {
        "pretest_score": max(0, min(100, pretest_score)),
        "practice_score": max(0, min(100, practice_score)),
        "study_time_minutes": max(0, min(79, study_time_minutes)),
        "quiz_attempts": max(1, min(8, quiz_attempts)),
        "completion_rate": max(0, min(100, completion_rate)),
    }
    return features


def predict_learning_level(features):
    if MODEL_BUNDLE is None:
        raise RuntimeError(MODEL_ERROR or "Model prediksi belum tersedia.")
    model = MODEL_BUNDLE["model"]
    feature_names = MODEL_BUNDLE.get("features", list(features.keys()))
    sample = pd.DataFrame([[features[name] for name in feature_names]], columns=feature_names)
    prediction = str(model.predict(sample)[0])
    confidence = None
    if hasattr(model, "predict_proba"):
        confidence = round(float(max(model.predict_proba(sample)[0])) * 100, 1)
    recommendations = {
        "Tinggi": ("Lanjutkan ke materi pengayaan dan tantangan tentang hubungan antar-komponen komputer.", "success"),
        "Sedang": ("Kerjakan latihan tambahan dan pelajari kembali bagian yang masih belum dikuasai.", "info"),
        "Rendah": ("Pelajari kembali materi dasar secara bertahap, selesaikan setiap modul, kemudian ulangi latihan.", "warning"),
    }
    recommendation, tone = recommendations.get(prediction, recommendations["Sedang"])
    return prediction, recommendation, tone, confidence


@app.route("/")
def index():
    return redirect(url_for("dashboard")) if "user_id" in session else render_template("landing.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not name or not email or len(password) < 6:
            flash("Lengkapi semua data. Kata sandi minimal 6 karakter.", "danger")
            return render_template("register.html")
        try:
            with get_db() as db:
                db.execute("INSERT INTO users(name,email,password) VALUES(?,?,?)", (name, email, generate_password_hash(password)))
                db.commit()
            flash("Pendaftaran berhasil. Silakan masuk.", "success")
            return redirect(url_for("login"))
        except sqlite3.IntegrityError:
            flash("Email sudah terdaftar. Gunakan email lain.", "danger")
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        with get_db() as db:
            user = db.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
        if user and check_password_hash(user["password"], password):
            session.clear(); session["user_id"] = user["id"]; session["name"] = user["name"]
            return redirect(url_for("dashboard"))
        flash("Email atau kata sandi tidak sesuai.", "danger")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear(); flash("Kamu sudah keluar dari akun.", "success")
    return redirect(url_for("index"))

@app.route("/dashboard")
@login_required
def dashboard():
    with get_db() as db:
        attempts = db.execute("SELECT * FROM attempts WHERE user_id=? ORDER BY id DESC LIMIT 6", (session["user_id"],)).fetchall()
        pre = db.execute("SELECT * FROM attempts WHERE user_id=? AND test_type='pretest' ORDER BY id DESC LIMIT 1", (session["user_id"],)).fetchone()
        post = db.execute("SELECT * FROM attempts WHERE user_id=? AND test_type='posttest' ORDER BY id DESC LIMIT 1", (session["user_id"],)).fetchone()
        completed = db.execute("SELECT COUNT(*) AS n FROM material_progress WHERE user_id=? AND completed=1", (session["user_id"],)).fetchone()["n"]
    return render_template("dashboard.html", attempts=attempts, pre=pre, post=post, completed=completed, total_materials=len(TOPICS))

@app.route("/materials")
@login_required
def materials():
    with get_db() as db:
        progress_rows = db.execute("SELECT topic, completed FROM material_progress WHERE user_id=?", (session["user_id"],)).fetchall()
    progress = {row["topic"]: bool(row["completed"]) for row in progress_rows}
    return render_template("materials.html", progress=progress)

@app.route("/materials/<topic>", methods=["GET", "POST"])
@login_required
def material_detail(topic):
    if topic not in TOPICS:
        return redirect(url_for("materials"))
    title, description, examples = TOPICS[topic]
    if request.method == "POST":
        started = session.pop(f"material_started_{topic}", None)
        elapsed = max(0, int(datetime.now().timestamp() - started)) if started else 0
        with get_db() as db:
            db.execute("""INSERT INTO material_progress(user_id,topic,total_seconds,completed)
                VALUES(?,?,?,1) ON CONFLICT(user_id,topic) DO UPDATE SET
                total_seconds=material_progress.total_seconds+excluded.total_seconds, completed=1""",
                (session["user_id"], topic, elapsed))
            db.commit()
        flash("Materi ditandai selesai. Waktu belajar telah dicatat.", "success")
        return redirect(url_for("materials"))
    session[f"material_started_{topic}"] = datetime.now().timestamp()
    with get_db() as db:
        row = db.execute("SELECT completed FROM material_progress WHERE user_id=? AND topic=?", (session["user_id"], topic)).fetchone()
    return render_template("material_detail.html", title=title, description=description, examples=examples, completed=bool(row and row["completed"]))

@app.route("/quiz/<test_type>", methods=["GET", "POST"])
@login_required
def quiz(test_type):
    if test_type not in ("pretest", "posttest"):
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        correct = sum(1 for i, (_, _, answer) in enumerate(QUESTIONS) if request.form.get(f"q{i}") == str(answer))
        score = round(correct / len(QUESTIONS) * 100)
        with get_db() as db:
            db.execute("INSERT INTO attempts(user_id,test_type,score,correct,total) VALUES(?,?,?,?,?)", (session["user_id"], test_type, score, correct, len(QUESTIONS)))
            db.commit()
        session["latest_result"] = {"type": test_type, "score": score, "correct": correct, "total": len(QUESTIONS)}
        return redirect(url_for("result"))
    return render_template("quiz.html", questions=QUESTIONS, test_type=test_type)

@app.route("/result")
@login_required
def result():
    result_data = session.get("latest_result")
    if not result_data:
        return redirect(url_for("dashboard"))
    try:
        features = get_student_features(session["user_id"], result_data["type"], result_data["score"])
        level, recommendation, tone, confidence = predict_learning_level(features)
        prediction_error = None
    except Exception as exc:
        features = {}
        level, recommendation, tone, confidence = "Prediksi belum tersedia", "Pastikan file model dan dependensinya tersedia, lalu jalankan ulang aplikasi.", "warning", None
        prediction_error = str(exc)
    return render_template("result.html", result=result_data, level=level, recommendation=recommendation, tone=tone,
                           features=features, confidence=confidence, prediction_error=prediction_error)

@app.route("/history")
@login_required
def history():
    with get_db() as db:
        attempts = db.execute("SELECT * FROM attempts WHERE user_id=? ORDER BY id DESC", (session["user_id"],)).fetchall()
    return render_template("history.html", attempts=attempts)

# Inisialisasi database saat aplikasi dimuat
init_db()

if __name__ == "__main__":
    app.run(debug=False)