import sqlite3
import os
from datetime import datetime

# --- تحديد مسار قاعدة البيانات بشكل احترافي ---
# هذا السطر يحدد موقع المجلد الحالي الذي يوجد فيه ملف functions.py
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# دمج المسار مع اسم الملف لضمان الكتابة والقراءة من نفس المكان دائماً
DB_PATH = os.path.join(BASE_DIR, "appointments.db")

def get_connection():
    # الاتصال بالمسار الكامل للملف وليس الاسم فقط
    conn = sqlite3.connect(DB_PATH)
    return conn

def create_table():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS appointments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            date TEXT NOT NULL,
            time TEXT NOT NULL,
            service TEXT NOT NULL,
            status TEXT DEFAULT 'Pending'
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS services (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            service_name TEXT NOT NULL UNIQUE
        )
    ''')
    # إضافة خدمات افتراضية إذا كان الجدول فارغاً
    cursor.execute('SELECT COUNT(*) FROM services')
    if cursor.fetchone()[0] == 0:
        default_services = [('General',), ('Consultation',), ('Repair',)]
        cursor.executemany('INSERT INTO services (service_name) VALUES (?)', default_services)
    
    conn.commit()
    conn.close()

def add_appointment(name, date, time, service, status="Pending"):
    try:
        # التأكد من صحة التاريخ والوقت
        datetime.strptime(date, "%Y-%m-%d")
        datetime.strptime(time, "%H:%M")
        
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO appointments (name, date, time, service, status)
            VALUES (?, ?, ?, ?, ?)
        ''', (name, date, time, service, status))
        conn.commit()
        conn.close()
        return "The appointment has been successfully saved."
    except ValueError:
        return "Error: Incorrect date or time format."
    except Exception as e:
        return f"An error occurred: {e}"

def get_all_appointments():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT id, name, date, time, service, status FROM appointments ORDER BY date, time')
    rows = cursor.fetchall()
    conn.close()
    
    appointments = []
    for row in rows:
        appointments.append({
            "id": row[0],
            "name": row[1],
            "date": row[2],
            "time": row[3],
            "service": row[4],
            "status": row[5]
        })
    return appointments

def update_appointment_db(appointment_id, new_name, new_date, new_time, new_service, new_status):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE appointments 
        SET name = ?, date = ?, time = ?, service = ?, status = ?
        WHERE id = ?
    ''', (new_name, new_date, new_time, new_service, new_status, appointment_id))
    conn.commit()
    conn.close()
    return "Appointment updated successfully!"

def delete_appointment_db(name, date, time):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM appointments WHERE name = ? AND date = ? AND time = ?', (name, date, time))
    conn.commit()
    conn.close()
    return "The appointment has been successfully deleted"

def search_appointment(customer_name):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT name, date, time, service FROM appointments WHERE name LIKE ?', ('%' + customer_name + '%',))
    rows = cursor.fetchall()
    conn.close()
    
    appointments = []
    for row in rows:
        appointments.append({
            "name": row[0],
            "date": row[1],
            "time": row[2],
            "service": row[3]
        })
    return appointments

def add_new_service_db(service_name):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('INSERT INTO services (service_name) VALUES (?)', (service_name,))
        conn.commit()
        conn.close()
        return True
    except:
        return False

def get_all_services_db():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT service_name FROM services')
    services = [row[0] for row in cursor.fetchall()]
    conn.close()
    return services

def delete_service_db(service_name):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM services WHERE service_name = ?', (service_name,))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error deleting service: {e}")
        return False