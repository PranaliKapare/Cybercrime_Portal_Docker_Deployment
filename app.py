from flask import Flask, render_template, request, redirect, url_for, flash, session, send_from_directory
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from functools import wraps
import sqlite3, os, uuid, datetime

app = Flask(__name__)
app.secret_key = 'cybercrime-portal-secret-2024'
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

DB_PATH = 'cybercrime.db'
ALLOWED_EXTENSIONS = {'pdf', 'png', 'jpg', 'jpeg', 'doc', 'docx'}
CRIME_TYPES = [
    'Online Fraud', 'Cyberbullying', 'Identity Theft',
    'Hacking', 'Phishing', 'Online Harassment',
    'Social Media Abuse', 'Data Breach', 'Other'
]

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    c = conn.cursor()
    c.executescript('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT,
            password TEXT NOT NULL,
            role TEXT DEFAULT 'citizen',
            is_active INTEGER DEFAULT 1,
            created_at TEXT DEFAULT (datetime('now'))
        );
        CREATE TABLE IF NOT EXISTS complaints (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            complaint_number TEXT UNIQUE NOT NULL,
            citizen_id INTEGER NOT NULL,
            crime_type TEXT NOT NULL,
            subject TEXT NOT NULL,
            description TEXT NOT NULL,
            incident_date TEXT,
            incident_location TEXT,
            suspect_info TEXT,
            evidence_file TEXT,
            status TEXT DEFAULT 'Pending',
            priority TEXT DEFAULT 'Medium',
            created_at TEXT DEFAULT (datetime('now')),
            updated_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (citizen_id) REFERENCES users(id)
        );
        CREATE TABLE IF NOT EXISTS case_updates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            complaint_id INTEGER NOT NULL,
            updated_by INTEGER NOT NULL,
            old_status TEXT,
            new_status TEXT,
            remarks TEXT,
            created_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (complaint_id) REFERENCES complaints(id)
        );
    ''')
    existing = c.execute("SELECT id FROM users WHERE email='admin@cybercrime.gov.in'").fetchone()
    if not existing:
        c.execute("INSERT INTO users (full_name,email,phone,password,role) VALUES (?,?,?,?,?)",
                  ('Admin User','admin@cybercrime.gov.in','9000000001',
                   generate_password_hash('admin123'),'admin'))
    conn.commit()
    conn.close()

def allowed_file(f):
    return '.' in f and f.rsplit('.',1)[1].lower() in ALLOWED_EXTENSIONS

def gen_complaint_number():
    return 'CYB'+datetime.datetime.now().strftime('%Y%m%d')+uuid.uuid4().hex[:5].upper()

def login_required(f):
    @wraps(f)
    def decorated(*args,**kwargs):
        if 'user_id' not in session:
            flash('Please login first.','warning')
            return redirect(url_for('login'))
        return f(*args,**kwargs)
    return decorated

def role_required(*roles):
    def decorator(f):
        @wraps(f)
        def decorated(*args,**kwargs):
            if 'user_id' not in session:
                return redirect(url_for('login'))
            if session.get('role') not in roles:
                flash('Access denied.','danger')
                return redirect(url_for('dashboard'))
            return f(*args,**kwargs)
        return decorated
    return decorator

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        name  = request.form['full_name'].strip()
        email = request.form['email'].strip()
        phone = request.form['phone'].strip()
        pwd   = request.form['password']
        cpwd  = request.form['confirm_password']
        if pwd != cpwd:
            flash('Passwords do not match.','danger')
            return redirect(url_for('register'))
        conn = get_db()
        try:
            conn.execute("INSERT INTO users (full_name,email,phone,password,role) VALUES (?,?,?,?,?)",
                         (name,email,phone,generate_password_hash(pwd),'citizen'))
            conn.commit()
            flash('Registration successful! Please login.','success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Email already registered.','danger')
        finally:
            conn.close()
    return render_template('register.html')

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        email = request.form['email'].strip()
        pwd   = request.form['password']
        conn  = get_db()
        user  = conn.execute("SELECT * FROM users WHERE email=? AND is_active=1",(email,)).fetchone()
        conn.close()
        if user and check_password_hash(user['password'], pwd):
            session['user_id']   = user['id']
            session['full_name'] = user['full_name']
            session['role']      = user['role']
            flash(f"Welcome, {user['full_name']}!",'success')
            return redirect(url_for('dashboard'))
        flash('Invalid email or password.','danger')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully.','info')
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    if session.get('role') == 'admin':
        return redirect(url_for('admin_dashboard'))
    return redirect(url_for('citizen_dashboard'))

# ── CITIZEN ──────────────────────────────────────────────
@app.route('/citizen/dashboard')
@login_required
@role_required('citizen')
def citizen_dashboard():
    conn = get_db()
    complaints = conn.execute(
        "SELECT * FROM complaints WHERE citizen_id=? ORDER BY created_at DESC",
        (session['user_id'],)).fetchall()
    stats = {
        'total':      len(complaints),
        'pending':    sum(1 for c in complaints if c['status']=='Pending'),
        'inprogress': sum(1 for c in complaints if c['status'] in ('Under Review','In Progress')),
        'resolved':   sum(1 for c in complaints if c['status'] in ('Resolved','Closed')),
    }
    conn.close()
    return render_template('citizen/dashboard.html', complaints=complaints, stats=stats)

@app.route('/citizen/complaint/new', methods=['GET','POST'])
@login_required
@role_required('citizen')
def new_complaint():
    if request.method == 'POST':
        subject  = request.form['subject'].strip()
        ctype    = request.form['crime_type']
        desc     = request.form['description'].strip()
        inc_date = request.form.get('incident_date','')
        location = request.form.get('incident_location','').strip()
        suspect  = request.form.get('suspect_info','').strip()
        priority = request.form.get('priority','Medium')
        evidence = None
        file = request.files.get('evidence_file')
        if file and file.filename and allowed_file(file.filename):
            fname = uuid.uuid4().hex+'_'+secure_filename(file.filename)
            os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], fname))
            evidence = fname
        comp_no = gen_complaint_number()
        conn = get_db()
        conn.execute("""INSERT INTO complaints
            (complaint_number,citizen_id,crime_type,subject,description,
             incident_date,incident_location,suspect_info,evidence_file,priority)
            VALUES (?,?,?,?,?,?,?,?,?,?)""",
            (comp_no,session['user_id'],ctype,subject,desc,inc_date,location,suspect,evidence,priority))
        conn.commit()
        conn.close()
        flash(f'Complaint {comp_no} submitted successfully!','success')
        return redirect(url_for('citizen_dashboard'))
    return render_template('citizen/new_complaint.html', crime_types=CRIME_TYPES)

@app.route('/citizen/complaint/<int:cid>')
@login_required
@role_required('citizen')
def view_complaint(cid):
    conn = get_db()
    complaint = conn.execute(
        "SELECT * FROM complaints WHERE id=? AND citizen_id=?",
        (cid,session['user_id'])).fetchone()
    if not complaint:
        flash('Complaint not found.','danger')
        return redirect(url_for('citizen_dashboard'))
    updates = conn.execute("""
        SELECT cu.*,u.full_name FROM case_updates cu
        JOIN users u ON cu.updated_by=u.id
        WHERE cu.complaint_id=? ORDER BY cu.created_at DESC""",(cid,)).fetchall()
    conn.close()
    return render_template('citizen/view_complaint.html', complaint=complaint, updates=updates)

# ── ADMIN ─────────────────────────────────────────────────
@app.route('/admin/dashboard')
@login_required
@role_required('admin')
def admin_dashboard():
    conn = get_db()
    complaints = conn.execute("""
        SELECT c.*,u.full_name as citizen_name
        FROM complaints c JOIN users u ON c.citizen_id=u.id
        ORDER BY c.created_at DESC""").fetchall()
    citizens = conn.execute("SELECT COUNT(*) as cnt FROM users WHERE role='citizen'").fetchone()
    stats = {
        'total':    len(complaints),
        'pending':  sum(1 for c in complaints if c['status']=='Pending'),
        'active':   sum(1 for c in complaints if c['status'] in ('Under Review','In Progress')),
        'resolved': sum(1 for c in complaints if c['status'] in ('Resolved','Closed')),
        'citizens': citizens['cnt'],
    }
    conn.close()
    return render_template('admin/dashboard.html', complaints=complaints, stats=stats)

@app.route('/admin/complaint/<int:cid>', methods=['GET','POST'])
@login_required
@role_required('admin')
def admin_view_complaint(cid):
    conn = get_db()
    if request.method == 'POST':
        new_status = request.form['status']
        remarks    = request.form.get('remarks','')
        old = conn.execute("SELECT status FROM complaints WHERE id=?",(cid,)).fetchone()
        conn.execute("UPDATE complaints SET status=?,updated_at=datetime('now') WHERE id=?",(new_status,cid))
        conn.execute("INSERT INTO case_updates (complaint_id,updated_by,old_status,new_status,remarks) VALUES (?,?,?,?,?)",
                     (cid,session['user_id'],old['status'],new_status,remarks))
        conn.commit()
        flash('Status updated successfully.','success')
    complaint = conn.execute("""
        SELECT c.*,u.full_name as citizen_name,u.email as citizen_email,u.phone as citizen_phone
        FROM complaints c JOIN users u ON c.citizen_id=u.id WHERE c.id=?""",(cid,)).fetchone()
    updates = conn.execute("""
        SELECT cu.*,u.full_name FROM case_updates cu
        JOIN users u ON cu.updated_by=u.id
        WHERE cu.complaint_id=? ORDER BY cu.created_at DESC""",(cid,)).fetchall()
    conn.close()
    STATUSES = ['Pending','Under Review','In Progress','Resolved','Closed']
    return render_template('admin/view_complaint.html',
                           complaint=complaint, updates=updates, statuses=STATUSES)

@app.route('/admin/citizens')
@login_required
@role_required('admin')
def admin_citizens():
    conn = get_db()
    citizens = conn.execute("""
        SELECT u.*, COUNT(c.id) as complaint_count
        FROM users u LEFT JOIN complaints c ON u.id=c.citizen_id
        WHERE u.role='citizen' GROUP BY u.id ORDER BY u.created_at DESC""").fetchall()
    conn.close()
    return render_template('admin/citizens.html', citizens=citizens)

@app.route('/uploads/<filename>')
@login_required
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

if __name__ == '__main__':
    os.makedirs('uploads', exist_ok=True)
    init_db()
    app.run(host='0.0.0.0', port=5000, debug=True)
