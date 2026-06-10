-- ============================================================
-- CYBER CRIME PORTAL - MySQL Schema (for production use)
-- ============================================================
CREATE DATABASE IF NOT EXISTS cybercrime_portal;
USE cybercrime_portal;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    phone VARCHAR(15),
    password VARCHAR(255) NOT NULL,
    role ENUM('citizen','admin') DEFAULT 'citizen',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS complaints (
    id INT AUTO_INCREMENT PRIMARY KEY,
    complaint_number VARCHAR(20) UNIQUE NOT NULL,
    citizen_id INT NOT NULL,
    crime_type ENUM('Online Fraud','Cyberbullying','Identity Theft','Hacking',
                    'Phishing','Online Harassment','Social Media Abuse','Data Breach','Other') NOT NULL,
    subject VARCHAR(200) NOT NULL,
    description TEXT NOT NULL,
    incident_date DATE,
    incident_location VARCHAR(200),
    suspect_info TEXT,
    evidence_file VARCHAR(255),
    status ENUM('Pending','Under Review','In Progress','Resolved','Closed') DEFAULT 'Pending',
    priority ENUM('Low','Medium','High','Critical') DEFAULT 'Medium',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (citizen_id) REFERENCES users(id) ON DELETE CASCADE
);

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

-- Default admin (password: admin123)
INSERT INTO users (full_name,email,phone,password,role)
VALUES ('Admin User','admin@cybercrime.gov.in','9000000001',
        'pbkdf2:sha256:600000$...use_werkzeug_to_generate...','admin');
