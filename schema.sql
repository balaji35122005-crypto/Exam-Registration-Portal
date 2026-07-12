-- Online Exam Registration & Management System
-- MySQL Schema

CREATE DATABASE IF NOT EXISTS exam_portal;
USE exam_portal;

-- Admins table
CREATE TABLE IF NOT EXISTS admins (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Students table
CREATE TABLE IF NOT EXISTS students (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    roll_number VARCHAR(50) UNIQUE NOT NULL,
    phone VARCHAR(20),
    department VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Exams table
CREATE TABLE IF NOT EXISTS exams (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    subject VARCHAR(150) NOT NULL,
    description TEXT,
    exam_date DATE NOT NULL,
    start_time TIME NOT NULL,
    end_time TIME NOT NULL,
    venue VARCHAR(200),
    total_seats INT NOT NULL DEFAULT 50,
    registered_seats INT NOT NULL DEFAULT 0,
    fee DECIMAL(10, 2) DEFAULT 0.00,
    status ENUM('upcoming', 'ongoing', 'completed', 'cancelled') DEFAULT 'upcoming',
    created_by INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (created_by) REFERENCES admins(id)
);

-- Registrations table
CREATE TABLE IF NOT EXISTS registrations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    exam_id INT NOT NULL,
    status ENUM('pending', 'approved', 'rejected') DEFAULT 'pending',
    registered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    admin_remarks TEXT,
    FOREIGN KEY (student_id) REFERENCES students(id),
    FOREIGN KEY (exam_id) REFERENCES exams(id),
    UNIQUE KEY unique_registration (student_id, exam_id)
);

-- NOTE: the default admin account is created by running `python create_admin.py`
-- after this schema is loaded (see README). Do not insert a placeholder admin
-- row here — a fake password hash would make admin login permanently fail.

-- Sample exams
INSERT IGNORE INTO exams (title, subject, description, exam_date, start_time, end_time, venue, total_seats, fee, status, created_by) VALUES
('Mid-Semester Mathematics', 'Mathematics', 'Covers Calculus, Linear Algebra and Statistics', '2026-08-15', '09:00:00', '12:00:00', 'Hall A - Block 1', 100, 250.00, 'upcoming', 1),
('Physics Practical Exam', 'Physics', 'Practical examination covering optics and mechanics', '2026-08-20', '10:00:00', '13:00:00', 'Physics Lab - Block 2', 40, 150.00, 'upcoming', 1),
('Computer Science Theory', 'Computer Science', 'Data Structures, Algorithms and OS concepts', '2026-09-01', '14:00:00', '17:00:00', 'Hall B - Block 3', 80, 200.00, 'upcoming', 1);
