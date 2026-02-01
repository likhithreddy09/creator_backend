import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Application configuration class"""
    
    # Flask Configuration
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    
    # MongoDB Configuration
    MONGO_URI = os.getenv('MONGO_URI', 'mongodb+srv://likhithreddy150_db_user:VZiHx5DUMoPlXjAw@cluster0.ih7mnqt.mongodb.net/?')
    DATABASE_NAME = os.getenv('DATABASE_NAME', 'instagram_backend')
    
    # Instagram/Meta OAuth Configuration
    INSTAGRAM_APP_ID = os.getenv('INSTAGRAM_APP_ID')
    INSTAGRAM_APP_SECRET = os.getenv('INSTAGRAM_APP_SECRET')
    INSTAGRAM_REDIRECT_URI = os.getenv('INSTAGRAM_REDIRECT_URI', 'http://localhost:5000/api/instagram/callback')
    
    # OAuth Scopes
    INSTAGRAM_SCOPES = [
        'instagram_basic',
        'instagram_manage_insights', 
        'pages_show_list'
    ]
    
    # Instagram Graph API URLs
    INSTAGRAM_AUTH_URL = 'https://www.facebook.com/v18.0/dialog/oauth'
    INSTAGRAM_TOKEN_URL = 'https://graph.facebook.com/v18.0/oauth/access_token'
    INSTAGRAM_API_URL = 'https://graph.facebook.com/v18.0'
    
    # Background Job Configuration
    SYNC_INTERVAL_HOURS = int(os.getenv('SYNC_INTERVAL_HOURS', '24'))
    
    # Security Configuration
    TOKEN_EXPIRY_BUFFER = int(os.getenv('TOKEN_EXPIRY_BUFFER', '3600'))  # 1 hour buffer
    
    @classmethod
    def validate_config(cls):
        """Validate required configuration variables"""
        required_vars = [
            'INSTAGRAM_APP_ID',
            'INSTAGRAM_APP_SECRET'
        ]
        
        missing_vars = [var for var in required_vars if not getattr(cls, var)]
        
        if missing_vars:
            raise ValueError(f"Missing required environment variables: {', '.join(missing_vars)}")
        
        return True
