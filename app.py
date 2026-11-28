from flask import Flask, render_template, request, jsonify, redirect, url_for, session
import pandas as pd
from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import os
import logging
import numpy as np
import uuid
from datetime import datetime, timedelta
from bson import ObjectId
import jwt
from flask_mail import Mail, Message

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Import MongoDB configuration
try:
    from db_config import db, users_collection, messages_collection, transactions_collection
    mongodb_available = True
except Exception as e:
    logger.error(f"MongoDB not available: {str(e)}")
    mongodb_available = False

# Initialize Flask application
app = Flask(__name__, static_folder='static', template_folder='templates')
app.secret_key = os.environ.get('SECRET_KEY', 'your_secret_key_here')  # Change this to a secure random key

# Configure Flask-Mail
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = os.environ.get('MAIL_USERNAME')
app.config['MAIL_PASSWORD'] = os.environ.get('MAIL_PASSWORD')
app.config['MAIL_DEFAULT_SENDER'] = os.environ.get('MAIL_USERNAME')
app.config['JWT_SECRET_KEY'] = os.environ.get('JWT_SECRET_KEY', app.secret_key)

# Initialize Flask-Mail
mail = Mail(app)

# Configure upload folder settings
UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)  # Create uploads directory if it doesn't exist
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
ALLOWED_EXTENSIONS = {'csv', 'xlsx', 'xls'}

# Authentication decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Utility function to check allowed file types
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Route for home page
@app.route('/')
def index():
    return render_template('index.html')

# Route for login
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if mongodb_available:
            # Check if user exists in MongoDB
            user = users_collection.find_one({"username": username})
            if user and check_password_hash(user['password'], password):
                session['user'] = username
                return redirect(url_for('home'))
        else:
            # Simple authentication for demo (replace with proper authentication)
            if username == "admin" and password == "password":
                session['user'] = username
                return redirect(url_for('home'))
        
        return render_template('login.html', error="Invalid username or password")
    
    return render_template('login.html')

# Route for signup
@app.route('/signup', methods=['POST'])
def signup():
    if not mongodb_available:
        return jsonify({"status": "error", "message": "MongoDB is not available"}), 500
    
    data = request.get_json()
    username = data.get('username')
    email = data.get('email')
    password = data.get('password')
    
    # Check if username or email already exists
    if users_collection.find_one({"username": username}):
        return jsonify({"status": "error", "message": "Username already exists"}), 400
    
    if users_collection.find_one({"email": email}):
        return jsonify({"status": "error", "message": "Email already exists"}), 400
    
    # Create new user
    hashed_password = generate_password_hash(password)
    user = {
        "username": username,
        "email": email,
        "password": hashed_password,
        "created_at": datetime.utcnow()
    }
    
    users_collection.insert_one(user)
    return jsonify({"status": "success", "message": "User created successfully"}), 201

@app.route('/home')
@login_required
def home():
    return render_template('home.html')

@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('index'))

# Route for upload 
@app.route('/upload')
@login_required
def upload():
    return render_template('upload.html')

# Route for handling file uploads
@app.route('/upload/file', methods=['POST'])
@login_required
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400

    if file and allowed_file(file.filename):
        try:
            # Read the file
            if file.filename.endswith('.csv'):
                df = pd.read_csv(file)
            else:  # xlsx or xls
                df = pd.read_excel(file)

            # Check if dataframe is empty
            if df.empty:
                return jsonify({'error': 'The uploaded file is empty'}), 400
            
            # Make column names case-insensitive
            df.columns = [col.lower() for col in df.columns]
            
            # Check for minimum required columns (adjust based on your needs)
            required_columns_lower = ['customer', 'amount', 'category']
            missing_columns = [col for col in required_columns_lower if col not in df.columns]
            
            if missing_columns:
                return jsonify({'error': f'File is missing required columns: {", ".join(missing_columns)}'}), 400

            # Generate fraud risk scores (simplified for demo)
            df['riskscore'] = np.random.uniform(0, 1, size=len(df))
            
            # Create analytics data
            analytics_data = {
                'totalTransactions': len(df),
                'suspiciousTransactions': int(sum(df['riskscore'] > 0.7)),
                'riskPercentage': float(sum(df['riskscore'] > 0.7) / len(df) * 100),
                'avgRiskScore': float(df['riskscore'].mean()),
                'highRiskTransactions': df[df['riskscore'] > 0.7].to_dict('records')
            }
            
            # Generate a unique ID for this analysis
            analysis_id = str(uuid.uuid4())
            
            if mongodb_available:
                # Store in MongoDB instead of session
                transactions_collection.insert_one({
                    'analysis_id': analysis_id,
                    'user': session.get('user'),
                    'timestamp': datetime.utcnow(),
                    'analytics_data': analytics_data,
                    'high_risk_transactions': df[df['riskscore'] > 0.7].to_dict('records')
                })
                
                # Store only the ID in session
                session['current_analysis_id'] = analysis_id
            else:
                # Fallback to session storage with minimal data
                session['analytics_data'] = analytics_data
                # Store only high risk transactions to reduce session size
                session['high_risk_transactions'] = df[df['riskscore'] > 0.7].to_dict('records')

            return jsonify({
                'status': 'success',
                'redirect': '/analytics'
            })

        except Exception as e:
            logger.error(f"Error processing file: {str(e)}")
            return jsonify({'error': f'Error processing file: {str(e)}'}), 500

    return jsonify({'error': 'Invalid file type. Please upload CSV or Excel files.'}), 400

@app.route('/analytics')
@login_required
def analytics():
    if mongodb_available and 'current_analysis_id' in session:
        # Retrieve data from MongoDB
        analysis = transactions_collection.find_one({'analysis_id': session['current_analysis_id']})
        if analysis:
            analytics_data = analysis.get('analytics_data', {})
            high_risk_transactions = analysis.get('high_risk_transactions', [])
            return render_template('analytics.html', 
                                  analytics=analytics_data,
                                  fraud_data=high_risk_transactions)
    elif 'analytics_data' in session:
        # Fallback to session data
        analytics_data = session.get('analytics_data', {})
        high_risk_transactions = session.get('high_risk_transactions', [])
        return render_template('analytics.html', 
                              analytics=analytics_data,
                              fraud_data=high_risk_transactions)
    
    # No data available
    return redirect(url_for('index', error='No data available. Please upload a file first.'))

# Route for history page
@app.route('/history')
@login_required
def history():
    if mongodb_available:
        # Get user's transaction history from MongoDB
        user_history = list(transactions_collection.find(
            {'user': session.get('user')},
            {'analysis_id': 1, 'timestamp': 1, 'analytics_data.totalTransactions': 1}
        ).sort('timestamp', -1))
        
        return render_template('dash.html', history=user_history)
    
    return render_template('dash.html')

@app.route('/adminpanel')
@login_required
def adminpanel():
    return render_template('adminpanel.html')

# Route for contact form submission
@app.route('/contact', methods=['POST'])
def contact():
    if not mongodb_available:
        return jsonify({"status": "error", "message": "MongoDB is not available"}), 500
    
    data = request.get_json()
    message = {
        "name": data.get('name'),
        "email": data.get('email'),
        "message": data.get('message'),
        "created_at": datetime.utcnow()
    }
    
    messages_collection.insert_one(message)
    return jsonify({"status": "success", "message": "Message sent successfully"}), 201

# Updated route for direct password reset (without email)
@app.route('/reset-password', methods=['POST'])
def reset_password():
    if not mongodb_available:
        return jsonify({"success": False, "message": "Service unavailable"}), 500
    
    data = request.get_json()
    username = data.get("username")
    new_password = data.get("password")

    if not username or not new_password:
        return jsonify({"success": False, "message": "Missing username or password"}), 400
    
    # Find user by username
    user = users_collection.find_one({"username": username})
    if not user:
        # For security reasons, don't reveal if the user exists or not
        return jsonify({"success": False, "message": "If the username exists, password has been updated"}), 200

    # Validate password (server-side validation)
    if len(new_password) < 8:
        return jsonify({"success": False, "message": "Password must be at least 8 characters long"}), 400
    
    # Hash the new password
    hashed_password = generate_password_hash(new_password)
    
    # Update the password in the database
    result = users_collection.update_one(
        {"username": username}, 
        {"$set": {"password": hashed_password}}
    )
    
    if result.modified_count > 0:
        # Log the successful password reset
        logger.info(f"Password reset successful for user: {username}")
        
        # Try to send a confirmation email
        try:
            user_email = user.get('email')
            if user_email:
                msg = Message(
                    subject="FraudGuard - Password Reset Confirmation",
                    recipients=[user_email]
                )
                
                msg.body = f"""Hello {username},

Your password for FraudGuard has been reset successfully.

If you did not initiate this password change, please contact support immediately.

Best regards,
The FraudGuard Team
"""
                mail.send(msg)
                logger.info(f"Password reset confirmation email sent to: {user_email}")
        except Exception as e:
            # Log the error but don't fail the request
            logger.error(f"Error sending password reset confirmation email: {str(e)}")
        
        return jsonify({
            "success": True, 
            "message": "Password updated successfully! You can now log in with your new password."
        })
    else:
        logger.warning(f"Password reset failed for user: {username}")
        return jsonify({"success": False, "message": "Failed to update password"}), 500

# API routes for email-based password reset
@app.route('/api/forgot-password', methods=['POST'])
def forgot_password():
    if not mongodb_available:
        return jsonify({"status": "error", "message": "Service unavailable"}), 500
    
    data = request.get_json()
    username = data.get('username')
    
    # Find user by username
    user = users_collection.find_one({"username": username})
    if not user:
        # Don't reveal if user exists
        return jsonify({
            "status": "success",
            "message": "If an account exists with this username, you will receive a password reset email."
        })
    
    # Generate password reset token
    token = jwt.encode({
        'user_id': str(user['_id']),
        'exp': datetime.utcnow() + timedelta(hours=1)
    }, app.config['JWT_SECRET_KEY'])
    
    # Create reset password link
    reset_link = f"{request.host_url}reset-password?token={token}"
    
    try:
        # Create email message
        msg = Message(
            subject="FraudGuard - Password Reset Request",
            recipients=[user['email']]
        )
        
        # Email body
        msg.body = f"""Hello {username},

You recently requested to reset your password for your FraudGuard account. Click the link below to reset it:

{reset_link}

This link will expire in 1 hour.

If you did not request a password reset, please ignore this email or contact support if you have concerns.

Best regards,
The FraudGuard Team
"""
        
        # Send email
        mail.send(msg)
        logger.info(f"Password reset email sent to {user['email']} for user {username}")
        
        return jsonify({
            "status": "success",
            "message": "Password reset instructions have been sent to your email."
        })
        
    except Exception as e:
        logger.error(f"Error sending password reset email: {str(e)}")
        return jsonify({
            "status": "error",
            "message": "Error sending password reset email. Please try again later."
        }), 500

# Main entry point
if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=8080)

