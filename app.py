from flask import Flask, render_template, request
import qrcode
import sqlite3
from datetime import datetime
import os

app = Flask(__name__,template_folder='template')

# 🔹 Bank interest rates
bank_rates = {
    "SBI": 5.5,
    "HDFC": 6.0,
    "ICICI": 6.5,
    "AXIS": 6.2
}

# 🔹 DB Init
def init_db():
    conn = sqlite3.connect('payments.db')
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            upi TEXT,
            name TEXT,
            amount REAL,
            bank TEXT,
            interest REAL,
            date TEXT
        )
    ''')
    conn.commit()
    conn.close()

init_db()

@app.route('/', methods=['GET', 'POST'])
def index():
    qr_path = None
    interest = None
    selected_bank = None

    if request.method == 'POST':
        upi = request.form['upi']
        name = request.form.get('name', 'User')
        amount = float(request.form['amount'])
        bank = request.form['bank']

        rate = bank_rates.get(bank, 0)
        interest = (amount * rate) / 100
        selected_bank = bank

        # 🔹 Ensure static folder
        if not os.path.exists("static"):
            os.makedirs("static")

        # 🔹 QR Generate
        upi_link = f"upi://pay?pa={upi}&pn={name}&am={amount}&cu=INR"
        img = qrcode.make(upi_link)
        qr_path = os.path.join("static", "qr.png")
        img.save(qr_path)

        # 🔹 Save DB
        conn = sqlite3.connect('payments.db')
        c = conn.cursor()
        c.execute('''
            INSERT INTO history (upi, name, amount, bank, interest, date)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (upi, name, amount, bank, interest,
              datetime.now().strftime("%d-%m-%Y %H:%M")))
        conn.commit()
        conn.close()

    return render_template('index.html',
                           qr_path=qr_path,
                           interest=interest,
                           banks=bank_rates,
                           selected_bank=selected_bank)

@app.route('/history')
def history():
    conn = sqlite3.connect('payments.db')
    c = conn.cursor()
    c.execute("SELECT * FROM history ORDER BY id DESC")
    data = c.fetchall()
    conn.close()

    return render_template('history.html', history=data)

if __name__ == '__main__':
    app.run(debug=True)