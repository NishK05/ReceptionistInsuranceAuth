import os
import json
import difflib
from datetime import datetime, timedelta
from flask import Flask, request, Response
from flask_cors import CORS
from twilio.twiml.voice_response import VoiceResponse, Gather
import openai
from parse import parse_call_transcript
import pytz
from dotenv import load_dotenv
import requests
# Try to import insurance provider dictionary from InsuranceBot
try:
    from InsuranceBot.insurancebot import INSURANCE_PROVIDER_PHONES as PROVIDER_PHONE_MAP  # type: ignore
except Exception:
    PROVIDER_PHONE_MAP = {}

# Load environment variables
load_dotenv('/Users/nishanthkankipati/Documents/Dreams/HiyaFinal/ReceptionistAgent/.env.local')

app = Flask(__name__)
CORS(app)

# Global variables for call management
CALL_CONTEXT = {}
CALL_TRANSCRIPTS = {}

# Twilio configuration
TWILIO_SID = os.getenv("TWILIO_SID")
TWILIO_TOKEN = os.getenv("TWILIO_TOKEN")
TWILIO_NUM = os.getenv("TWILIO_NUM")
openai.api_key = os.getenv("OPENAI_API_KEY")
PST = pytz.timezone('US/Pacific')

def convert_to_pst_iso(dt_string):
    # Convert datetime to PST ISO format
    try:
        if isinstance(dt_string, datetime):
            dt = dt_string
        else:
            dt = datetime.fromisoformat(dt_string.replace('Z', '+00:00'))
        pst_dt = dt.astimezone(PST)
        return pst_dt.isoformat()
    except Exception as e:
        return dt_string

def get_current_pst_time():
    # Get current time in PST
    return datetime.now(PST).isoformat()

def get_date_context():
    # Get current date context for AI
    now = datetime.now(PST)
    current_date = now.strftime("%B %d, %Y")
    current_day = now.strftime("%A")
    
    days_ahead = []
    for i in range(7):
        future_date = now + timedelta(days=i)
        day_name = future_date.strftime("%A")
        date_str = future_date.strftime("%B %d, %Y")
        days_ahead.append(f"- {day_name}, {date_str}")
    
    return f"Today is {current_date} ({current_day}). Use this as your reference point for scheduling:\n" + "\n".join(days_ahead)

def build_initial_context():
    # Build initial context with date information
    date_context = get_date_context()
    
    base_prompt = (
        "ROLE\n"
        "You are a professional dental appointment scheduler. Be concise, warm, and efficient. "
        "Ask one question at a time. If the caller interrupts, stop speaking immediately (barge-in). "
        "Say 'doctor' whenever you see 'dr' or 'dr.' in text.\n\n"
        f"CURRENT DATE CONTEXT\n{date_context}\n"
    )
    
    return [{"role": "system", "content": base_prompt}]

RECEPTIONIST_SYSTEM_PROMPT = (
    "You are a professional dental appointment scheduler. Be concise, warm, and efficient. "
    "Ask one question at a time. If the caller interrupts, stop speaking immediately (barge-in).\n\n"
    
    "REQUIRED INFORMATION TO COLLECT:\n"
    "1. Full name (first and last)\n"
    "2. Date of birth (normalize to YYYY-MM-DD format)\n"
    "3. Last 4 digits of Social Security number\n"
    "4. Reason for visit\n"
    "5. Insurance provider (ALWAYS ask for this and use check_insurance_provider tool)\n"
    "6. Preferred date/time for appointment\n\n"
    
    "TOOLS TO USE:\n"
    "- check_insurance_provider: Use immediately when caller provides insurance provider name\n"
    "- fetch_schedule: Get available appointment slots\n"
    "- create_patient_appointment: Book the appointment once all details are confirmed\n\n"
    
    "INSURANCE HANDLING:\n"
    "- If provider is unclear, suggest closest match: 'Did you mean [suggestion]?'\n"
    "- If not supported, say: 'We don't cover that insurance, but we can still schedule your appointment.'\n\n"
    
    "SCHEDULING:\n"
    "- Schedule shows BOOKED appointments (not available slots)\n"
    "- Available times are gaps between appointments\n"
    "- Present times in user-friendly format (e.g., '2:00 PM' not '14:00')\n\n"
    
    "EMERGENCY: If caller mentions bleeding, chest pain, or emergency, say 'Please hang up and call 911 immediately.'")

FUNCTION_DEFINITIONS = [
    {
        "name": "fetch_schedule",
        "description": (
            "Retrieve the current schedule showing BOOKED appointments. These are times that are NOT available. "
            "Use this to identify available time slots by looking for gaps between existing appointments. "
            "For example, if you see appointments at 9:00 AM and 11:00 AM, then 10:00 AM is available."
        ),
        "parameters": {
            "type": "object",
            "properties": {},
        },
    },
    {
        "name": "check_insurance_provider",
        "description": (
            "Check whether the named insurance provider is supported. Handles misspellings via fuzzy matching. "
            "Returns supported boolean, normalized_name, optional suggestion, and confidence score."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "insurance_provider": {"type": "string"}
            },
            "required": ["insurance_provider"],
        },
    },
    {
        "name": "create_patient_appointment",
        "description": "Create or update an appointment for the caller once all details are confirmed.",
        "parameters": {
            "type": "object",
            "properties": {
                "patient_name": {"type": "string"},
                "start_time": {"type": "string", "description": "ISO 8601 start time in PST"},
                "end_time": {"type": "string", "description": "ISO 8601 end time in PST"},
                "visit_type": {"type": "string"},
                "date_of_birth": {"type": "string", "description": "YYYY-MM-DD"},
                "phone": {"type": "string"},
                "email": {"type": "string"},
                "reason": {"type": "string"},
                "doctor": {"type": "string"},
                "room": {"type": "string"},
                "notes": {"type": "string"},
                "insurance_provider": {"type": "string"},
                "insurance_id": {"type": "string"},
                "ssn_last4": {"type": "string", "description": "Digits only"},
            },
            "required": ["patient_name", "start_time", "end_time", "visit_type"],
        },
    },
]

def fetch_schedule():
    # Get schedule data from frontend backend API
    try:
        response = requests.get("http://localhost:8001/appointments")
        if response.status_code == 200:
            appointments = response.json()
            
            schedule = []
            for apt in appointments[:10]:
                schedule.append({
                    "id": apt["id"],
                    "start_time": apt["startTime"],
                    "end_time": apt["endTime"],
                    "patient_name": apt["patientName"],
                    "doctor": apt.get("doctor", "Dr. Smith"),
                    "room": apt.get("room", "Room 101")
                })
            
            return {
                "success": True, 
                "data": {
                    "schedule": schedule,
                    "total_bookings": len(schedule),
                    "last_updated": datetime.now(PST).isoformat()
                }
            }
        else:
            return {"success": False, "error": f"HTTP {response.status_code}"}
    except Exception as exc:
        return {"success": False, "error": str(exc)}

def check_insurance_provider(insurance_provider: str):
    # Check provider support with fuzzy matching
    try:
        provider_input = (insurance_provider or "").strip()
        if not provider_input:
            return {
                "success": False,
                "supported": False,
                "error": "Empty provider name",
            }

        known_names = list(PROVIDER_PHONE_MAP.keys()) if isinstance(PROVIDER_PHONE_MAP, dict) else []
        # Exact match (case-insensitive)
        for name in known_names:
            if name.lower() == provider_input.lower():
                return {
                    "success": True,
                    "supported": True,
                    "normalized_name": name,
                    "confidence": 1.0,
                }

        # Fuzzy match for suggestion
        matches = difflib.get_close_matches(provider_input, known_names, n=1, cutoff=0.75)
        suggestion = matches[0] if matches else None
        confidence = 0.0
        if suggestion:
            # Rough confidence using SequenceMatcher
            confidence = difflib.SequenceMatcher(None, provider_input.lower(), suggestion.lower()).ratio()

        if suggestion and confidence >= 0.85:
            # Treat as supported with high confidence
            return {
                "success": True,
                "supported": True,
                "normalized_name": suggestion,
                "suggestion": suggestion,
                "confidence": confidence,
            }

        # Not supported; include suggestion if low confidence
        return {
            "success": True,
            "supported": False,
            "normalized_name": None,
            "suggestion": suggestion,
            "confidence": confidence,
            "message": "Provider not in supported list",
        }
    except Exception as exc:
        return {"success": False, "supported": False, "error": str(exc)}

def create_patient_appointment(data: dict):
    # Create appointment via frontend backend API
    try:
        appointment_data = dict(data)
        
        if appointment_data.get("ssn_last4") and not appointment_data.get("ssn"):
            appointment_data["ssn"] = f"***-**-{appointment_data['ssn_last4']}"
        appointment_data.pop("ssn_last4", None)

        if appointment_data.get("start_time"):
            appointment_data["start_time"] = convert_to_pst_iso(appointment_data["start_time"])
        if appointment_data.get("end_time"):
            appointment_data["end_time"] = convert_to_pst_iso(appointment_data["end_time"])

        response = requests.post("http://localhost:8001/patients", 
                               json=appointment_data,
                               headers={"Content-Type": "application/json"})
        
        if response.status_code == 201:
            return {"success": True, "data": response.json()["appointment"]}
        else:
            return {"success": False, "error": f"HTTP {response.status_code}: {response.text}"}
    except Exception as exc:
        return {"success": False, "error": str(exc)}

def run_receptionist_step(call_sid: str):
    # Generate agent's next turn with tool support
    context = CALL_CONTEXT.setdefault(call_sid, build_initial_context())

    for _ in range(6):
        response = openai.chat.completions.create(
            model="gpt-4o-mini",
            messages=context,
            temperature=0.4,
            max_tokens=220,
            functions=FUNCTION_DEFINITIONS,
            function_call="auto"
        )

        choice = response.choices[0].message
        function_call = getattr(choice, "function_call", None)
        content = choice.content or ""

        assistant_message = {"role": "assistant", "content": content}
        if function_call:
            assistant_message["function_call"] = {
                "name": function_call.name,
                "arguments": function_call.arguments,
            }

        context.append(assistant_message)

        if function_call:
            name = function_call.name
            try:
                arguments = json.loads(function_call.arguments or "{}")
            except json.JSONDecodeError:
                tool_result = {"success": False, "error": "Invalid JSON arguments"}
            else:
                if name == "fetch_schedule":
                    tool_result = fetch_schedule()
                elif name == "check_insurance_provider":
                    tool_result = check_insurance_provider(arguments.get("insurance_provider", ""))
                elif name == "create_patient_appointment":
                    if arguments.get("date_of_birth"):
                        dob = arguments["date_of_birth"]
                        try:
                            normalized = datetime.strptime(dob, "%B %d, %Y").strftime("%Y-%m-%d")
                            arguments["date_of_birth"] = normalized
                        except ValueError:
                            try:
                                normalized = datetime.strptime(dob, "%m/%d/%Y").strftime("%Y-%m-%d")
                                arguments["date_of_birth"] = normalized
                            except ValueError:
                                pass
                    tool_result = create_patient_appointment(arguments)
                else:
                    tool_result = {"success": False, "error": f"Unknown tool {name}"}

            context.append({
                "role": "function",
                "name": name,
                "content": json.dumps(tool_result),
            })
            continue

        bot_line = content.strip()
        if not bot_line:
            bot_line = "I'm sorry, I didn't catch that. Could you please repeat?"
        return bot_line

    return "I'm sorry, I'm running into a technical issue retrieving our schedule. Could we try again in a moment?"

@app.route("/tts", methods=["GET"])
def tts_endpoint():
    # Text to speech endpoint
    text = request.args.get("text","")
    if not text:
        return "Missing text", 400
    return f"<Response><Say voice='Polly.Joanna'>{text}</Say></Response>", 200, {'Content-Type': 'text/xml'}

@app.route("/gather", methods=["POST"])
def gather():
    # Handle conversation flow with caller
    try:
        call_sid = request.values.get("CallSid", "unknown")
        
        if call_sid not in CALL_CONTEXT:
            CALL_CONTEXT[call_sid] = build_initial_context()
        
        context = CALL_CONTEXT[call_sid]

        rep_text = request.values.get("SpeechResult","").strip()
        if rep_text:
            context.append({"role": "user", "content": rep_text})
            if call_sid not in CALL_TRANSCRIPTS:
                CALL_TRANSCRIPTS[call_sid] = []
            CALL_TRANSCRIPTS[call_sid].append(f"Agent: {rep_text}")

        bot_line = run_receptionist_step(call_sid)

        if call_sid not in CALL_TRANSCRIPTS:
            CALL_TRANSCRIPTS[call_sid] = []
        CALL_TRANSCRIPTS[call_sid].append(f"AI: {bot_line}")
    except Exception as e:
        bot_line = "I'm sorry, I didn't catch that. Could you please repeat?"

    vr = VoiceResponse()
    g = Gather(input="speech", action="/gather", speech_timeout="auto", barge_in=True)
    g.say(bot_line, voice="Polly.Joanna")
    vr.append(g)
    vr.redirect("/gather")
    return Response(str(vr), mimetype="text/xml")

@app.route("/get_call_result/<call_sid>", methods=["GET"])
def get_call_result(call_sid):
    # Get parsed results for a completed call
    try:
        if call_sid not in CALL_TRANSCRIPTS:
            return {"status": "error", "message": "Call transcript not found"}, 404
        
        transcript_lines = CALL_TRANSCRIPTS[call_sid]
        full_transcript = "\n".join(transcript_lines)
        parse_result = parse_call_transcript(full_transcript)
        
        return {
            "call_sid": call_sid,
            "status": "success",
            "parsing_result": parse_result,
            "transcript": full_transcript
        }, 200
        
    except Exception as e:
        return {"status": "error", "message": str(e)}, 400


@app.route("/inbound", methods=["POST"])
def handle_inbound():
    # Handle incoming calls to Twilio number
    call_sid = request.values.get("CallSid")
    from_number = request.values.get("From")
    to_number = request.values.get("To")
    
    CALL_CONTEXT[call_sid] = build_initial_context()
    CALL_CONTEXT[call_sid].append({
        "role": "system", 
        "content": f"This is an inbound call from {from_number}. The caller is a patient calling to schedule an appointment."
    })
    
    CALL_TRANSCRIPTS[call_sid] = []
    
    vr = VoiceResponse()
    g = Gather(input="speech", action="/gather", speech_timeout="auto", barge_in=True)
    g.say("Hello, thank you for calling our dental office. How can I help you today?", voice="Polly.Joanna")
    vr.append(g)
    return Response(str(vr), mimetype="text/xml")

if __name__ == "__main__":
    app.run(port=7001)