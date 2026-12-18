import sqlite3
from pathlib import Path
from flask import Flask, jsonify, request, send_from_directory

BASE_DIR = Path(__file__).resolve().parent
FRONTEND_DIR = BASE_DIR.parent / "frontend"
DB_PATH = BASE_DIR / "salon.db"

app = Flask(__name__, static_folder=str(FRONTEND_DIR), static_url_path="")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    with get_db() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS clients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                phone TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS masters (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                specialization TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS services (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                price REAL NOT NULL,
                duration_min INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS appointments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                client_id INTEGER NOT NULL,
                master_id INTEGER NOT NULL,
                service_id INTEGER NOT NULL,
                visit_datetime TEXT NOT NULL,
                status TEXT DEFAULT 'Запланирован',
                FOREIGN KEY (client_id) REFERENCES clients (id),
                FOREIGN KEY (master_id) REFERENCES masters (id),
                FOREIGN KEY (service_id) REFERENCES services (id)
            );
        """)
        if conn.execute("SELECT COUNT(*) FROM masters").fetchone()[0] == 0:
            conn.executemany(
                "INSERT INTO masters (full_name, specialization) VALUES (?, ?)",
                [
                    ("Анна Смирнова", "Стилист-парикмахер"),
                    ("Елена Волкова", "Мастер маникюра"),
                    ("Ольга Соколова", "Косметолог-эстетист"),
                ],
            )
            conn.executemany(
                "INSERT INTO services (title, price, duration_min) VALUES (?, ?, ?)",
                [
                    ("Стрижка и укладка", 2500, 60),
                    ("Маникюр с покрытием", 1800, 90),
                    ("Окрашивание волос", 5500, 150),
                    ("Уходовая процедура для лица", 3200, 60),
                ],
            )
            conn.executemany(
                "INSERT INTO clients (full_name, phone) VALUES (?, ?)",
                [("Мария Иванова", "+7 (999) 111-22-33")],
            )

@app.route("/")
def serve_frontend():
    return send_from_directory(app.static_folder, "index.html")

@app.get("/api/init-data")
def get_init_data():
    with get_db() as conn:
        clients = [dict(r) for r in conn.execute("SELECT * FROM clients ORDER BY id DESC")]
        masters = [dict(r) for r in conn.execute("SELECT * FROM masters")]
        services = [dict(r) for r in conn.execute("SELECT * FROM services")]
        appointments = [
            dict(r)
            for r in conn.execute("""
                SELECT a.id, c.full_name AS client, c.phone, m.full_name AS master,
                       s.title AS service, s.price, a.visit_datetime, a.status
                FROM appointments a
                JOIN clients c ON a.client_id = c.id
                JOIN masters m ON a.master_id = m.id
                JOIN services s ON a.service_id = s.id
                ORDER BY a.visit_datetime DESC
            """)
        ]
        revenue = conn.execute("""
            SELECT COALESCE(SUM(s.price), 0)
            FROM appointments a
            JOIN services s ON a.service_id = s.id
            WHERE a.status = 'Выполнен'
        """).fetchone()[0]

    return jsonify({
        "clients": clients,
        "masters": masters,
        "services": services,
        "appointments": appointments,
        "revenue": revenue,
    })

@app.post("/api/clients")
def create_client():
    data = request.get_json() or {}
    full_name = (data.get("full_name") or "").strip()
    phone = (data.get("phone") or "").strip()
    if not full_name or not phone:
        return jsonify({"error": "Заполните ФИО и телефон"}), 400

    with get_db() as conn:
        cur = conn.execute(
            "INSERT INTO clients (full_name, phone) VALUES (?, ?)",
            (full_name, phone),
        )
    return jsonify({"id": cur.lastrowid, "full_name": full_name, "phone": phone}), 201

@app.post("/api/appointments")
def create_appointment():
    data = request.get_json() or {}
    required = ("client_id", "master_id", "service_id", "visit_datetime")
    if not all(data.get(k) for k in required):
        return jsonify({"error": "Заполните все поля записи"}), 400

    visit_dt = str(data["visit_datetime"]).replace("T", " ")
    with get_db() as conn:
        cur = conn.execute(
            """
            INSERT INTO appointments (client_id, master_id, service_id, visit_datetime)
            VALUES (?, ?, ?, ?)
            """,
            (data["client_id"], data["master_id"], data["service_id"], visit_dt),
        )
    return jsonify({"id": cur.lastrowid}), 201

@app.patch("/api/appointments/<int:app_id>/complete")
def complete_appointment(app_id):
    with get_db() as conn:
        conn.execute(
            "UPDATE appointments SET status = 'Выполнен' WHERE id = ?",
            (app_id,),
        )
    return jsonify({"status": "ok"})

@app.delete("/api/appointments/<int:app_id>")
def delete_appointment(app_id):
    with get_db() as conn:
        conn.execute("DELETE FROM appointments WHERE id = ?", (app_id,))
    return jsonify({"status": "deleted"})

if __name__ == "__main__":
    init_db()
    app.run(debug=True)