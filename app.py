from flask import Flask, render_template
from flask_pymongo import PyMongo
from flask_session import Session
import os

app = Flask(__name__)

from dotenv import load_dotenv
load_dotenv()

secret_key = os.environ.get('SECRET_KEY')
mongo_uri = os.environ.get('MONGO_URI')
if not secret_key:
    raise RuntimeError('SECRET_KEY environment variable is required')
if not mongo_uri:
    raise RuntimeError('MONGO_URI environment variable is required')

app.config['SECRET_KEY'] = secret_key
app.config['SESSION_TYPE'] = 'filesystem'
app.config['SESSION_COOKIE_NAME'] = 'session'
app.config['MONGO_URI'] = mongo_uri
app.config['SESSION_PERMANENT'] = False
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['SESSION_COOKIE_SECURE'] = os.environ.get('SESSION_COOKIE_SECURE', 'true').lower() == 'true'

Session(app)
mongo = PyMongo(app)

try:
    mongo.db.command('ping')
    print("[OK] MongoDB connected successfully!")
except Exception as e:
    print(f"[ERROR] MongoDB connection failed: {e}")
    raise

app.mongo = mongo

from models.mongo_models import init_mongo
init_mongo(app)

from routes.auth import auth_routes
from routes.admin import admin_routes
from routes.employee import employee_routes
from routes.public import public_routes
from routes.ai_features import ai_routes

app.register_blueprint(auth_routes)
app.register_blueprint(admin_routes, url_prefix='/admin')
app.register_blueprint(employee_routes, url_prefix='/employee')
app.register_blueprint(public_routes, url_prefix='/public')
app.register_blueprint(ai_routes, url_prefix='/ai')

@app.route('/')
def index():
    return render_template('index.html', now=__import__('datetime').datetime.now())

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
