# Deployment & Configuration Guide

## Pre-Deployment Checklist

- [x] All modules tested and working
- [x] Database schema created
- [x] Encryption system initialized
- [x] Blockchain ledger functional
- [x] All routes implemented
- [x] HTML templates created
- [x] Requirements file ready

## Running the Application

### Development Mode
```bash
cd c:\Users\tharu\OneDrive\Desktop\DiseaseImage\secure_medical_imaging
python app.py
```

The application will start on: **http://127.0.0.1:5000**

### Production Mode (Recommended)

#### Option 1: Using Gunicorn
```bash
pip install gunicorn
gunicorn --workers 4 --bind 0.0.0.0:5000 app:app
```

#### Option 2: Using uWSGI
```bash
pip install uwsgi
uwsgi --http :5000 --wsgi-file app.py --callable app --processes 4 --threads 2
```

#### Option 3: Using Waitress
```bash
pip install waitress
waitress-serve --port=5000 app:app
```

## Environment Configuration

### Set Environment Variables
```bash
# Windows
set FLASK_ENV=production
set SECRET_KEY=your-secure-secret-key-here

# macOS/Linux
export FLASK_ENV=production
export SECRET_KEY=your-secure-secret-key-here
```

## Security Hardening for Production

### 1. Update Secret Key
Edit `app.py` line 18:
```python
app.secret_key = 'generate-a-new-secure-key-here'
```

### 2. Enable HTTPS
```python
from flask_sslify import SSLify
sslify = SSLify(app)
```

### 3. Add Security Headers
```python
@app.after_request
def set_security_headers(response):
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'SAMEORIGIN'
    response.headers['X-XSS-Protection'] = '1; mode=block'
    response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
    return response
```

### 4. Rate Limiting
```bash
pip install flask-limiter
```

### 5. CORS Configuration
```bash
pip install flask-cors
```

## Database Backup

### Automated Backup Script
```python
import shutil
from datetime import datetime

def backup_database():
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    backup_file = f'backups/medical_imaging_{timestamp}.db'
    shutil.copy('medical_imaging.db', backup_file)
    print(f'Backup created: {backup_file}')

if __name__ == '__main__':
    backup_database()
```

## Monitoring & Logging

### File Logging
```python
import logging
from logging.handlers import RotatingFileHandler

handler = RotatingFileHandler('app.log', maxBytes=10485760, backupCount=10)
handler.setFormatter(logging.Formatter(
    '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
))
app.logger.addHandler(handler)
```

### System Monitoring
- Monitor CPU usage
- Monitor memory consumption
- Monitor disk space
- Monitor database size

## Scaling Considerations

### Database Optimization
```sql
CREATE INDEX idx_user_id ON users(id);
CREATE INDEX idx_patient_id ON images(patient_id);
CREATE INDEX idx_image_id ON permissions(image_id);
CREATE INDEX idx_doctor_id ON permissions(doctor_id);
```

### Caching Strategy
```bash
pip install flask-caching
```

### Load Balancing
- Use Nginx as reverse proxy
- Implement session persistence
- Use database connection pooling

## Docker Deployment

### Dockerfile
```dockerfile
FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app:app"]
```

### Docker Compose
```yaml
version: '3.8'

services:
  web:
    build: .
    ports:
      - "5000:5000"
    volumes:
      - ./static:/app/static
      - ./medical_imaging.db:/app/medical_imaging.db
    environment:
      - FLASK_ENV=production
```

## Cloud Deployment

### AWS Elastic Beanstalk
```bash
pip install awsebcli
eb init
eb create secure-medical-imaging-env
eb deploy
```

### Heroku Deployment
```bash
# Add Procfile
echo "web: gunicorn app:app" > Procfile

# Deploy
heroku login
heroku create secure-medical-imaging
git push heroku main
```

### Google Cloud Run
```bash
gcloud run deploy secure-medical-imaging \
  --source . \
  --platform managed \
  --region us-central1
```

## Troubleshooting Deployment

### Port Already in Use
```bash
# Find process using port 5000
lsof -i :5000

# Kill process
kill -9 <PID>
```

### Database Connection Issues
- Check database file permissions
- Verify database path
- Ensure backup recovery if needed

### Memory Issues
- Optimize image processing
- Implement pagination
- Use caching

## Performance Optimization Tips

1. **Image Compression**
   - Use PIL to compress uploaded images
   - Reduce file sizes before encryption

2. **Database Indexing**
   - Index frequently queried columns
   - Use EXPLAIN to analyze queries

3. **Caching**
   - Cache blockchain verification results
   - Cache user permissions

4. **Pagination**
   - Paginate large image lists
   - Paginate audit logs

5. **Async Tasks**
   - Use Celery for background jobs
   - Process encryption asynchronously

## Health Check Endpoint

```python
@app.route('/health')
def health_check():
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat()
    }), 200
```

## Monitoring Endpoints

```python
@app.route('/api/stats')
@admin_required
def stats():
    users = get_all_users()
    return jsonify({
        'total_users': len(users),
        'patients': len([u for u in users if u['role'] == 'patient']),
        'doctors': len([u for u in users if u['role'] == 'doctor']),
        'admins': len([u for u in users if u['role'] == 'admin'])
    })
```

## Maintenance Schedule

### Daily
- Monitor logs
- Check disk space
- Verify service availability

### Weekly
- Review audit logs
- Backup database
- Check system resources

### Monthly
- Security review
- Performance analysis
- Update dependencies

### Quarterly
- Penetration testing
- Disaster recovery test
- Compliance audit

## Support & Resources

- Flask Documentation: https://flask.palletsprojects.com/
- Cryptography Guide: https://cryptography.io/
- SQLite Documentation: https://www.sqlite.org/docs.html
- Blockchain Basics: https://en.wikipedia.org/wiki/Blockchain
