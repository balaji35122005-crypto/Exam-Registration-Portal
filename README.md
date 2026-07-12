# ExamPortal — Online Exam Registration & Management System

A full-stack web application built with:
- **Frontend**: HTML, CSS, Bootstrap 5, JavaScript
- **Backend**: Python (Flask)
- **Database**: MySQL

---

## 📁 Project Structure

```
exam_app/
├── app.py                  ← Flask routes & logic
├── create_admin.py         ← One-time admin account setup
├── requirements.txt        ← Python dependencies
├── schema.sql              ← MySQL database schema
├── static/
│   ├── css/style.css
│   └── js/main.js
└── templates/
    ├── base.html           ← Shared layout
    ├── index.html          ← Landing page
    ├── student_login.html
    ├── student_register.html
    ├── student_dashboard.html
    ├── admin_login.html
    ├── admin_dashboard.html
    ├── admin_exams.html
    ├── admin_registrations.html
    └── admin_students.html
```

---

## ⚙️ Setup Instructions

### 1. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 2. Set up MySQL database

```bash
mysql -u root -p < schema.sql
```

### 3. Configure database credentials

Edit `app.py` and update:
```python
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'your_mysql_password'  # ← change this
app.config['MYSQL_DB'] = 'exam_portal'
```

Also change `app.secret_key` to a random secure string.

### 4. Create the admin account

```bash
python create_admin.py
```

This creates:
- **Email**: admin@examportal.com  
- **Password**: admin123

### 5. Run the app

```bash
python app.py
```

Visit: `http://127.0.0.1:5000`

---

## 🔑 Default Credentials

| Role  | Email                  | Password  |
|-------|------------------------|-----------|
| Admin | admin@examportal.com   | admin123  |

---

## ✨ Features

### Students
- Register & login
- Browse upcoming exams with seat availability
- Register for exams (one-click)
- Track all registrations + approval status

### Admins
- Separate admin login portal
- Dashboard with live stats (students, exams, pending approvals)
- Create exams with date, time, venue, seats & fee
- Approve / Reject registrations with optional remarks
- View all registered students

---

## 🔒 Security Notes (for production)
- Change `app.secret_key` to a long random string
- Use environment variables for DB credentials (python-dotenv)
- Enable HTTPS
- Add CSRF protection (Flask-WTF)
