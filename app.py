from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import mysql.connector
import re

app = Flask(__name__)
app.secret_key = 'change-this-to-a-random-secret-in-production'

# ── DB Config — update password below ───────────────────────────────────────
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'exam_portal',
    'port': 3306,
}


def get_db():
    """Return a new MySQL connection with dict cursor."""
    conn = mysql.connector.connect(**DB_CONFIG)
    return conn


# ── Decorators ──────────────────────────────────────────────────────────────
def student_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'student_id' not in session:
            flash('Please login as a student to continue.', 'warning')
            return redirect(url_for('student_login'))
        return f(*args, **kwargs)
    return decorated


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'admin_id' not in session:
            flash('Please login as admin to continue.', 'warning')
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated


# ── Home ─────────────────────────────────────────────────────────────────────
@app.route('/')
def index():
    return render_template('index.html')


# ══════════════════════════════════════════════════════════════════════════════
#  STUDENT ROUTES
# ══════════════════════════════════════════════════════════════════════════════

@app.route('/student/login', methods=['GET', 'POST'])
def student_login():
    if 'student_id' in session:
        return redirect(url_for('student_dashboard'))
    if request.method == 'POST':
        email = request.form['email'].strip()
        password = request.form['password']
        conn = get_db()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM students WHERE email = %s", (email,))
        student = cur.fetchone()
        cur.close(); conn.close()
        if student and check_password_hash(student['password'], password):
            session['student_id'] = student['id']
            session['student_name'] = student['name']
            flash('Welcome back, ' + student['name'] + '!', 'success')
            return redirect(url_for('student_dashboard'))
        flash('Invalid email or password.', 'danger')
    return render_template('student_login.html')


@app.route('/student/register', methods=['GET', 'POST'])
def student_register():
    if request.method == 'POST':
        name        = request.form['name'].strip()
        email       = request.form['email'].strip()
        password    = request.form['password']
        roll_number = request.form['roll_number'].strip()
        phone       = request.form.get('phone', '').strip()
        department  = request.form.get('department', '').strip()

        if not re.match(r'^[^@]+@[^@]+\.[^@]+$', email):
            flash('Invalid email address.', 'danger')
            return render_template('student_register.html')

        hashed_pw = generate_password_hash(password)
        try:
            conn = get_db()
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO students (name, email, password, roll_number, phone, department) "
                "VALUES (%s,%s,%s,%s,%s,%s)",
                (name, email, hashed_pw, roll_number, phone, department)
            )
            conn.commit()
            cur.close(); conn.close()
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('student_login'))
        except mysql.connector.IntegrityError:
            flash('Email or Roll Number already exists.', 'danger')
    return render_template('student_register.html')


@app.route('/student/dashboard')
@student_required
def student_dashboard():
    conn = get_db()
    cur = conn.cursor(dictionary=True)

    cur.execute("""
        SELECT e.* FROM exams e
        WHERE e.status = 'upcoming'
          AND e.id NOT IN (
              SELECT exam_id FROM registrations WHERE student_id = %s
          )
        ORDER BY e.exam_date ASC
    """, (session['student_id'],))
    available_exams = cur.fetchall()

    cur.execute("""
        SELECT r.*, e.title, e.subject, e.exam_date, e.start_time,
               e.end_time, e.venue, e.status AS exam_status
        FROM registrations r
        JOIN exams e ON r.exam_id = e.id
        WHERE r.student_id = %s
        ORDER BY r.registered_at DESC
    """, (session['student_id'],))
    my_registrations = cur.fetchall()

    cur.close(); conn.close()
    return render_template('student_dashboard.html',
                           available_exams=available_exams,
                           my_registrations=my_registrations)


@app.route('/student/register_exam/<int:exam_id>', methods=['POST'])
@student_required
def register_for_exam(exam_id):
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM exams WHERE id = %s AND status = 'upcoming'", (exam_id,))
    exam = cur.fetchone()
    if not exam:
        cur.close(); conn.close()
        flash('Exam not found or not available.', 'danger')
        return redirect(url_for('student_dashboard'))
    if exam['registered_seats'] >= exam['total_seats']:
        cur.close(); conn.close()
        flash('Sorry, this exam is fully booked.', 'danger')
        return redirect(url_for('student_dashboard'))
    try:
        cur.execute(
            "INSERT INTO registrations (student_id, exam_id) VALUES (%s, %s)",
            (session['student_id'], exam_id)
        )
        cur.execute(
            "UPDATE exams SET registered_seats = registered_seats + 1 WHERE id = %s",
            (exam_id,)
        )
        conn.commit()
        flash('Successfully registered for ' + exam['title'] + '!', 'success')
    except mysql.connector.IntegrityError:
        flash('You are already registered for this exam.', 'warning')
    finally:
        cur.close(); conn.close()
    return redirect(url_for('student_dashboard'))


@app.route('/student/logout')
def student_logout():
    session.pop('student_id', None)
    session.pop('student_name', None)
    flash('Logged out successfully.', 'info')
    return redirect(url_for('student_login'))


# ══════════════════════════════════════════════════════════════════════════════
#  ADMIN ROUTES
# ══════════════════════════════════════════════════════════════════════════════

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if 'admin_id' in session:
        return redirect(url_for('admin_dashboard'))
    if request.method == 'POST':
        email    = request.form['email'].strip()
        password = request.form['password']
        conn = get_db()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM admins WHERE email = %s", (email,))
        admin = cur.fetchone()
        cur.close(); conn.close()
        if admin and check_password_hash(admin['password'], password):
            session['admin_id']   = admin['id']
            session['admin_name'] = admin['name']
            flash('Welcome, ' + admin['name'] + '!', 'success')
            return redirect(url_for('admin_dashboard'))
        flash('Invalid admin credentials.', 'danger')
    return render_template('admin_login.html')


@app.route('/admin/dashboard')
@admin_required
def admin_dashboard():
    conn = get_db()
    cur = conn.cursor(dictionary=True)

    cur.execute("SELECT COUNT(*) AS total FROM students")
    total_students = cur.fetchone()['total']

    cur.execute("SELECT COUNT(*) AS total FROM exams")
    total_exams = cur.fetchone()['total']

    cur.execute("SELECT COUNT(*) AS total FROM registrations WHERE status = 'pending'")
    pending = cur.fetchone()['total']

    cur.execute("SELECT COUNT(*) AS total FROM registrations WHERE status = 'approved'")
    approved = cur.fetchone()['total']

    cur.execute("""
        SELECT e.*, COUNT(r.id) AS reg_count
        FROM exams e
        LEFT JOIN registrations r ON e.id = r.exam_id
        GROUP BY e.id
        ORDER BY e.created_at DESC
        LIMIT 5
    """)
    recent_exams = cur.fetchall()

    cur.close(); conn.close()
    return render_template('admin_dashboard.html',
                           total_students=total_students,
                           total_exams=total_exams,
                           pending=pending,
                           approved=approved,
                           recent_exams=recent_exams)


@app.route('/admin/exams', methods=['GET', 'POST'])
@admin_required
def admin_exams():
    conn = get_db()
    cur = conn.cursor(dictionary=True)

    if request.method == 'POST':
        data = (
            request.form['title'],
            request.form['subject'],
            request.form.get('description', ''),
            request.form['exam_date'],
            request.form['start_time'],
            request.form['end_time'],
            request.form.get('venue', ''),
            int(request.form['total_seats']),
            float(request.form.get('fee', 0)),
            session['admin_id']
        )
        cur.execute("""
            INSERT INTO exams
              (title, subject, description, exam_date, start_time, end_time,
               venue, total_seats, fee, created_by)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """, data)
        conn.commit()
        cur.close(); conn.close()
        flash('Exam created successfully!', 'success')
        return redirect(url_for('admin_exams'))

    cur.execute("""
        SELECT e.*, COUNT(r.id) AS reg_count
        FROM exams e
        LEFT JOIN registrations r ON e.id = r.exam_id
        GROUP BY e.id
        ORDER BY e.exam_date DESC
    """)
    exams = cur.fetchall()
    cur.close(); conn.close()
    return render_template('admin_exams.html', exams=exams)


@app.route('/admin/exams/delete/<int:exam_id>', methods=['POST'])
@admin_required
def delete_exam(exam_id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM registrations WHERE exam_id = %s", (exam_id,))
    cur.execute("DELETE FROM exams WHERE id = %s", (exam_id,))
    conn.commit()
    cur.close(); conn.close()
    flash('Exam deleted.', 'info')
    return redirect(url_for('admin_exams'))


@app.route('/admin/registrations')
@admin_required
def admin_registrations():
    status_filter = request.args.get('status', 'all')
    conn = get_db()
    cur = conn.cursor(dictionary=True)

    base_sql = """
        SELECT r.*, s.name AS student_name, s.email AS student_email,
               s.roll_number, e.title AS exam_title, e.exam_date, e.subject
        FROM registrations r
        JOIN students s ON r.student_id = s.id
        JOIN exams e ON r.exam_id = e.id
    """
    if status_filter != 'all':
        cur.execute(base_sql + " WHERE r.status = %s ORDER BY r.registered_at DESC", (status_filter,))
    else:
        cur.execute(base_sql + " ORDER BY r.registered_at DESC")

    registrations = cur.fetchall()
    cur.close(); conn.close()
    return render_template('admin_registrations.html',
                           registrations=registrations,
                           status_filter=status_filter)


@app.route('/admin/registrations/update/<int:reg_id>', methods=['POST'])
@admin_required
def update_registration(reg_id):
    status  = request.form['status']
    remarks = request.form.get('remarks', '')
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "UPDATE registrations SET status = %s, admin_remarks = %s WHERE id = %s",
        (status, remarks, reg_id)
    )
    conn.commit()
    cur.close(); conn.close()
    flash('Registration status updated.', 'success')
    return redirect(url_for('admin_registrations'))


@app.route('/admin/students')
@admin_required
def admin_students():
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    cur.execute("""
        SELECT s.*, COUNT(r.id) AS reg_count
        FROM students s
        LEFT JOIN registrations r ON s.id = r.student_id
        GROUP BY s.id
        ORDER BY s.created_at DESC
    """)
    students = cur.fetchall()
    cur.close(); conn.close()
    return render_template('admin_students.html', students=students)


@app.route('/admin/logout')
def admin_logout():
    session.pop('admin_id', None)
    session.pop('admin_name', None)
    flash('Logged out successfully.', 'info')
    return redirect(url_for('admin_login'))


if __name__ == '__main__':
    app.run(debug=True)