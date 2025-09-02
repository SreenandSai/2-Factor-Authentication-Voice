from flask import Flask, request, render_template, redirect, url_for, flash
import os, json

import numpy as np
from utils import extract_mfcc, dtw_distance, encrypt_data, decrypt_data
import soundfile as sf

app = Flask(__name__)
app.secret_key = 'supersecret'
DB_FILE = 'users.db'
os.makedirs('uploads', exist_ok=True)

# Load DB
def load_db():
    if os.path.exists(DB_FILE):
        with open(DB_FILE, 'r') as f:
            return json.load(f)
    return {}

def save_db(db):
    with open(DB_FILE, 'w') as f:
        json.dump(db, f)

@app.route('/')
def home():
    return redirect('/login')

@app.route('/enroll', methods=['GET', 'POST'])
def enroll():
    if request.method == 'POST':
        uid = request.form['uid']
        pin = request.form['pin']
        audio = request.files['audio']
        path = f"uploads/{uid}_enroll.wav"
        audio.save(path)

        mfcc = extract_mfcc(path).tolist()
        db = load_db()
        db[uid] = {
            'pin': encrypt_data(pin, uid),
            'mfcc': encrypt_data(json.dumps(mfcc), uid)
        }
        save_db(db)
        print("Enrollment successful", "success")
        return redirect('/login')
    return render_template('enroll.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        uid = request.form['uid']
        pin = request.form['pin']
        audio = request.files['audio']
        path = f"uploads/{uid}_auth.wav"
        audio.save(path)

        db = load_db()
        if uid not in db:
            print("User not found", "danger")
            return redirect('/login')

        try:
            stored_pin = decrypt_data(db[uid]['pin'], uid)
            if pin != stored_pin:
                print("Invalid PIN", "danger")
                return redirect('/login')

            mfcc_enroll = json.loads(decrypt_data(db[uid]['mfcc'], uid))
            mfcc_auth = extract_mfcc(path)

            distance = dtw_distance(np.array(mfcc_enroll), mfcc_auth)

            if distance < 5000:  # threshold (tune it)
                print("Login successful", "success")
            else:
                print("Voice mismatch", "danger")
        except Exception as e:
            print("Authentication failed", "danger")

        return redirect('/login')

    return render_template('login.html')

if __name__ == '__main__':
    app.run(debug=True)