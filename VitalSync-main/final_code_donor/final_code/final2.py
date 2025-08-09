import os
import random
import csv
import re
from flask import Flask, request, redirect, url_for, session, flash, render_template
from flask_mail import Mail, Message
from werkzeug.utils import secure_filename
from PIL import Image
import pytesseract
from flask_sqlalchemy import SQLAlchemy
import joblib
import pandas as pd


app = Flask(__name__)
app.secret_key = 'your_secret_key'

# Flask-Mail configuration
app.config.update(
    MAIL_SERVER='smtp.gmail.com',
    MAIL_PORT=587,
    MAIL_USE_TLS=True,
    MAIL_USERNAME='nivethaniv13603@gmail.com',
    MAIL_PASSWORD='ouomoorxpeimtyef'
)
mail = Mail(app)

# Database configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Load ML model
loaded_pipeline = joblib.load('organ_location_predictor.pkl')

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)
    document = db.Column(db.String(200), nullable=True)
    verified = db.Column(db.Boolean, default=False)
    aadhaar = db.Column(db.String(12), nullable=True)
    document_verified = db.Column(db.Boolean, default=False)

with app.app_context():
    db.create_all()

def load_authorized_aadhaars(filename):
    aadhaars = []
    try:
        with open(filename, newline='') as csvfile:
            csvreader = csv.reader(csvfile)
            header = next(csvreader)
            if header and not header[0].isdigit():
                pass
            else:
                aadhaars.append(header[0].strip())
            for row in csvreader:
                if row:
                    aadhaars.append(row[0].strip())
    except Exception as e:
        print(f"Error loading authorized Aadhaar numbers: {e}")
    return aadhaars

authorized_aadhaars = load_authorized_aadhaars('authorized_aadhaars.csv')

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash('Email already registered. Please log in.', 'error')
            return redirect(url_for('login'))
            
        new_user = User(username=username, email=email, password=password)
        db.session.add(new_user)
        db.session.commit()
        
        flash('Registration successful. Please log in.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = User.query.filter_by(email=email).first()
        if user and user.password == password:
            otp = random.randint(100000, 999999)
            session['otp'] = otp
            session['email'] = email
            
            msg = Message(
                subject='Your OTP Code',
                sender=app.config['MAIL_USERNAME'],
                recipients=[email]
            )
            msg.body = f'Your OTP is: {otp}'
            
            try:
                mail.send(msg)
            except Exception as e:
                flash(f'Error sending email OTP: {e}', 'error')
                return redirect(url_for('login'))
                
            flash('An OTP has been sent to your email. Please verify to log in.', 'info')
            return redirect(url_for('verify_otp'))
        else:
            flash('Invalid credentials. Please try again.', 'error')
            return redirect(url_for('login'))
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('email', None)
    flash('You have been logged out.', 'info')
    return redirect(url_for('home'))

@app.route('/verify', methods=['GET', 'POST'])
def verify_otp():
    email = session.get('email')
    if not email:
        flash('Session expired. Please log in again.', 'error')
        return redirect(url_for('login'))
        
    if request.method == 'POST':
        entered_otp = request.form.get('otp')
        stored_otp = session.get('otp')
        
        if str(stored_otp) == entered_otp:
            user = User.query.filter_by(email=email).first()
            user.verified = True
            db.session.commit()
            
            flash('OTP verified successfully. You are now logged in.', 'success')
            return redirect(url_for('upload_document'))
        else:
            flash('Invalid OTP. Please try again.', 'error')
            return redirect(url_for('verify_otp'))
    
    return render_template('verify.html')

@app.route('/upload_document', methods=['GET', 'POST'])
def upload_document():
    email = session.get('email')
    user = User.query.filter_by(email=email).first()
    if not email or not user or not user.verified:
        flash('You must be logged in and verified to upload a document.', 'error')
        return redirect(url_for('login'))
        
    if request.method == 'POST':
        if 'document' not in request.files:
            flash('No file part in the request.', 'error')
            return redirect(request.url)
            
        file = request.files['document']
        if file.filename == '':
            flash('No file selected.', 'error')
            return redirect(request.url)
            
        filename = secure_filename(file.filename)
        upload_folder = 'uploads'
        if not os.path.exists(upload_folder):
            os.makedirs(upload_folder)
        file_path = os.path.join(upload_folder, filename)
        file.save(file_path)
        
        try:
            ocr_text = pytesseract.image_to_string(Image.open(file_path))
            match = re.search(r'\b\d{4}\s?\d{4}\s?\d{4}\b', ocr_text)
            if match:
                aadhaar_number = match.group().replace(" ", "")
                if len(aadhaar_number) == 12:
                    if aadhaar_number in authorized_aadhaars:
                        user.document = file_path
                        user.aadhaar = aadhaar_number
                        user.document_verified = True
                        db.session.commit()
                        flash('Document verified successfully!', 'success')
                        return redirect(url_for('predict'))
                    else:
                        flash('Aadhaar number not authorized.', 'error')
                else:
                    flash('Invalid Aadhaar number format.', 'error')
            else:
                flash('Aadhaar number not detected.', 'error')
        except Exception as e:
            flash(f"Error processing document: {e}", 'error')
        return redirect(url_for('upload_document'))
    
    return render_template('upload_document.html')

# Location to email mapping (2 emails per location)
LOCATION_EMAILS = {
    'Adyar': ['nive21312.cs@rmkec.ac.in'],
    'Anna Nagar': ['nivethaniv13603@gmail'],
    'Guindy': ['nith21310.cs@rmkec.ac.in'],
    'Kodambakkam': ['nivethaniv13603@gmail'],
    'Mylapore': ['nive21312.cs@rmkec.ac.in'],
    'OMR': ['nivethaniv13603@gmail'],
    'Porur': ['nith21310.cs@rmkec.ac.in'],
    'T. Nagar': ['nivethaniv13603@gmail'],
    'Tambaram': ['nive21312.cs@rmkec.ac.in'],
    'Velachery': ['nivethaniv13603@gmail']
}

@app.route('/predict', methods=['GET', 'POST'])
def predict():
    if 'email' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        try:
            # Get form data
            input_data = {
                'Blood_Group': request.form['blood_group'].strip(),
                'Rh_Factor': request.form['rh_factor'].strip(),
                'Tissue_Compatibility': int(request.form['tissue_compat']),
                'Proximity_km': float(request.form['proximity']),
                'Urgency_Level': request.form['urgency'].strip(),
                'Resource_Condition': request.form['resource'].strip(),
                'Age': int(request.form['age']),
                'Organ_Type': request.form['organ_type'].strip(),
                'Donor_Health_Status': request.form['donor_status'].strip(),
                'Previous_Medical_Conditions': request.form['medical_conditions'].strip()
            }

            # Create DataFrame and predict
            model_input = pd.DataFrame([input_data])
            prediction = loaded_pipeline.predict(model_input)[0]

            # Get recipient emails for the predicted location
            recipient_emails = LOCATION_EMAILS.get(prediction, [])
            
            # Send emails
            if recipient_emails:
                subject = f"Organ Match Alert: {input_data['Organ_Type']} in {prediction}"
                body = f"""
                Organ Match Details:
                Dear Donor,
                A recipient has been matched with your profile kindy contact 9876543210 to get further
                details.
                - Location: {prediction}
                - Organ Type: {input_data['Organ_Type']}
                - Blood Group: {input_data['Blood_Group']}
                - Urgency Level: {input_data['Urgency_Level']}
                - Resource Condition: {input_data['Resource_Condition']}
                """
                
                for email in recipient_emails:
                    msg = Message(
                        subject=subject,
                        sender=app.config['MAIL_USERNAME'],
                        recipients=[email]
                    )
                    msg.body = body
                    mail.send(msg)
                
                flash(f"✅ Alert sent to {len(recipient_emails)} recipients for {prediction}.", 'success')
            else:
                flash(f"⚠️ No recipients found for location: {prediction}", 'warning')

            return render_template('result.html', prediction=prediction)
        
        except Exception as e:
            error_msg = f"❌ Prediction failed: {str(e)}"
            print(f"ERROR: {error_msg}")
            flash(error_msg, 'error')
            return redirect(url_for('predict'))
    
    return render_template('predict.html')
@app.route('/analytics')  # Define the missing route
def analytics():
    return render_template('dashboard.html')

if __name__ == '__main__':
    app.run(debug=True)