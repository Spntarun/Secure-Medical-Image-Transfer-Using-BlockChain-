# Secure Medical Imaging System Using Blockchain

A comprehensive Flask-based application for secure medical image management with blockchain verification, AES encryption, and role-based access control.

## Features

- **User Authentication & Authorization**
  - Three user roles: Patient, Doctor, Admin
  - Secure login and registration system
  - Session management
  - Admin accounts restricted to hardcoded credentials (cannot be registered)

- **Medical Image Management**
  - Image upload with AES-256 encryption
  - Automatic SHA-256 hash computation
  - Secure encrypted storage

- **Permission Management**
  - Doctor request access to patient images
  - Patient approval/denial of access requests
  - Smart contract-like permission system

- **Blockchain Verification**
  - Simulated blockchain ledger
  - Immutable record of all images
  - Hash verification for integrity checks
  - Complete audit trail

- **Encryption & Security**
  - AES-256 encryption for image files
  - SHA-256 hashing for integrity
  - Secure password hashing
  - Encrypted file storage

- **Audit Logging**
  - Complete activity logging
  - User action tracking
  - System event monitoring

## Project Structure

```
secure_medical_imaging/
├── app.py                      # Main Flask application
├── database.py                 # SQLite database operations
├── encryption.py               # AES encryption and hashing
├── blockchain.py               # Blockchain simulation
├── requirements.txt            # Python dependencies
├── secret.key                  # Generated encryption key (auto-created)
├── medical_imaging.db          # SQLite database (auto-created)
├── static/
│   └── encrypted_images/       # Encrypted image storage
└── templates/
    ├── base.html               # Base template
    ├── login.html              # Login page
    ├── register.html           # Registration page
    ├── dashboard_patient.html   # Patient dashboard
    ├── dashboard_doctor.html    # Doctor dashboard
    ├── dashboard_admin.html     # Admin dashboard
    ├── upload.html             # Image upload page
    ├── image_list.html         # Patient images and requests
    ├── access_requests.html    # Doctor access requests
    ├── view_image.html         # Image viewer
    ├── users.html              # Admin user management
    ├── logs.html               # Admin audit logs
    └── blockchain.html         # Admin blockchain viewer
```

## Installation & Setup

### 1. Prerequisites
- Python 3.7 or higher
- pip (Python package manager)

### 2. Clone or Extract Project
```bash
cd c:\Users\tharu\OneDrive\Desktop\DiseaseImage\secure_medical_imaging
```

### 3. Create Virtual Environment (Optional but Recommended)
```bash
python -m venv venv
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### 4. Install Dependencies
```bash
pip install -r requirements.txt
```

### 5. Run the Application
```bash
python app.py
```

The application will start on `http://127.0.0.1:5000`

## Database Setup

The database is automatically initialized on first run. The following tables are created:

- **users**: User accounts with roles (patient, doctor, admin)
- **images**: Medical images with encryption paths and hashes
- **permissions**: Access control between doctors and patients
- **blockchain_ledger**: Blockchain records of all images
- **audit_logs**: Complete activity logs

## User Roles & Workflows

### Patient
1. Register as a Patient
2. Login to dashboard
3. Upload medical images (automatically encrypted and hashed)
4. View your uploaded images
5. Approve/deny doctor access requests
6. Verify image integrity using blockchain

### Doctor
1. Register as a Doctor
2. Login to dashboard
3. Request access to patient images
4. View approved images (with integrity verification)
5. Access audit logs

### Admin
1. Register as an Admin
2. Login to dashboard
3. Manage all users
4. View complete audit logs
5. Monitor blockchain integrity
6. Access system statistics

## Test Accounts

You can create test accounts directly through the registration page or use the following for quick testing:

```
Patient:
Email: patient@example.com
Password: password123
Role: Patient

Doctor:
Email: doctor@example.com
Password: password123
Role: Doctor
```

**Admin Access (Hardcoded - Cannot Register):**
```
Email: admin@hospital.com
Password: Admin@123456
```

**Important:** Admin accounts cannot be registered through the application. Only the hardcoded admin credentials above can be used to access admin features.

## API Endpoints

### Authentication
- `GET/POST /register` - User registration
- `GET/POST /login` - User login
- `GET /logout` - User logout

### Patient Routes
- `GET /dashboard` - Patient dashboard
- `GET/POST /upload_image` - Upload medical image
- `GET /my_images` - View patient's images
- `POST /approve_access/<request_id>` - Approve doctor access
- `POST /deny_access/<request_id>` - Deny doctor access

### Doctor Routes
- `POST /request_access/<image_id>` - Request image access
- `GET /access_requests` - View pending requests
- `GET /view_image/<image_id>` - View approved image

### Admin Routes
- `GET /users` - View all users
- `GET /logs` - View audit logs
- `GET /blockchain_view` - View blockchain ledger

### Verification
- `GET /verify_integrity/<image_id>` - Verify image integrity

## Security Features

1. **Encryption**
   - All images encrypted with AES-256 (Fernet)
   - Encryption key stored securely in `secret.key`

2. **Hashing**
   - SHA-256 hashing for all images
   - Hash verification through blockchain

3. **Access Control**
   - Role-based access control (RBAC)
   - Permission-based image access
   - Decorator-based route protection

4. **Audit Trail**
   - Complete logging of all activities
   - Timestamp on all operations
   - User action tracking

5. **Blockchain Verification**
   - Immutable record of image metadata
   - Chain validation to detect tampering
   - Hash-based integrity checks

## File Management

### Encrypted Images
- Stored in `static/encrypted_images/` directory
- Original images deleted after encryption
- Automatic timestamp prefixing for uniqueness

### Database
- SQLite database: `medical_imaging.db`
- Automatically created on first run

### Encryption Key
- Stored in `secret.key`
- Generated automatically on first run
- **IMPORTANT**: Keep this file secure and don't share it

## Configuration

Edit `app.py` to customize:

```python
app.secret_key = 'secure_medical_imaging_secret_key_2025'  # Change this
app.config['UPLOAD_FOLDER'] = os.path.join('static', 'encrypted_images')
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # Max file size: 50MB
```

## Troubleshooting

### Issue: Port 5000 already in use
**Solution**: Change the port in `app.py`:
```python
app.run(debug=True, host='0.0.0.0', port=5001)
```

### Issue: Database locked
**Solution**: Delete `medical_imaging.db` and run the app again to reinitialize

### Issue: Encryption key not found
**Solution**: Delete `secret.key` and run the app to regenerate

### Issue: Images not displaying
**Solution**: Ensure the `static/encrypted_images/` directory exists and has write permissions

## Performance Notes

- The blockchain is simulated in-memory for quick verification
- For production use with large datasets, consider:
  - Database indexing
  - Caching mechanisms
  - Pagination for large image lists
  - Async image processing

## Security Recommendations for Production

1. Use environment variables for sensitive configuration
2. Implement HTTPS/SSL
3. Add rate limiting for login attempts
4. Implement CSRF protection
5. Use database connection pooling
6. Store encryption keys in a secure vault
7. Implement backup strategies
8. Add input validation and sanitization
9. Use production-grade web server (Gunicorn, uWSGI)
10. Implement API authentication tokens

## Technology Stack

- **Backend**: Python Flask 2.3.3
- **Database**: SQLite3
- **Encryption**: Cryptography (Fernet), SHA-256
- **Frontend**: HTML5, CSS3, Vanilla JavaScript
- **Image Processing**: Pillow (PIL)

## License

This project is for educational purposes.

## Support

For issues or questions, please refer to the code comments and documentation in each module.

## Future Enhancements

- Integration with real IPFS for distributed storage
- Real Ethereum blockchain integration
- Multi-factor authentication (MFA)
- Advanced search and filtering
- Image annotations
- Real-time notifications
- Mobile application
- API key-based authentication
- Batch image uploads
- Advanced reporting and analytics
"# Secure-Medical-Image-Transfer-Using-BlockChain-" 
