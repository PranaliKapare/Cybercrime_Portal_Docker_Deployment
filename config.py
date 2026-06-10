import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'cybercrime-portal-secret-2024'

    # MySQL Configuration — update these before running
    MYSQL_HOST     = 'localhost'
    MYSQL_USER     = 'root'
    MYSQL_PASSWORD = 'your_password'
    MYSQL_DB       = 'cybercrime_portal'
    MYSQL_CURSORCLASS = 'DictCursor'

    UPLOAD_FOLDER  = 'uploads'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024   # 16 MB max upload
    ALLOWED_EXTENSIONS = {'pdf', 'png', 'jpg', 'jpeg', 'doc', 'docx'}
