import sqlite3
import os
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)
DB_FILE = 'database.db'

def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS entries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            mood INTEGER,
            stress INTEGER,
            sleep_hours REAL,
            risk_level TEXT,
            date TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def calculate_risk(mood, stress, sleep_hours):
    # HIGH RISK
    if (mood <= 2 and stress >= 4) or (sleep_hours < 5):
        return "High Risk"
    # MEDIUM RISK
    if (mood == 3 and stress >= 3) or (5 <= sleep_hours <= 6):
        return "Medium Risk"
    # LOW RISK
    if mood >= 4 and stress <= 2 and sleep_hours >= 6:
        return "Low Risk"
    # Priority order fallback
    return "Medium Risk"

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        try:
            mood = int(request.form.get('mood'))
            stress = int(request.form.get('stress'))
            sleep_hours = float(request.form.get('sleep_hours'))
            
            risk_level = calculate_risk(mood, stress, sleep_hours)
            
            conn = sqlite3.connect(DB_FILE)
            c = conn.cursor()
            c.execute('''
                INSERT INTO entries (mood, stress, sleep_hours, risk_level, date)
                VALUES (?, ?, ?, ?, ?)
            ''', (mood, stress, sleep_hours, risk_level, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
            conn.commit()
            conn.close()
            
            return redirect(url_for('dashboard'))
        except (ValueError, TypeError):
            return "Invalid input data. Please go back and make sure all fields are filled out correctly.", 400
        except sqlite3.Error:
            return "Database connectivity error. Please try again later.", 500
            
    return render_template('index.html')

@app.route('/dashboard')
def dashboard():
    try:
        conn = sqlite3.connect(DB_FILE)
        conn.row_factory = sqlite3.Row
        c = conn.cursor()
        c.execute('SELECT * FROM entries ORDER BY date DESC')
        entries = c.fetchall()
        
        # Fetch mood history for the chart
        c.execute('SELECT date, mood FROM entries ORDER BY date ASC LIMIT 10')
        trend_entries = c.fetchall()
        conn.close()
        
        latest_risk = entries[0]['risk_level'] if entries else "No Data"
        
        dates = [entry['date'].split()[0] for entry in trend_entries]
        moods = [entry['mood'] for entry in trend_entries]
        
        return render_template('dashboard.html', 
                               entries=entries, 
                               latest_risk=latest_risk, 
                               dates=dates, 
                               moods=moods)
    except sqlite3.Error:
        return "Failed to read database.", 500

if __name__ == '__main__':
    # Initialize DB before running
    init_db()
    # Run the application locally on standard port
    app.run(host='127.0.0.1', port=5000, debug=True)
