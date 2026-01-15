import firebase_admin
from firebase_admin import credentials
from app.configs.settings import settings

# Initialize Firebase Admin SDK

try:
    cred = credentials.Certificate(settings.FIREBASE_CREDENTIALS_PATH)
    firebase_app = firebase_admin.initialize_app(cred)
    print(f"Firebase initialized successfully")
except Exception as e:
    print(f"Error initializing Firebase: {e}")
    firebase_app = None
