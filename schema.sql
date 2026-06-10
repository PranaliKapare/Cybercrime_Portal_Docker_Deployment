-- ============================================
-- CYBER CRIME PORTAL - MySQL Database Schema
-- ============================================

CREATE DATABASE IF NOT EXISTS cybercrime_portal;
USE cybercrime_portal;

-- Users table (citizens, admin, police)
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    phone VARCHAR(15),
    password VARCHAR(255) NOT NULL,
    role ENUM('citizen', 'admin', 'police') DEFAULT 'citizen',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Officers table (police details)
CREATE TABLE IF NOT EXISTS officers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    badge_number VARCHAR(30) UNIQUE NOT NULL,
    department VARCHAR(100),
    rank VARCHAR(50),
    station VARCHAR(100),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Complaints table
CREATE TABLE IF NOT EXISTS complaints (
    id INT AUTO_INCREMENT PRIMARY KEY,
    complaint_number VARCHAR(20) UNIQUE NOT NULL,
    citizen_id INT NOT NULL,
    crime_type ENUM(
        'Online Fraud', 'Cyberbullying', 'Identity Theft',
        'Hacking', 'Phishing', 'Online Harassment',
        'Social Media Abuse', 'Data Breach', 'Other'
    ) NOT NULL,
    subject VARCHAR(200) NOT NULL,
    description TEXT NOT NULL,
    incident_date DATE,
    incident_location VARCHAR(200),
    suspect_info TEXT,
    evidence_file VARCHAR(255),
    status ENUM('Pending', 'Under Review', 'Assigned', 'In Progress', 'Resolved', 'Closed') DEFAULT 'Pending',
    priority ENUM('Low', 'Medium', 'High', 'Critical') DEFAULT 'Medium',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (citizen_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Assignments table
CREATE TABLE IF NOT EXISTS assignments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    complaint_id INT NOT NULL,
    officer_id INT NOT NULL,
    assigned_by INT NOT NULL,
    assigned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    notes TEXT,
    FOREIGN KEY (complaint_id) REFERENCES complaints(id) ON DELETE CASCADE,
    FOREIGN KEY (officer_id) REFERENCES officers(id),
    FOREIGN KEY (assigned_by) REFERENCES users(id)
);

-- Case updates / activity log
CREATE TABLE IF NOT EXISTS case_updates (
    id INT AUTO_INCREMENT PRIMARY KEY,
    complaint_id INT NOT NULL,
    updated_by INT NOT NULL,
    old_status VARCHAR(50),
    new_status VARCHAR(50),
    remarks TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (complaint_id) REFERENCES complaints(id) ON DELETE CASCADE,
    FOREIGN KEY (updated_by) REFERENCES users(id)
);

-- ============================================
-- Sample Data
-- ============================================

-- Default Admin user (password: admin123)
INSERT INTO users (full_name, email, phone, password, role) VALUES
('Admin User', 'admin@cybercrime.gov.in', '9000000001',
 'pbkdf2:sha256:600000$admin$hashedpassword', 'admin');

-- Default Police Officer (password: police123)
INSERT INTO users (full_name, email, phone, password, role) VALUES
('Inspector Sharma', 'sharma@cybercrime.gov.in', '9000000002',
 'pbkdf2:sha256:600000$police$hashedpassword', 'police');

INSERT INTO officers (user_id, badge_number, department, rank, station) VALUES
(2, 'MH-CYB-001', 'Cyber Crime Cell', 'Inspector', 'Pune Cyber PS');
