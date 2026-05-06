from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3
import os

app = Flask(__name__)
# هذا المفتاح ضروري لتفعيل نظام "الجلسات" لتذكر دخول المسؤول
app.secret_key = 'ado_net_secure_key_2026'

# كلمة المرور الخاصة بالمسؤول
ADMIN_PASSWORD = "20002006"

def get_db_connection():
    db_path = os.path.join(os.path.dirname(__file__), 'database.db')
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['POST'])
def login():
    seat_number = request.form.get('SeatNumber')
    password = request.form.get('Password')
    
    conn = get_db_connection()
    student = conn.execute('SELECT * FROM Students WHERE SeatNumber = ? AND Password = ?',
                         (seat_number, password)).fetchone()
    conn.close()

    if student:
        return render_template('result.html', 
                               name=student['Name'], 
                               grade=student['Grade'], 
                               result=student['Result'])
    else:
        return render_template('error.html')

# --- لوحة التحكم (الدخول محمي بملف admin_login.html) ---
@app.route('/admin', methods=['GET', 'POST'])
def admin():
    if request.method == 'POST':
        entered_password = request.form.get('admin_pwd')
        if entered_password == ADMIN_PASSWORD:
            session['is_admin'] = True
            return redirect(url_for('admin'))
        else:
         return render_template('error.html')

    # استخدام ملف القالب بدلاً من الكود النصي لتحسين المظهر
    if not session.get('is_admin'):
        return render_template('admin_login.html')

    conn = get_db_connection()
    all_students = conn.execute('SELECT * FROM Students').fetchall()
    conn.close()
    return render_template('admin.html', students=all_students)

@app.route('/add_student', methods=['POST'])
def add_student():
    if not session.get('is_admin'): return redirect(url_for('admin'))
    
    seat = request.form['SeatNumber']
    name = request.form['Name']
    grade = int(request.form['Grade'])
    pwd = request.form['Password']
    res = "ناجح" if grade >= 50 else "راسب"

    conn = get_db_connection()
    try:
        conn.execute('INSERT INTO Students (SeatNumber, Name, Grade, Password, Result) VALUES (?, ?, ?, ?, ?)',
                     (seat, name, grade, pwd, res))
        conn.commit()
    except:
        return "رقم القيد موجود مسبقاً!"
    finally:
        conn.close()
    
    return redirect(url_for('admin'))

@app.route('/delete_student/<seat_number>')
def delete_student(seat_number):
    if not session.get('is_admin'): return redirect(url_for('admin'))
    
    conn = get_db_connection()
    conn.execute('DELETE FROM Students WHERE SeatNumber = ?', (seat_number,))
    conn.commit()
    conn.close()
    return redirect(url_for('admin'))

@app.route('/logout_admin')
def logout_admin():
    session.pop('is_admin', None)
    return redirect(url_for('admin'))

if __name__ == '__main__':
    app.run(debug=True)