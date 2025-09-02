# Voice-Based 2FA Authentication System (No ML)

## Features
- User ID + PIN + Voice = Two-Factor Authentication
- No machine learning — uses MFCC + DTW
- AES encryption for voice feature storage

## Setup

1. Installation:
- pip install -r requirements.txt

- https://www.gyan.dev/ffmpeg/builds/ --> install the full version, Unzip it and add the bin folder to the Eviroment user variables


2. Run the app:
python app.py


3. Visit:
- `/enroll` to enroll users
- `/login` to authenticate

## File Structure

- `app.py`: Flask app
- `utils.py`: Audio + encryption functions
- `templates/`: HTML pages
- `static/`: JavaScript for audio recording
- `uploads/`: Temporary audio file storage
- `users.db`: Encrypted user data

## Optimization:
Tune the distance on the 73rd line of app.py to get more accurate results.--> Currently set to 5000