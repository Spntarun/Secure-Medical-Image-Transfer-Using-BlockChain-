import sqlite3
import os
from datetime import datetime
import hashlib

DB_PATH = 'medical_imaging.db'

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def initialize_database():
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        role TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')
    
    cursor.execute('''CREATE TABLE IF NOT EXISTS images (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_id INTEGER NOT NULL,
        filename TEXT NOT NULL,
        encrypted_path TEXT NOT NULL,
        hash TEXT NOT NULL,
        upload_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (patient_id) REFERENCES users(id)
    )''')
    
    cursor.execute('''CREATE TABLE IF NOT EXISTS permissions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        image_id INTEGER NOT NULL,
        doctor_id INTEGER NOT NULL,
        patient_id INTEGER NOT NULL,
        status TEXT DEFAULT 'pending',
        requested_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        approved_at TIMESTAMP,
        FOREIGN KEY (image_id) REFERENCES images(id),
        FOREIGN KEY (doctor_id) REFERENCES users(id),
        FOREIGN KEY (patient_id) REFERENCES users(id)
    )''')
    
    cursor.execute('''CREATE TABLE IF NOT EXISTS blockchain_ledger (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        image_id INTEGER NOT NULL,
        hash TEXT NOT NULL,
        metadata TEXT NOT NULL,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        previous_hash TEXT,
        block_hash TEXT,
        FOREIGN KEY (image_id) REFERENCES images(id)
    )''')
    
    # Attempt to add block_hash column if it doesn't exist (for existing DBs)
    try:
        cursor.execute('ALTER TABLE blockchain_ledger ADD COLUMN block_hash TEXT')
    except sqlite3.OperationalError:
        # User already has the column or table structure issue, ignore
        pass
    
    cursor.execute('''CREATE TABLE IF NOT EXISTS audit_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        action TEXT NOT NULL,
        details TEXT,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id)
    )''')
    
    conn.commit()
    conn.close()

def register_user(name, email, password, role):
    conn = get_connection()
    cursor = conn.cursor()
    
    password_hash = hashlib.sha256(password.encode()).hexdigest()
    
    try:
        cursor.execute('''INSERT INTO users (name, email, password, role) 
                          VALUES (?, ?, ?, ?)''',
                       (name, email, password_hash, role))
        conn.commit()
        user_id = cursor.lastrowid
        conn.close()
        return user_id
    except sqlite3.IntegrityError:
        conn.close()
        return None

def login_user(email, password):
    conn = get_connection()
    cursor = conn.cursor()
    
    password_hash = hashlib.sha256(password.encode()).hexdigest()
    
    cursor.execute('SELECT * FROM users WHERE email = ? AND password = ?', 
                   (email, password_hash))
    user = cursor.fetchone()
    conn.close()
    
    return dict(user) if user else None

def get_user_by_id(user_id):
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM users WHERE id = ?', (user_id,))
    user = cursor.fetchone()
    conn.close()
    
    return dict(user) if user else None

def upload_image(patient_id, filename, encrypted_path, file_hash):
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''INSERT INTO images (patient_id, filename, encrypted_path, hash) 
                      VALUES (?, ?, ?, ?)''',
                   (patient_id, filename, encrypted_path, file_hash))
    conn.commit()
    image_id = cursor.lastrowid
    conn.close()
    
    return image_id

def get_patient_images(patient_id):
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM images WHERE patient_id = ?', (patient_id,))
    images = cursor.fetchall()
    conn.close()
    
    return [dict(img) for img in images]

def get_image_by_id(image_id):
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM images WHERE id = ?', (image_id,))
    image = cursor.fetchone()
    conn.close()
    
    return dict(image) if image else None

def request_access(image_id, doctor_id, patient_id):
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''INSERT INTO permissions (image_id, doctor_id, patient_id, status) 
                      VALUES (?, ?, ?, 'pending')''',
                   (image_id, doctor_id, patient_id))
    conn.commit()
    permission_id = cursor.lastrowid
    conn.close()
    
    return permission_id

def get_access_requests(patient_id):
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''SELECT p.*, i.filename, u.name as doctor_name, u.email as doctor_email 
                      FROM permissions p 
                      JOIN images i ON p.image_id = i.id 
                      JOIN users u ON p.doctor_id = u.id 
                      WHERE p.patient_id = ?''', (patient_id,))
    requests = cursor.fetchall()
    conn.close()
    
    return [dict(req) for req in requests]

def approve_access(permission_id):
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''UPDATE permissions SET status = 'approved', approved_at = CURRENT_TIMESTAMP 
                      WHERE id = ?''', (permission_id,))
    conn.commit()
    conn.close()

def deny_access(permission_id):
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''UPDATE permissions SET status = 'denied' 
                      WHERE id = ?''', (permission_id,))
    conn.commit()
    conn.close()

def get_doctor_access_requests(doctor_id):
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''SELECT p.*, i.filename, u.name as patient_name 
                      FROM permissions p 
                      JOIN images i ON p.image_id = i.id 
                      JOIN users u ON p.patient_id = u.id 
                      WHERE p.doctor_id = ? AND p.status = 'pending' ''', (doctor_id,))
    requests = cursor.fetchall()
    conn.close()
    
    return [dict(req) for req in requests]

def get_approved_images_for_doctor(doctor_id):
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''SELECT i.*, u.name as patient_name 
                      FROM images i 
                      JOIN users u ON i.patient_id = u.id 
                      JOIN permissions p ON i.id = p.image_id 
                      WHERE p.doctor_id = ? AND p.status = 'approved' ''', (doctor_id,))
    images = cursor.fetchall()
    conn.close()
    
    return [dict(img) for img in images]

def add_blockchain_entry(image_id, image_hash, metadata, previous_hash, timestamp=None, block_hash=None):
    conn = get_connection()
    cursor = conn.cursor()
    
    if timestamp and block_hash:
        cursor.execute('''INSERT INTO blockchain_ledger (image_id, hash, metadata, previous_hash, timestamp, block_hash) 
                          VALUES (?, ?, ?, ?, ?, ?)''',
                       (image_id, image_hash, metadata, previous_hash, timestamp, block_hash))
    else:
        # Fallback for old calls if any
        cursor.execute('''INSERT INTO blockchain_ledger (image_id, hash, metadata, previous_hash) 
                          VALUES (?, ?, ?, ?)''',
                       (image_id, image_hash, metadata, previous_hash))
                       
    conn.commit()
    conn.close()

def update_blockchain_entry_after_repair(image_id, previous_hash, block_hash):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''UPDATE blockchain_ledger 
                      SET previous_hash = ?, block_hash = ?
                      WHERE image_id = ?''', 
                   (previous_hash, block_hash, image_id))
    conn.commit()
    conn.close()

def get_blockchain_entries():
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM blockchain_ledger ORDER BY id ASC')
    entries = cursor.fetchall()
    conn.close()
    
    return [dict(entry) for entry in entries]

def log_audit(user_id, action, details=None):
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''INSERT INTO audit_logs (user_id, action, details) 
                      VALUES (?, ?, ?)''',
                   (user_id, action, details))
    conn.commit()
    conn.close()

def get_audit_logs():
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''SELECT a.*, u.name, u.email FROM audit_logs a 
                      JOIN users u ON a.user_id = u.id 
                      ORDER BY a.timestamp DESC''')
    logs = cursor.fetchall()
    conn.close()
    
    return [dict(log) for log in logs]

def get_all_users():
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT id, name, email, role, created_at FROM users')
    users = cursor.fetchall()
    conn.close()
    
    return [dict(user) for user in users]

def get_available_patient_images_for_doctor(doctor_id):
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''SELECT i.id, i.filename, i.upload_time, i.hash, u.name as patient_name, u.email as patient_email, u.id as patient_id
                      FROM images i
                      JOIN users u ON i.patient_id = u.id
                      WHERE u.id != ? 
                      AND i.id NOT IN (
                          SELECT image_id FROM permissions WHERE doctor_id = ?
                      )
                      ORDER BY i.upload_time DESC''', (doctor_id, doctor_id))
    images = cursor.fetchall()
    conn.close()
    
    return [dict(img) for img in images]

def get_doctor_pending_requests(doctor_id):
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''SELECT p.*, i.filename, u.name as patient_name, u.email as patient_email
                      FROM permissions p
                      JOIN images i ON p.image_id = i.id
                      JOIN users u ON p.patient_id = u.id
                      WHERE p.doctor_id = ? AND p.status = 'pending'
                      ORDER BY p.requested_at DESC''', (doctor_id,))
    requests = cursor.fetchall()
    conn.close()
    
    return [dict(req) for req in requests]
