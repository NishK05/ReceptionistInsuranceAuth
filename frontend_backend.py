#!/usr/bin/env python3
"""
Simple Python Backend for Frontend
Provides REST API endpoints for the frontend to access shared data.
"""

from flask import Flask, jsonify, request
from flask_cors import CORS
import sys
sys.path.append('/Users/nishanthkankipati/Documents/Dreams/HiyaFinal')
from shared_data import get_all_appointments, get_schedule, add_appointment, update_appointment, delete_appointment

app = Flask(__name__)
CORS(app)

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint."""
    return jsonify({"status": "OK", "message": "Backend server is running"})

@app.route('/appointments', methods=['GET'])
def get_appointments():
    """Get all appointments."""
    appointments = get_all_appointments()
    return jsonify(appointments)

@app.route('/appointments/<appointment_id>', methods=['GET'])
def get_appointment(appointment_id):
    """Get a specific appointment."""
    appointments = get_all_appointments()
    appointment = next((apt for apt in appointments if apt['id'] == appointment_id), None)
    if not appointment:
        return jsonify({"error": "Appointment not found"}), 404
    return jsonify(appointment)

@app.route('/appointments/<appointment_id>', methods=['PATCH'])
def update_appointment_endpoint(appointment_id):
    """Update an appointment."""
    data = request.get_json()
    success = update_appointment(appointment_id, data)
    if success:
        return jsonify({"success": True, "message": "Appointment updated"})
    else:
        return jsonify({"error": "Appointment not found"}), 404

@app.route('/appointments/<appointment_id>', methods=['DELETE'])
def delete_appointment_endpoint(appointment_id):
    """Delete an appointment."""
    success = delete_appointment(appointment_id)
    if success:
        return jsonify({"success": True, "message": "Appointment deleted"})
    else:
        return jsonify({"error": "Appointment not found"}), 404


@app.route('/patients', methods=['POST'])
def create_patient():
    """Create a new patient appointment."""
    data = request.get_json()
    
    # Validate required fields
    required_fields = ['patient_name', 'start_time', 'end_time', 'visit_type']
    missing_fields = [field for field in required_fields if not data.get(field)]
    
    if missing_fields:
        return jsonify({
            "error": "Missing required fields",
            "missing_fields": missing_fields
        }), 400
    
    try:
        new_appointment = add_appointment(data)
        return jsonify({
            "success": True,
            "message": "Patient appointment created successfully",
            "appointment": new_appointment
        }), 201
    except Exception as e:
        return jsonify({
            "error": "Failed to create appointment",
            "details": str(e)
        }), 500

@app.route('/schedule', methods=['GET'])
def get_schedule_endpoint():
    """Get schedule data."""
    schedule = get_schedule()
    return jsonify(schedule)

if __name__ == '__main__':
    print("🚀 Starting Python backend server on port 8001...")
    app.run(port=8001, debug=True)
