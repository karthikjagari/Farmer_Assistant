#!/usr/bin/env python3
"""
Farmer Assistance Platform - Main Application
A multilingual platform for farmers to get expert advice
"""

from flask import Flask, render_template, request, jsonify, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from flask_mail import Mail, Message
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import os
import random
import string
import jwt
import datetime
from datetime import timedelta
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'your-secret-key-here')

# Database configuration - PostgreSQL for production, SQLite for local development
database_url = os.getenv('DATABASE_URL')
if database_url:
    # PostgreSQL for production (Netlify/Vercel)
    # Convert postgres:// to postgresql:// and use psycopg3 if available
    if database_url.startswith('postgres://'):
        database_url = database_url.replace('postgres://', 'postgresql+psycopg://', 1)
    elif database_url.startswith('postgresql://') and 'psycopg' not in database_url:
        # Use psycopg3 if psycopg is installed (modern driver with better Python 3.14 support)
        database_url = database_url.replace('postgresql://', 'postgresql+psycopg://', 1)
    app.config['SQLALCHEMY_DATABASE_URI'] = database_url
else:
    # SQLite for local development
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///farmer_assistance.db'

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
    'pool_pre_ping': True,
    'pool_recycle': 300,
}

# File upload configuration
# For Vercel, use external storage (S3, Cloudinary, etc.)
# For local, use local uploads folder
if os.getenv('VERCEL'):
    # Vercel deployment - use external storage
    app.config['UPLOAD_FOLDER'] = None  # Files should go to external storage
    app.config['USE_EXTERNAL_STORAGE'] = True
else:
    # Local development
    app.config['UPLOAD_FOLDER'] = 'uploads'
    app.config['USE_EXTERNAL_STORAGE'] = False
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Email configuration
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = os.getenv('MAIL_USERNAME')
app.config['MAIL_PASSWORD'] = os.getenv('MAIL_PASSWORD')

# Initialize extensions
db = SQLAlchemy(app)
mail = Mail(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
CORS(app)

# Create upload folder only for local development
if not app.config.get('USE_EXTERNAL_STORAGE', False):
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Database Models
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(15), nullable=False)
    district = db.Column(db.String(100), nullable=False)
    language = db.Column(db.String(50), nullable=False)
    user_type = db.Column(db.String(20), nullable=False)  # farmer, expert, admin
    is_verified = db.Column(db.Boolean, default=False)
    otp = db.Column(db.String(6))
    otp_expiry = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

class Topic(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    category = db.Column(db.String(50), nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    created_by = db.Column(db.Integer, db.ForeignKey('user.id'))
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

class Query(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    farmer_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    topic_id = db.Column(db.Integer, db.ForeignKey('topic.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    query_type = db.Column(db.String(20), nullable=False)  # text, image, voice, video
    media_path = db.Column(db.String(500))
    language = db.Column(db.String(50), nullable=False)
    status = db.Column(db.String(20), default='pending')  # pending, assigned, resolved
    assigned_expert = db.Column(db.Integer, db.ForeignKey('user.id'))
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    resolved_at = db.Column(db.DateTime)

class Response(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    query_id = db.Column(db.Integer, db.ForeignKey('query.id'), nullable=False)
    expert_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    response_text = db.Column(db.Text, nullable=False)
    media_path = db.Column(db.String(500))
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

class ExpertArea(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    expert_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    district = db.Column(db.String(100), nullable=False)
    topics = db.Column(db.Text)  # JSON string of topic IDs

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Utility functions
def generate_otp():
    return ''.join(random.choices(string.digits, k=6))

def send_otp_email(email, otp):
    try:
        msg = Message('OTP Verification - Farmer Assistance Platform',
                     sender=app.config['MAIL_USERNAME'],
                     recipients=[email])
        msg.body = f'Your OTP for verification is: {otp}\nThis OTP will expire in 10 minutes.'
        mail.send(msg)
        return True
    except Exception as e:
        print(f"Email error: {e}")
        return False

def allowed_file(filename):
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'mp4', 'avi', 'mov', 'mp3', 'wav'}
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        try:
            data = request.get_json()
            
            # Validate required fields
            required_fields = ['username', 'email', 'password', 'phone', 'district', 'language', 'user_type']
            for field in required_fields:
                if field not in data or not data[field]:
                    return jsonify({'error': f'{field.replace("_", " ").title()} is required'}), 400
            
            # Check if email already exists
            if User.query.filter_by(email=data['email']).first():
                return jsonify({'error': 'Email already registered. Please use a different email or login.'}), 400
            
            # Check if username already exists
            if User.query.filter_by(username=data['username']).first():
                return jsonify({'error': 'Username already taken. Please choose a different username.'}), 400
            
            # Validate password length
            if len(data['password']) < 6:
                return jsonify({'error': 'Password must be at least 6 characters long'}), 400
            
            # Generate OTP
            otp = generate_otp()
            otp_expiry = datetime.datetime.utcnow() + timedelta(minutes=10)
            
            # Create user
            user = User(
                username=data['username'],
                email=data['email'],
                password_hash=generate_password_hash(data['password']),
                phone=data['phone'],
                district=data['district'],
                language=data['language'],
                user_type=data['user_type'],
                otp=otp,
                otp_expiry=otp_expiry
            )
            
            db.session.add(user)
            db.session.commit()
            
            # Send OTP email
            email_sent = send_otp_email(data['email'], otp)
            if email_sent:
                return jsonify({'message': 'Registration successful. Please check your email for OTP verification.'})
            else:
                # For development: show OTP in console and allow registration to proceed
                print(f"Email not configured. OTP for {data['email']}: {otp}")
                return jsonify({'message': f'Registration successful! OTP: {otp} (Email not configured - check console for OTP)'})
        except Exception as e:
            print(f"Registration error: {str(e)}")
            return jsonify({'error': 'An error occurred during registration. Please try again.'}), 500
    
    return render_template('register.html')

@app.route('/verify_otp', methods=['POST'])
def verify_otp():
    data = request.get_json()
    user = User.query.filter_by(email=data['email']).first()
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    if user.otp != data['otp']:
        return jsonify({'error': 'Invalid OTP'}), 400
    
    if user.otp_expiry < datetime.datetime.utcnow():
        return jsonify({'error': 'OTP expired'}), 400
    
    user.is_verified = True
    user.otp = None
    user.otp_expiry = None
    db.session.commit()
    
    return jsonify({'message': 'Email verified successfully'})

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        try:
            data = request.get_json()
            
            # Validate required fields
            if not data or 'email' not in data or 'password' not in data:
                return jsonify({'error': 'Email and password are required'}), 400
            
            if not data['email'] or not data['password']:
                return jsonify({'error': 'Email and password cannot be empty'}), 400
            
            user = User.query.filter_by(email=data['email']).first()
            
            if not user:
                return jsonify({'error': 'Invalid email or password'}), 401
            
            if not check_password_hash(user.password_hash, data['password']):
                return jsonify({'error': 'Invalid email or password'}), 401
            
            if not user.is_verified:
                return jsonify({'error': 'Please verify your email first. Check your email for the OTP verification code.'}), 400
            
            login_user(user, remember=True)
            return jsonify({'message': 'Login successful', 'user_type': user.user_type})
        except Exception as e:
            print(f"Login error: {str(e)}")
            return jsonify({'error': 'An error occurred during login. Please try again.'}), 500
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    if current_user.user_type == 'farmer':
        queries = Query.query.filter_by(farmer_id=current_user.id).order_by(Query.created_at.desc()).all()
        return render_template('farmer_dashboard.html', queries=queries)
    elif current_user.user_type == 'expert':
        # Show all pending queries and queries assigned to this expert
        available_queries = Query.query.filter(
            (Query.status == 'pending') | 
            ((Query.assigned_expert == current_user.id) & (Query.status == 'assigned'))
        ).order_by(Query.created_at.desc()).all()
        return render_template('expert_dashboard.html', queries=available_queries)
    else:  # admin
        users = User.query.all()
        queries = Query.query.all()
        return render_template('admin_dashboard.html', users=users, queries=queries)

@app.route('/submit_query', methods=['GET', 'POST'])
@login_required
def submit_query():
    if current_user.user_type != 'farmer':
        return jsonify({'error': 'Only farmers can submit queries'}), 403
    
    if request.method == 'POST':
        data = request.form
        files = request.files
        
        # Handle file upload
        media_path = None
        if 'media' in files and files['media'].filename:
            file = files['media']
            if file and allowed_file(file.filename):
                if app.config.get('USE_EXTERNAL_STORAGE', False):
                    # For Vercel: Upload to external storage (S3, Cloudinary, etc.)
                    # TODO: Implement external storage upload
                    # For now, store file data in database or use a service like Cloudinary
                    # Example: media_path = upload_to_cloudinary(file)
                    media_path = f"external_storage/{secure_filename(file.filename)}"
                    # Note: In production, implement actual external storage upload
                else:
                    # Local development: Save to uploads folder
                    filename = secure_filename(file.filename)
                    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                    file.save(filepath)
                    media_path = filepath
        
        # Create query
        query = Query(
            farmer_id=current_user.id,
            topic_id=data['topic_id'],
            title=data['title'],
            description=data['description'],
            query_type=data['query_type'],
            media_path=media_path,
            language=current_user.language
        )
        
        db.session.add(query)
        db.session.commit()
        
        return jsonify({'message': 'Query submitted successfully'})
    
    topics = Topic.query.filter_by(is_active=True).all()
    return render_template('submit_query.html', topics=topics)

@app.route('/expert/assign_query/<int:query_id>', methods=['POST'])
@login_required
def assign_query(query_id):
    if current_user.user_type != 'expert':
        return jsonify({'error': 'Only experts can be assigned queries'}), 403
    
    query = Query.query.get_or_404(query_id)
    if query.status != 'pending':
        return jsonify({'error': 'Query is not available for assignment'}), 400
    
    query.assigned_expert = current_user.id
    query.status = 'assigned'
    db.session.commit()
    
    return jsonify({'message': 'Query assigned successfully'})

@app.route('/expert/respond_query/<int:query_id>', methods=['POST'])
@login_required
def respond_query(query_id):
    if current_user.user_type != 'expert':
        return jsonify({'error': 'Only experts can respond to queries'}), 403
    
    data = request.get_json()
    query = Query.query.get_or_404(query_id)
    
    if query.assigned_expert != current_user.id:
        return jsonify({'error': 'You are not assigned to this query'}), 403
    
    # Create response
    response = Response(
        query_id=query_id,
        expert_id=current_user.id,
        response_text=data['response']
    )
    
    query.status = 'resolved'
    query.resolved_at = datetime.datetime.utcnow()
    
    db.session.add(response)
    db.session.commit()
    
    return jsonify({'message': 'Response submitted successfully'})

@app.route('/admin/manage_topics', methods=['GET', 'POST'])
@login_required
def manage_topics():
    if current_user.user_type != 'admin':
        return jsonify({'error': 'Admin access required'}), 403
    
    if request.method == 'POST':
        data = request.get_json()
        topic = Topic(
            name=data['name'],
            description=data['description'],
            category=data['category'],
            created_by=current_user.id
        )
        db.session.add(topic)
        db.session.commit()
        return jsonify({'message': 'Topic created successfully'})
    
    topics = Topic.query.all()
    return render_template('manage_topics.html', topics=topics)

@app.route('/admin/manage_experts', methods=['GET', 'POST'])
@login_required
def manage_experts():
    if current_user.user_type != 'admin':
        return jsonify({'error': 'Admin access required'}), 403
    
    if request.method == 'POST':
        data = request.get_json()
        expert_area = ExpertArea(
            expert_id=data['expert_id'],
            district=data['district'],
            topics=data['topics']
        )
        db.session.add(expert_area)
        db.session.commit()
        return jsonify({'message': 'Expert area assigned successfully'})
    
    experts = User.query.filter_by(user_type='expert').all()
    expert_areas = ExpertArea.query.all()
    return render_template('manage_experts.html', experts=experts, expert_areas=expert_areas)

@app.route('/api/topics')
def get_topics():
    topics = Topic.query.filter_by(is_active=True).all()
    return jsonify([{
        'id': topic.id,
        'name': topic.name,
        'description': topic.description,
        'category': topic.category
    } for topic in topics])

@app.route('/api/queries/<int:query_id>')
@login_required
def get_query(query_id):
    query = Query.query.get_or_404(query_id)
    responses = Response.query.filter_by(query_id=query_id).all()
    
    return jsonify({
        'query': {
            'id': query.id,
            'title': query.title,
            'description': query.description,
            'status': query.status,
            'created_at': query.created_at.isoformat(),
            'media_path': query.media_path
        },
        'responses': [{
            'id': response.id,
            'response_text': response.response_text,
            'created_at': response.created_at.isoformat(),
            'expert_name': User.query.get(response.expert_id).username
        } for response in responses]
    })

@app.route('/api/available_queries')
@login_required
def get_available_queries():
    if current_user.user_type != 'expert':
        return jsonify({'error': 'Access denied'}), 403
    
    # Get all pending queries and queries assigned to this expert
    queries = Query.query.filter(
        (Query.status == 'pending') | 
        ((Query.assigned_expert == current_user.id) & (Query.status == 'assigned'))
    ).order_by(Query.created_at.desc()).all()
    
    return jsonify([{
        'id': query.id,
        'title': query.title,
        'description': query.description,
        'status': query.status,
        'query_type': query.query_type,
        'language': query.language,
        'media_path': query.media_path,
        'created_at': query.created_at.isoformat(),
        'farmer_name': User.query.get(query.farmer_id).username,
        'topic_name': Topic.query.get(query.topic_id).name
    } for query in queries])

@app.route('/api/init-db', methods=['POST'])
def init_database():
    """
    One-time database initialization endpoint
    Call this once after deployment to set up the database
    SECURITY: Remove or protect this route after initialization!
    """
    init_key = os.getenv('INIT_DB_KEY', 'change-this-key')
    provided_key = request.headers.get('X-Init-Key') or request.json.get('init_key') if request.is_json else None
    
    if provided_key != init_key:
        return jsonify({'error': 'Unauthorized. Provide X-Init-Key header or init_key in body.'}), 401
    
    try:
        with app.app_context():
            # Create tables
            db.create_all()
            
            # Create admin user
            admin = User.query.filter_by(user_type='admin').first()
            if not admin:
                from werkzeug.security import generate_password_hash
                admin = User(
                    username='admin',
                    email='admin@farmerassistant.com',
                    password_hash=generate_password_hash('admin123'),
                    phone='1234567890',
                    district='Mumbai',
                    language='en',
                    user_type='admin',
                    is_verified=True
                )
                db.session.add(admin)
                db.session.commit()
            
            # Create sample topics
            if Topic.query.count() == 0:
                topics_data = [
                    {'name': 'Crop Diseases', 'description': 'Identification and treatment of plant diseases', 'category': 'crop_diseases'},
                    {'name': 'Pest Management', 'description': 'Control and prevention of agricultural pests', 'category': 'pest_management'},
                    {'name': 'Soil Health', 'description': 'Soil testing, improvement, and maintenance', 'category': 'soil_health'},
                    {'name': 'Irrigation', 'description': 'Water management and irrigation systems', 'category': 'irrigation'},
                    {'name': 'Fertilizers', 'description': 'Organic and chemical fertilizer application', 'category': 'fertilizers'},
                    {'name': 'Weather Information', 'description': 'Weather forecasts and climate advice', 'category': 'weather'},
                    {'name': 'Market Prices', 'description': 'Current crop prices and market trends', 'category': 'market_prices'},
                    {'name': 'Farming Equipment', 'description': 'Agricultural machinery and tools', 'category': 'equipment'},
                    {'name': 'Organic Farming', 'description': 'Sustainable and organic farming practices', 'category': 'organic_farming'}
                ]
                for topic_data in topics_data:
                    topic = Topic(**topic_data)
                    db.session.add(topic)
                db.session.commit()
        
        return jsonify({
            'message': 'Database initialized successfully',
            'admin_credentials': {
                'email': 'admin@farmerassistant.com',
                'password': 'admin123',
                'warning': 'Please change these credentials immediately!'
            }
        })
    except Exception as e:
        return jsonify({'error': f'Database initialization failed: {str(e)}'}), 500

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
