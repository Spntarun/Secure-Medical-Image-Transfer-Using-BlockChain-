# Quick Start Guide

## 5-Minute Setup

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Run the Application
```bash
python app.py
```

### Step 3: Open in Browser
```
http://127.0.0.1:5000
```

## Admin Credentials (Hardcoded)

**Important:** Admin accounts cannot be registered through the application.

Use these credentials to login as Admin:
- **Email:** admin@hospital.com
- **Password:** Admin@123456

These credentials are also displayed on the login page for easy reference.

## First Time Setup

1. **Register a Patient Account**
   - Click "Register"
   - Fill in details with Role: Patient (Admin option is disabled)
   - Click "Register"

2. **Login**
   - Use your credentials to login
   - You'll be redirected to Patient Dashboard

3. **Upload an Image**
   - Click "⬆️ Upload Medical Image"
   - Select any image file (PNG, JPG, etc.)
   - The image will be encrypted and stored securely

4. **Register a Doctor Account**
   - Logout (click Logout)
   - Register new account with Role: Doctor
   - Login with doctor credentials

5. **Request Access**
   - Visit "Access Requests" in the navigation
   - The patient's image should be available
   - Click to request access

6. **Approve Access (Back as Patient)**
   - Logout and login as patient
   - Go to "My Images"
   - Click "Access Requests" tab
   - Approve the doctor's request

7. **View Image (Back as Doctor)**
   - Logout and login as doctor
   - Visit "Access Requests"
   - Click on the approved image to view it
   - The image integrity is automatically verified

8. **Login as Admin (Hardcoded)**
   - Logout
   - Use hardcoded admin credentials:
     - Email: admin@hospital.com
     - Password: Admin@123456
   - Access admin features:
     - View all users
     - Monitor audit logs
     - Verify blockchain ledger

## Key Features Walkthrough

### Image Encryption
- When you upload an image:
  - It's encrypted with AES-256
  - A SHA-256 hash is computed
  - Metadata is stored in blockchain
  - Original file is securely deleted

### Permission Management
- Patients control who can access their images
- Doctors must request access
- Access is logged in audit trail

### Blockchain Verification
- Admin can view blockchain ledger
- Each image is recorded as a block
- Chain integrity can be verified
- Any tampering is detected

### Audit Trail
- Every action is logged:
  - Logins/Logouts
  - Image uploads
  - Access requests/approvals
  - Image views

## Common Tasks

### Upload Multiple Images
1. Login as Patient
2. Click "⬆️ Upload Medical Image"
3. Repeat for each image
4. View all in "My Images"

### Request Multiple Image Access
1. Login as Doctor
2. Go to Patient Dashboard (should show available images)
3. Click "Request Access" on each image
4. Wait for patient approval

### Monitor System Activity
1. Login as Admin (use hardcoded credentials above)
2. Click "📜 View Audit Logs"
3. See all system activities with timestamps

### Verify Image Integrity
1. Login as Patient or Doctor
2. Go to image
3. Click "Verify" button
4. System checks blockchain for tampering

## Troubleshooting

### Can't Login
- Check email and password spelling
- Make sure you registered first
- Try creating a new account

### Can't Upload Images
- Image format must be: PNG, JPG, JPEG, GIF, BMP
- File size must be less than 50MB
- Check `static/encrypted_images/` folder exists

### Can't See Images
- Wait for patient to approve your access request
- Check if status is "APPROVED" in access requests
- Try refreshing the page

### Database Issues
- Delete `medical_imaging.db`
- Delete `secret.key`
- Run `python app.py` to reinitialize

## Files Created Automatically

After first run, these files are created:
- `medical_imaging.db` - SQLite database
- `secret.key` - Encryption key (KEEP SECURE!)
- `static/encrypted_images/` - Encrypted image storage

## Important Notes

⚠️ **Admin Credentials:** Hardcoded in app.py - Do not register admin accounts!

⚠️ **DO NOT SHARE** `secret.key` - This is your encryption key!

⚠️ **DO NOT DELETE** `secret.key` - You won't be able to decrypt existing images!

⚠️ **BACKUP** `medical_imaging.db` - This contains all your data!

ℹ️ **Admin Access:** Only use hardcoded credentials (admin@hospital.com / Admin@123456)

## Next Steps

- Read README.md for detailed documentation
- Explore the admin features
- Test all user workflows
- Check audit logs for activity tracking
- Review blockchain for image records

## Tips

1. Open browser DevTools (F12) to monitor requests
2. Check console for any error messages
3. Images are stored encrypted in `static/encrypted_images/`
4. Database schema is in `database.py`
5. Encryption logic is in `encryption.py`
6. Blockchain logic is in `blockchain.py`

Enjoy using the Secure Medical Imaging System!
