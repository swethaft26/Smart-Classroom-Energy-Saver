
import sqlite3
import math
import os
from datetime import datetime
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "energy_history.db")

LIGHT_POWER = 40
FAN_POWER = 75


def init_db():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS energy_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT DEFAULT CURRENT_TIMESTAMP,
            light_hours REAL NOT NULL,
            fan_hours REAL NOT NULL,
            energy_kwh REAL NOT NULL,
            electricity_cost REAL NOT NULL
        )
    """)

    cursor.execute("PRAGMA table_info(energy_history)")
    columns = [column[1] for column in cursor.fetchall()]

    if "unit_rate" not in columns:
        cursor.execute("""
            ALTER TABLE energy_history
            ADD COLUMN unit_rate REAL DEFAULT 8
        """)

    conn.commit()
    conn.close()


@app.route("/")
def home():
    return render_template("index.html")


# Save Energy Details
@app.route("/save_energy", methods=["POST"])
def save_energy():
    try:
        data = request.get_json()

        if not data:
            return jsonify({
                "success": False,
                "message": "No data received"
            }), 400

        light_hours = float(data.get("light_hours", 0))
        fan_hours = float(data.get("fan_hours", 0))
        unit_rate = float(data.get("unit_rate", 8))

        values = [light_hours, fan_hours, unit_rate]

        if not all(math.isfinite(value) for value in values):
            return jsonify({
                "success": False,
                "message": "Please enter valid numbers"
            }), 400

        if not (0 <= light_hours <= 24):
            return jsonify({
                "success": False,
                "message": "Light hours must be between 0 and 24"
            }), 400

        if not (0 <= fan_hours <= 24):
            return jsonify({
                "success": False,
                "message": "Fan hours must be between 0 and 24"
            }), 400

        if unit_rate < 0:
            return jsonify({
                "success": False,
                "message": "Electricity rate cannot be negative"
            }), 400

        light_energy = LIGHT_POWER * light_hours
        fan_energy = FAN_POWER * fan_hours

        total_energy = (light_energy + fan_energy) / 1000
        electricity_cost = total_energy * unit_rate

        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO energy_history
            (date, light_hours, fan_hours, energy_kwh,
             electricity_cost, unit_rate)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            light_hours,
            fan_hours,
            total_energy,
            electricity_cost,
            unit_rate
        ))

        conn.commit()
        conn.close()

        return jsonify({
            "success": True,
            "energy": round(total_energy, 3),
            "cost": round(electricity_cost, 2),
            "message": "Energy details saved successfully"
        })

    except (ValueError, TypeError):
        return jsonify({
            "success": False,
            "message": "Invalid input values"
        }), 400

    except Exception as error:
        return jsonify({
            "success": False,
            "message": str(error)
        }), 500


# Energy Usage History
@app.route("/energy_history")
def energy_history():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM energy_history
        ORDER BY id DESC
    """)

    records = [dict(row) for row in cursor.fetchall()]
    conn.close()

    return jsonify(records)


# Daily Energy Graph Data
@app.route("/energy-data")
def energy_data():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            DATE(date),
            ROUND(SUM(energy_kwh), 3)
        FROM energy_history
        GROUP BY DATE(date)
        ORDER BY DATE(date) ASC
    """)

    records = cursor.fetchall()
    conn.close()

    return jsonify({
        "dates": [record[0] for record in records],
        "energy": [record[1] for record in records]
    })


# Admin Dashboard Statistics
@app.route("/dashboard-stats")
def dashboard_stats():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            COALESCE(SUM(energy_kwh), 0),
            COALESCE(SUM(electricity_cost), 0),
            COUNT(*),
            COUNT(DISTINCT DATE(date))
        FROM energy_history
    """)

    total_energy, total_cost, total_records, total_days = cursor.fetchone()

    average_daily_usage = (
        total_energy / total_days if total_days > 0 else 0
    )

    conn.close()

    return jsonify({
        "total_energy": round(total_energy, 3),
        "total_cost": round(total_cost, 2),
        "average_daily_usage": round(average_daily_usage, 3),
        "total_records": total_records,
        "total_days": total_days
    })


# Monthly Energy Comparison
@app.route("/monthly-energy-data")
def monthly_energy_data():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            strftime('%Y-%m', date) AS month,
            ROUND(SUM(energy_kwh), 3) AS total_energy,
            ROUND(SUM(electricity_cost), 2) AS total_cost
        FROM energy_history
        GROUP BY strftime('%Y-%m', date)
        ORDER BY month ASC
    """)

    records = cursor.fetchall()
    conn.close()

    return jsonify({
        "months": [record[0] for record in records],
        "energy": [record[1] for record in records],
        "cost": [record[2] for record in records]
    })


# Date-wise Energy Report
@app.route("/date-range-report")
def date_range_report():
    start_date = request.args.get("start_date", "")
    end_date = request.args.get("end_date", "")

    try:
        start = datetime.strptime(start_date, "%Y-%m-%d").date()
        end = datetime.strptime(end_date, "%Y-%m-%d").date()

        if start > end:
            return jsonify({
                "success": False,
                "message": "Start date cannot be after end date"
            }), 400

    except ValueError:
        return jsonify({
            "success": False,
            "message": "Please provide valid start and end dates"
        }), 400

    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            DATE(date) AS usage_date,
            COUNT(*) AS total_records,
            ROUND(SUM(energy_kwh), 3) AS total_energy,
            ROUND(SUM(electricity_cost), 2) AS total_cost
        FROM energy_history
        WHERE DATE(date) BETWEEN ? AND ?
        GROUP BY DATE(date)
        ORDER BY DATE(date) ASC
    """, (start_date, end_date))

    records = [dict(row) for row in cursor.fetchall()]
    conn.close()

    return jsonify({
        "success": True,
        "records": records
    })


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
