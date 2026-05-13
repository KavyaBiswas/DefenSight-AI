from flask import Flask, jsonify, request, send_file
from flask_cors import CORS
from reportlab.pdfgen import canvas

import pandas as pd
import numpy as np
import joblib
import random
import time
import os

app = Flask(__name__)
CORS(app)

# Load ML model
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

model_path = os.path.join(BASE_DIR, 'model.pkl')
scaler_path = os.path.join(BASE_DIR, 'scaler.pkl')

model = joblib.load(model_path)
scaler = joblib.load(scaler_path)

threat_count = 0

# Home route
@app.route('/')
def home():
    return jsonify({
        "message": "DefenSight AI Backend Running"
    })

# Prediction route
@app.route('/predict')
def predict():

    global threat_count

    sample = np.random.rand(1, 41)

    sample_scaled = scaler.transform(sample)

    prediction = model.predict(sample_scaled)

    result = 'NORMAL'

    if prediction[0] == -1:
        result = 'ANOMALY'
        threat_count += 1

    return jsonify({
        'status': result,
        'threat_count': threat_count,
        'timestamp': time.strftime('%H:%M:%S')
    })

# File upload route
@app.route('/upload', methods=['POST'])
def upload_file():

    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded"})

    file = request.files['file']

    df = pd.read_csv(file)

    rows = len(df)

    return jsonify({
        "message": "File uploaded successfully",
        "rows": rows
    })

# PDF report route
@app.route('/generate-report')

def generate_report():

    pdf_path = os.path.join(BASE_DIR, 'threat_report.pdf')

    # Create PDF
    c = canvas.Canvas(pdf_path)

    c.setFont("Helvetica-Bold", 20)
    c.drawString(180, 800, "DEFENSIGHT AI REPORT")

    c.setFont("Helvetica", 14)
    c.drawString(100, 750, "Threat Detection Report")

    c.drawString(100, 720, "System Status: ACTIVE")

    c.drawString(100, 690, "Generated Successfully")

    c.save()

    return send_file(pdf_path, as_attachment=True)

# Run Flask app
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
