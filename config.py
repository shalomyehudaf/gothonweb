import os, secrets
APP_NAME = os.environ.get('APPTEST_APP_NAME', 'Gothons of Planet Percal #25')
DEBUG_STR = os.environ.get('APPTEST_DEBUG', 'False')
DEBUG = DEBUG_STR.lower() in ('true', '1', 't', 'yes', 'y')
DATABASE_URL = os.environ.get('APPTEST_DATABASE_URL', 'sqlite:///./apptest_default.db')
API_KEY = os.environ.get('APPTEST_API_KEY')
API_TIMEOUT = int(os.environ.get('APPTEST_API_TIMEOUT', '30'))
SECRET_KEY = os.environ.get('APPTEST_SECRET_KEY', secrets.token_hex(16))