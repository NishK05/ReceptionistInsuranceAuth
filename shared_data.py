#!/usr/bin/env python3
"""
Shared Data Store for Dental Appointment System
This file contains all appointment data and can be accessed by both the receptionist agent and frontend.
"""

import json
from datetime import datetime, timedelta
from typing import List, Dict, Any

# Global appointments list
appointments = []

def create_appointment_date(days_from_now: int, hour: int, minute: int = 0) -> str:
    """Create appointment date in the current timezone."""
    # Get current date and time
    now = datetime.now()
    
    # Calculate target date
    target_date = now + timedelta(days=days_from_now)
    
    # Set the time
    target_date = target_date.replace(hour=hour, minute=minute, second=0, microsecond=0)
    
    return target_date.isoformat()

def get_day_of_week_offset(day_name: str) -> int:
    """Convert day name to days from today (Monday = 0)."""
    day_mapping = {
        'monday': 0, 'tuesday': 1, 'wednesday': 2, 'thursday': 3,
        'friday': 4, 'saturday': 5, 'sunday': 6
    }
    
    # Get current day of week (Monday = 0)
    current_day = datetime.now().weekday()
    target_day = day_mapping.get(day_name.lower(), 0)
    
    # Calculate days to add
    days_to_add = (target_day - current_day) % 7
    if days_to_add == 0 and datetime.now().hour >= 17:  # If it's past 5 PM, schedule for next week
        days_to_add = 7
    
    return days_to_add

def initialize_appointments():
    """Initialize the appointments with sample data."""
    global appointments
    
    appointments = [
        {
            "id": "1",
            "startTime": create_appointment_date(1, 9, 0),  # Tomorrow at 9:00 AM
            "endTime": create_appointment_date(1, 10, 0),   # Tomorrow at 10:00 AM
            "patientName": "John Doe",
            "patientDob": "1985-03-15",
            "patientSsn": "123-45-6789",
            "insuranceId": "BC123456789",
            "visitType": "Annual Checkup",
            "reason": "Annual physical examination",
            "status": "CONFIRMED",
            "insuranceStatus": "VERIFIED",
            "isDemo": False,
            "transcripts": [],
            "patientPhone": "+1-555-0123",
            "patientEmail": "john.doe@email.com",
            "insuranceProvider": "Blue Cross Blue Shield",
            "notes": "Annual physical examination",
            "doctor": "Dr. Smith",
            "room": "Room 101"
        },
        {
            "id": "2",
            "startTime": create_appointment_date(2, 10, 30),  # Day after tomorrow at 10:30 AM
            "endTime": create_appointment_date(2, 11, 0),     # Day after tomorrow at 11:00 AM
            "patientName": "Jane Smith",
            "patientDob": "1990-07-22",
            "patientSsn": "234-56-7890",
            "insuranceId": "AE987654321",
            "visitType": "Follow-up",
            "reason": "Follow-up for blood pressure medication",
            "status": "CONFIRMED",
            "insuranceStatus": "PENDING",
            "isDemo": False,
            "transcripts": [],
            "patientPhone": "+1-555-0456",
            "patientEmail": "jane.smith@email.com",
            "insuranceProvider": "Aetna",
            "notes": "Follow-up for blood pressure medication",
            "doctor": "Dr. Johnson",
            "room": "Room 102"
        },
        {
            "id": "3",
            "startTime": create_appointment_date(3, 14, 0),   # 3 days from now at 2:00 PM
            "endTime": create_appointment_date(3, 14, 45),   # 3 days from now at 2:45 PM
            "patientName": "Bob Wilson",
            "patientDob": "1978-11-08",
            "patientSsn": "345-67-8901",
            "insuranceId": "CI456789123",
            "visitType": "Consultation",
            "reason": "Initial consultation for knee pain",
            "status": "CONFIRMED",
            "insuranceStatus": "VERIFIED",
            "isDemo": False,
            "transcripts": [],
            "patientPhone": "+1-555-0789",
            "patientEmail": "bob.wilson@email.com",
            "insuranceProvider": "Cigna",
            "notes": "Initial consultation for knee pain",
            "doctor": "Dr. Williams",
            "room": "Room 103"
        },
        {
            "id": "4",
            "startTime": create_appointment_date(4, 11, 15),  # 4 days from now at 11:15 AM
            "endTime": create_appointment_date(4, 12, 0),     # 4 days from now at 12:00 PM
            "patientName": "Alice Johnson",
            "patientDob": "1992-05-12",
            "patientSsn": "456-78-9012",
            "insuranceId": "UH789123456",
            "visitType": "Vaccination",
            "reason": "Annual flu vaccination",
            "status": "CONFIRMED",
            "insuranceStatus": "VERIFIED",
            "isDemo": False,
            "transcripts": [],
            "patientPhone": "+1-555-0321",
            "patientEmail": "alice.johnson@email.com",
            "insuranceProvider": "UnitedHealth",
            "notes": "Annual flu vaccination",
            "doctor": "Dr. Brown",
            "room": "Room 104"
        },
        {
            "id": "5",
            "startTime": create_appointment_date(5, 15, 30),  # 5 days from now at 3:30 PM
            "endTime": create_appointment_date(5, 16, 15),   # 5 days from now at 4:15 PM
            "patientName": "Charlie Brown",
            "patientDob": "1983-09-25",
            "patientSsn": "567-89-0123",
            "insuranceId": "MC012345678",
            "visitType": "Emergency Follow-up",
            "reason": "Follow-up from emergency room visit",
            "status": "CONFIRMED",
            "insuranceStatus": "PENDING",
            "isDemo": False,
            "transcripts": [],
            "patientPhone": "+1-555-0654",
            "patientEmail": "charlie.brown@email.com",
            "insuranceProvider": "Medicare",
            "notes": "Follow-up from emergency room visit",
            "doctor": "Dr. Davis",
            "room": "Room 105"
        },
        {
            "id": "6",
            "startTime": create_appointment_date(6, 9, 0),    # 6 days from now at 9:00 AM
            "endTime": create_appointment_date(6, 9, 50),      # 6 days from now at 9:50 AM
            "patientName": "Samantha Carter",
            "patientDob": "1987-04-18",
            "patientSsn": "678-90-1234",
            "insuranceId": "DD246810121",
            "visitType": "Routine Cleaning",
            "reason": "Six-month routine cleaning",
            "status": "CONFIRMED",
            "insuranceStatus": "VERIFIED",
            "isDemo": False,
            "transcripts": [],
            "patientPhone": "+1-555-0987",
            "patientEmail": "samantha.carter@email.com",
            "insuranceProvider": "Delta Dental",
            "notes": "Six-month routine cleaning",
            "doctor": "Dr. Smith",
            "room": "Room 106"
        },
        {
            "id": "7",
            "startTime": create_appointment_date(7, 11, 0),   # 7 days from now at 11:00 AM
            "endTime": create_appointment_date(7, 12, 0),     # 7 days from now at 12:00 PM
            "patientName": "Marcus Lee",
            "patientDob": "1991-12-02",
            "patientSsn": "789-01-2345",
            "insuranceId": "AE135791357",
            "visitType": "Crown Placement",
            "reason": "Permanent crown placement",
            "status": "CONFIRMED",
            "insuranceStatus": "PENDING",
            "isDemo": False,
            "transcripts": [],
            "patientPhone": "+1-555-1234",
            "patientEmail": "marcus.lee@email.com",
            "insuranceProvider": "Aetna",
            "notes": "Permanent crown placement",
            "doctor": "Dr. Johnson",
            "room": "Room 107"
        },
        {
            "id": "8",
            "startTime": create_appointment_date(8, 13, 30),  # 8 days from now at 1:30 PM
            "endTime": create_appointment_date(8, 14, 30),    # 8 days from now at 2:30 PM
            "patientName": "Leah Thompson",
            "patientDob": "1989-08-11",
            "patientSsn": "890-12-3456",
            "insuranceId": "CI975318642",
            "visitType": "Orthodontic Consultation",
            "reason": "Invisalign consultation and imaging",
            "status": "CONFIRMED",
            "insuranceStatus": "VERIFIED",
            "isDemo": False,
            "transcripts": [],
            "patientPhone": "+1-555-5678",
            "patientEmail": "leah.thompson@email.com",
            "insuranceProvider": "Cigna",
            "notes": "Invisalign consultation and imaging",
            "doctor": "Dr. Williams",
            "room": "Room 108"
        },
        {
            "id": "9",
            "startTime": create_appointment_date(1, 12, 30),  # Tomorrow at 12:30 PM
            "endTime": create_appointment_date(1, 13, 0),     # Tomorrow at 1:00 PM
            "patientName": "Nishanth Kankipati",
            "patientDob": "1995-03-15",
            "patientSsn": "901-23-4567",
            "insuranceId": "UN123456789",
            "visitType": "Extraction",
            "reason": "Molar Extraction",
            "status": "CONFIRMED",
            "insuranceStatus": "PENDING",
            "isDemo": False,
            "transcripts": [],
            "patientPhone": "+1-555-9999",
            "patientEmail": "nishanth.kankipati@email.com",
            "insuranceProvider": "UnitedHealth",
            "notes": "Molar Extraction",
            "doctor": "Dr. Smith",
            "room": "Room 109"
        },
        {
            "id": "10",
            "startTime": "2025-09-23T16:00:00",
            "endTime": "2025-09-23T17:00:00",
            "patientName": "John Smith",
            "patientDob": "1985-06-15",
            "patientSsn": "123-45-6789",
            "insuranceId": "1234",
            "visitType": "General Checkup",
            "reason": "New patient appointment",
            "status": "CONFIRMED",
            "insuranceStatus": "PENDING",
            "isDemo": False,
            "transcripts": [],
            "patientPhone": "+1-555-0123",
            "patientEmail": "john.smith@email.com",
            "insuranceProvider": "Primera Healthcare",
            "notes": "New patient appointment",
            "doctor": "Dr. Smith",
            "room": "Room 101"
        }
    ]

def get_all_appointments() -> List[Dict[str, Any]]:
    """Get all appointments."""
    return appointments

def get_schedule() -> Dict[str, Any]:
    """Get schedule data for the voice agent."""
    schedule = []
    for apt in appointments:
        schedule.append({
            "id": apt["id"],
            "start_time": apt["startTime"],
            "end_time": apt["endTime"],
            "patient_name": apt["patientName"],
            "doctor": apt["doctor"],
            "room": apt["room"]
        })
    
    return {
        "total_bookings": len(schedule),
        "last_updated": datetime.now().isoformat(),
        "schedule": schedule
    }

def add_appointment(appointment_data: Dict[str, Any]) -> Dict[str, Any]:
    """Add a new appointment."""
    new_id = str(len(appointments) + 1)
    
    # Create new appointment with defaults
    new_appointment = {
        "id": new_id,
        "patientName": appointment_data.get("patient_name", "Unknown Patient"),
        "startTime": appointment_data.get("start_time", ""),
        "endTime": appointment_data.get("end_time", ""),
        "visitType": appointment_data.get("visit_type", "General"),
        "patientDob": appointment_data.get("date_of_birth", "1900-01-01"),
        "patientSsn": appointment_data.get("ssn", "000-00-0000"),
        "patientPhone": appointment_data.get("phone", "+1-555-0000"),
        "patientEmail": appointment_data.get("email", "patient@email.com"),
        "reason": appointment_data.get("reason", appointment_data.get("visit_type", "General")),
        "doctor": appointment_data.get("doctor", "Dr. Smith"),
        "room": appointment_data.get("room", "Room 101"),
        "notes": appointment_data.get("notes", ""),
        "insuranceProvider": appointment_data.get("insurance_provider", "Unknown"),
        "insuranceId": appointment_data.get("insurance_id", "N/A"),
        "insuranceStatus": "PENDING",
        "status": "CONFIRMED",
        "isDemo": False,
        "transcripts": []
    }
    
    appointments.append(new_appointment)
    return new_appointment

def update_appointment(appointment_id: str, updates: Dict[str, Any]) -> bool:
    """Update an existing appointment."""
    for i, apt in enumerate(appointments):
        if apt["id"] == appointment_id:
            appointments[i].update(updates)
            return True
    return False

def delete_appointment(appointment_id: str) -> bool:
    """Delete an appointment."""
    global appointments
    original_length = len(appointments)
    appointments = [apt for apt in appointments if apt["id"] != appointment_id]
    return len(appointments) < original_length

# Initialize appointments when module is imported
initialize_appointments()
