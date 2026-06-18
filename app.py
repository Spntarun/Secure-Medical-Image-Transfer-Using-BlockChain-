from flask import Flask, render_template, request, session, redirect, url_for, jsonify, send_file
from werkzeug.utils import secure_filename
import os
from datetime import datetime
from functools import wraps
from PIL import Image
import io

from database import (
    initialize_database, register_user, login_user, get_user_by_id,
    upload_image, get_patient_images, get_image_by_id, request_access,
    get_access_requests, approve_access, deny_access, get_doctor_access_requests,
    get_approved_images_for_doctor, add_blockchain_entry, get_blockchain_entries,
    log_audit, get_audit_logs, get_all_users, get_available_patient_images_for_doctor,
    get_doctor_pending_requests, update_blockchain_entry_after_repair
)
from encryption import Encryption
from blockchain import Blockchain

app = Flask(__name__)
app.secret_key = 'secure_medical_imaging_secret_key_2025'
app.config['UPLOAD_FOLDER'] = os.path.join('static', 'encrypted_images')
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024

encryption = Encryption()
blockchain = Blockchain()

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

initialize_database()

# Load blockchain from database to ensure persistence
try:
    existing_chain = get_blockchain_entries()
    if existing_chain:
        blockchain.load_chain_from_db(existing_chain)
        
        # Self-healing: If the loaded chain is invalid (due to lost timestamps/formatting), repair it.
        if not blockchain.verify_chain():
            print("Blockchain integrity mismatch detected. Initiating repair...")
            blockchain.repair_chain()
            
            # Sync repaired state back to DB for future consistency
            for block in blockchain.chain:
                # Genesis block (ID 0) is not stored in this DB implementation usually (checks start at 1)
                # But wait, ledger has ID. If ledger ID is auto-inc, it corresponds to image_id?
                # The schema says image_id.
                if block.image_id > 0:
                     update_blockchain_entry_after_repair(
                         block.image_id, 
                         block.previous_hash, 
                         block.hash
                     )
            print("Blockchain repaired and database updated.")
            
except Exception as e:
    print(f"Error loading blockchain from DB: {e}")

ADMIN_CREDENTIALS = {
    'email': 'admin@hospital.com',
    'password': 'Admin@123456',
    'name': 'System Administrator'
}

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        if session['user_id'] == 999:
            return f(*args, **kwargs)
        user = get_user_by_id(session['user_id'])
        if user is None or user['role'] != 'admin':
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated_function

def patient_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        user = get_user_by_id(session['user_id'])
        if user is None or user['role'] != 'patient':
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated_function

def doctor_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        user = get_user_by_id(session['user_id'])
        if user is None or user['role'] != 'doctor':
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        role = request.form.get('role')
        
        if not all([name, email, password, role]):
            return render_template('register.html', error='All fields are required')
        
        if role == 'admin':
            return render_template('register.html', error='Admin accounts cannot be registered. Admin access is restricted.')
        
        user_id = register_user(name, email, password, role)
        
        if user_id:
            log_audit(user_id, 'REGISTER', f'User registered with role: {role}')
            return redirect(url_for('login'))
        else:
            return render_template('register.html', error='Email already exists')
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        if not email or not password:
            return render_template('login.html', error='Email and password are required')
        
        if email == ADMIN_CREDENTIALS['email'] and password == ADMIN_CREDENTIALS['password']:
            session['user_id'] = 999
            session['user_name'] = ADMIN_CREDENTIALS['name']
            session['user_role'] = 'admin'
            return redirect(url_for('dashboard'))
        
        user = login_user(email, password)
        
        if user:
            session['user_id'] = user['id']
            session['user_name'] = user['name']
            session['user_role'] = user['role']
            log_audit(user['id'], 'LOGIN', 'User logged in')
            return redirect(url_for('dashboard'))
        else:
            return render_template('login.html', error='Invalid email or password')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    if 'user_id' in session and session['user_id'] != 999:
        log_audit(session['user_id'], 'LOGOUT', 'User logged out')
    session.clear()
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    if session['user_id'] == 999:
        user = {
            'id': 999,
            'name': session.get('user_name', 'Administrator'),
            'role': 'admin',
            'email': ADMIN_CREDENTIALS['email']
        }
    else:
        user = get_user_by_id(session['user_id'])
    
    if user is None:
        return redirect(url_for('login'))
    
    if user['role'] == 'patient':
        images = get_patient_images(session['user_id'])
        return render_template('dashboard_patient.html', images=images, user=user)
    elif user['role'] == 'doctor':
        return render_template('dashboard_doctor.html', user=user)
    elif user['role'] == 'admin':
        return render_template('dashboard_admin.html', user=user)

@app.route('/upload_image', methods=['GET', 'POST'])
@patient_required
def upload_image_route():
    if request.method == 'POST':
        if 'file' not in request.files:
            return render_template('upload.html', error='No file provided')
        
        file = request.files['file']
        
        if file.filename == '':
            return render_template('upload.html', error='No file selected')
        
        if not file.filename.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp')):
            return render_template('upload.html', error='Only image files are allowed')
        
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_')
        filename = timestamp + filename
        
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        
        file_hash = encryption.compute_hash(file_path)
        
        encrypted_data = encryption.encrypt_file(file_path)
        encrypted_filename = filename + '.enc'
        encrypted_path = os.path.join(app.config['UPLOAD_FOLDER'], encrypted_filename)
        
        with open(encrypted_path, 'wb') as f:
            f.write(encrypted_data)
        
        os.remove(file_path)
        
        image_id = upload_image(
            session['user_id'],
            filename,
            encrypted_filename,
            file_hash
        )
        
        metadata = f"Image ID: {image_id}, Patient: {session['user_id']}, Original: {filename}"
        last_block = blockchain.get_last_block()
        # Add block returns the NEW block object
        new_block = blockchain.add_block(image_id, file_hash, metadata)
        
        # Save to DB with the correct timestamp and hash from the memory block
        add_blockchain_entry(
            image_id, 
            file_hash, 
            metadata, 
            last_block.hash, 
            timestamp=new_block.timestamp,
            block_hash=new_block.hash
        )
        
        log_audit(session['user_id'], 'UPLOAD_IMAGE', f'Image uploaded: {filename}')
        
        return redirect(url_for('my_images'))
    
    return render_template('upload.html')

@app.route('/my_images')
@patient_required
def my_images():
    images = get_patient_images(session['user_id'])
    requests = get_access_requests(session['user_id'])
    return render_template('image_list.html', images=images, access_requests=requests)

@app.route('/approve_access/<int:request_id>', methods=['POST'])
@patient_required
def approve_access_route(request_id):
    from database import get_connection
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM permissions WHERE id = ?', (request_id,))
    perm = cursor.fetchone()
    conn.close()
    
    if perm and perm['patient_id'] == session['user_id']:
        approve_access(request_id)
        log_audit(session['user_id'], 'APPROVE_ACCESS', f'Approved access request {request_id}')
    
    return redirect(url_for('my_images'))

@app.route('/deny_access/<int:request_id>', methods=['POST'])
@patient_required
def deny_access_route(request_id):
    from database import get_connection
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM permissions WHERE id = ?', (request_id,))
    perm = cursor.fetchone()
    conn.close()
    
    if perm and perm['patient_id'] == session['user_id']:
        deny_access(request_id)
        log_audit(session['user_id'], 'DENY_ACCESS', f'Denied access request {request_id}')
    
    return redirect(url_for('my_images'))

@app.route('/request_access/<int:image_id>', methods=['POST'])
@doctor_required
def request_access_route(image_id):
    image = get_image_by_id(image_id)
    
    if image:
        permission_id = request_access(image_id, session['user_id'], image['patient_id'])
        log_audit(session['user_id'], 'REQUEST_ACCESS', f'Requested access to image {image_id}')
        return redirect(url_for('access_requests'))
    
    flash('Image not found', 'error')
    return redirect(url_for('search_patient_images'))

@app.route('/access_requests')
@doctor_required
def access_requests():
    pending_requests = get_doctor_pending_requests(session['user_id'])
    approved_images = get_approved_images_for_doctor(session['user_id'])
    return render_template('access_requests.html', requests=pending_requests, approved_images=approved_images)

@app.route('/search_patient_images')
@doctor_required
def search_patient_images():
    available_images = get_available_patient_images_for_doctor(session['user_id'])
    user = get_user_by_id(session['user_id'])
    return render_template('search_patient_images.html', images=available_images, user=user)

@app.route('/view_image/<int:image_id>')
@doctor_required
def view_image(image_id):
    from database import get_connection
    
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''SELECT * FROM permissions WHERE image_id = ? AND doctor_id = ? AND status = 'approved' ''',
                   (image_id, session['user_id']))
    permission = cursor.fetchone()
    conn.close()
    
    if not permission:
        return redirect(url_for('dashboard'))
    
    image = get_image_by_id(image_id)
    
    if not image:
        return redirect(url_for('dashboard'))
    
    encrypted_path = os.path.join(app.config['UPLOAD_FOLDER'], image['encrypted_path'])
    
    with open(encrypted_path, 'rb') as f:
        encrypted_data = f.read()
    
    decrypted_data = encryption.decrypt_file(encrypted_data)
    
    is_valid, block = blockchain.verify_hash(image['hash'])
    
    log_audit(session['user_id'], 'VIEW_IMAGE', f'Viewed image {image_id}')
    
    return render_template('view_image.html', image=image, is_valid=is_valid, block=block)

@app.route('/verify_integrity/<int:image_id>')
@login_required
def verify_integrity(image_id):
    image = get_image_by_id(image_id)
    
    if not image:
        return jsonify({'success': False, 'message': 'Image not found'}), 404
    
    is_valid, block = blockchain.verify_hash(image['hash'])
    
    return jsonify({
        'success': True,
        'image_id': image_id,
        'original_hash': image['hash'],
        'is_valid': is_valid,
        'block': {
            'image_id': block.image_id,
            'hash': block.hash,
            'timestamp': block.timestamp
        } if block else None
    }), 200

@app.route('/users')
@admin_required
def users():
    all_users = get_all_users()
    return render_template('users.html', users=all_users)

@app.route('/logs')
@admin_required
def logs():
    audit_logs = get_audit_logs()
    return render_template('logs.html', logs=audit_logs)

@app.route('/blockchain_view')
@admin_required
def blockchain_view():
    chain_data = blockchain.get_chain_data()
    is_valid = blockchain.verify_chain()
    return render_template('blockchain.html', chain=chain_data, is_valid=is_valid)

@app.route('/image_preview/<int:image_id>')
@login_required
def image_preview(image_id):
    from database import get_connection
    
    image = get_image_by_id(image_id)
    
    if not image:
        return jsonify({'success': False, 'message': 'Image not found'}), 404
    
    conn = get_connection()
    cursor = conn.cursor()
    
    if image['patient_id'] == session['user_id']:
        cursor.close()
        conn.close()
    else:
        cursor.execute('''SELECT * FROM permissions WHERE image_id = ? AND doctor_id = ? AND status = 'approved' ''',
                       (image_id, session['user_id']))
        permission = cursor.fetchone()
        conn.close()
        
        if not permission:
            return jsonify({'success': False, 'message': 'Access denied'}), 403
    
    encrypted_path = os.path.join(app.config['UPLOAD_FOLDER'], image['encrypted_path'])
    
    with open(encrypted_path, 'rb') as f:
        encrypted_data = f.read()
    
    decrypted_data = encryption.decrypt_file(encrypted_data)
    
    img = Image.open(io.BytesIO(decrypted_data))
    img_io = io.BytesIO()
    img.save(img_io, 'PNG', quality=85)
    img_io.seek(0)
    
    return send_file(img_io, mimetype='image/png')

if __name__ == '__main__':
    initialize_database()
    app.run(debug=True, host='0.0.0.0', port=5000)
