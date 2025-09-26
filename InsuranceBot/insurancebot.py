
import os
from flask import Flask, request, Response
from flask_cors import CORS
from twilio.rest import Client
from twilio.twiml.voice_response import VoiceResponse, Gather
import openai
import requests
from parse import parse_call_transcript
from dotenv import load_dotenv

# Load environment variables
load_dotenv('/Users/nishanthkankipati/Documents/Dreams/HiyaFinal/InsuranceBot/.env.local')
INSURANCE_PROVIDER_PHONES = {
    "Primera Healthcare": os.getenv("PRIMERA_HEALTHCARE_PHONE", "+15167803526"),
    # Add more providers as needed
    # "Blue Cross Blue Shield": "+1234567890",
    # "Aetna": "+1234567891",
}

app = Flask(__name__)
CORS(app)

# Global variables for call management
CALL_CONTEXT = {}
CALL_TRANSCRIPTS = {}
# Track call completion and cached results
CALL_COMPLETED = {}
CALL_RESULTS = {}

# Twilio configuration
TWILIO_SID = os.getenv("TWILIO_SID")
TWILIO_TOKEN = os.getenv("TWILIO_TOKEN")
TWILIO_NUM = os.getenv("TWILIO_NUM")
PAYER_NUM = os.getenv("PAYER_NUM")
client = Client(TWILIO_SID, TWILIO_TOKEN)
openai.api_key = os.getenv("OPENAI_API_KEY")
LOCAL_URL = os.getenv("LOCAL_URL")

# Insurance provider phone number mapping

@app.route("/wait_for_voice", methods=["POST"])
def wait_for_voice():
    # Wait for insurance agent to speak
    vr = VoiceResponse()
    g = Gather(input="speech", action="/gather", method="POST", timeout=240, speech_timeout="auto")
    vr.append(g)
    vr.say("No response detected. Goodbye.", voice="Polly.Joanna")
    vr.hangup()
    return Response(str(vr), mimetype="text/xml")


@app.route("/place_call", methods=["POST"])
def place_call():
    # Start a call with patient information
    try:
        data = request.get_json()
        if not data:
            return {"status": "error", "message": "Invalid JSON data"}, 400
        
        # Extract patient information
        appointment_id = data.get("appointment_id")
        patient_name = data.get("patient_name")
        patient_ssn_last4 = data.get("patient_ssn_last4")
        reason_for_procedure = data.get("reason_for_procedure")
        insurance_provider = data.get("insurance_provider")
        phone_number = data.get("phone_number")
        
        if not all([patient_name, patient_ssn_last4, reason_for_procedure]):
            return {"status": "error", "message": "Missing required fields: patient_name, patient_ssn_last4, reason_for_procedure"}, 400
        
        # Determine phone number based on insurance provider
        if not phone_number:
            if insurance_provider and insurance_provider in INSURANCE_PROVIDER_PHONES:
                phone_number = INSURANCE_PROVIDER_PHONES[insurance_provider]
            else:
                phone_number = PAYER_NUM  # Default from .env
        
        # Clean phone number format
        phone_number = phone_number.replace("-", "").replace(" ", "").replace("(", "").replace(")", "")
        if not phone_number.startswith("+"):
            phone_number = "+" + phone_number
        
        # Create AI context for this specific patient
        custom_context = [
            {"role": "system", "content": 
            f"You are calling an insurance company to check coverage for {reason_for_procedure}. "
            f"Patient name is {patient_name}, SSN last 4 digits are {patient_ssn_last4}. "
            f"Keep responses short and professional."
            },
            {"role": "system", "content": f"APPOINTMENT_ID={appointment_id or ''}"}
            ]
        
        # Make a phone call
        call = client.calls.create(
            to=phone_number,
            from_=TWILIO_NUM,
            url=LOCAL_URL + "/wait_for_voice",
            status_callback=LOCAL_URL + "/status",
            status_callback_event=["completed"],
            status_callback_method="POST"
        )
        
        # Create transcipt 
        CALL_CONTEXT[call.sid] = custom_context
        CALL_TRANSCRIPTS[call.sid] = []
        
        return {
            "call_sid": call.sid,
            "status": "success",
            "message": f"Call initiated for patient {patient_name}",
            "phone_number": phone_number,
            "parse_url": f"{LOCAL_URL}/get_call_result/{call.sid}"
        }, 201
        
    except Exception as e:
        return {"status": "error", "message": str(e)}, 400

@app.route("/get_call_result/<call_sid>", methods=["GET"])
def get_call_result(call_sid):
    """
    Pollable endpoint: always parse whatever transcript we have so far
    and return a structured result. Also best-effort PATCH the backend
    when we see a definitive yes/no to keep the calendar in sync.
    """
    if call_sid not in CALL_TRANSCRIPTS:
        return {"status": "in_progress", "message": "Waiting for first turn"}, 200
    if call_sid not in CALL_CONTEXT:
        return {"status": "in_progress", "message": "Waiting for context"}, 200

    transcript_lines = CALL_TRANSCRIPTS[call_sid]
    full_transcript = "\n".join(transcript_lines)
    context = CALL_CONTEXT[call_sid]
    system_content = context[0].get("content", "")

    # Extract patient name
    if "patient name is" in system_content:
        start = system_content.find("patient name is") + len("patient name is")
        end = system_content.find(", SSN", start)
        patient_name = system_content[start:end].strip() if end > start else "Unknown"
    else:
        patient_name = "Unknown"

    # Extract reason for procedure
    if "coverage for" in system_content:
        start = system_content.find("coverage for") + len("coverage for")
        end = system_content.find(". Patient", start)
        reason_for_procedure = system_content[start:end].strip() if end > start else "Unknown"
    else:
        reason_for_procedure = "Unknown"

    parse_result = parse_call_transcript(full_transcript, patient_name, reason_for_procedure)

    # If we have a definitive yes/no, push to backend immediately (best-effort)
    try:
        status_str = str(parse_result.get("status", "")).lower()
        if status_str in ("yes", "no") and patient_name != "Unknown":
            final_status = "VERIFIED" if status_str == "yes" else "NOT_COVERED"
            note = parse_result.get("summary") or "Insurance verification completed"
            # Try to read appointment id from context first
            app_id = None
            for m in context:
                if m.get("role") == "system" and "APPOINTMENT_ID=" in m.get("content", ""):
                    app_id = m["content"].split("APPOINTMENT_ID=")[-1].strip()
                    if app_id == "None":
                        app_id = None
                    break
            if app_id:
                requests.patch(
                    f"http://localhost:8001/appointments/{app_id}",
                    json={
                        "insuranceStatus": final_status,
                        "insuranceNote": note,
                        "insuranceTranscript": full_transcript,
                        "insuranceCallSid": call_sid,
                    },
                    headers={"Content-Type": "application/json"},
                    timeout=5,
                )
            else:
                # Fallback by name
                r = requests.get("http://localhost:8001/appointments", timeout=5)
                if r.ok:
                    appts = r.json()
                    target = next((a for a in appts if a.get("patientName", "").lower() == patient_name.lower()), None)
                    if target:
                        requests.patch(
                            f"http://localhost:8001/appointments/{target['id']}",
                            json={
                                "insuranceStatus": final_status,
                                "insuranceNote": note,
                                "insuranceTranscript": full_transcript,
                                "insuranceCallSid": call_sid,
                            },
                            headers={"Content-Type": "application/json"},
                            timeout=5,
                        )
    except Exception:
        pass

    payload = {
        "call_sid": call_sid,
        "status": "success",
        "parsing_result": parse_result,
        "transcript": full_transcript,
    }
    CALL_RESULTS[call_sid] = payload
    return payload, 200


@app.route("/status", methods=["POST"])
def status_callback():
    # Twilio status callback on call completion
    call_sid = request.values.get("CallSid")
    call_status = request.values.get("CallStatus")
    CALL_COMPLETED[call_sid] = (call_status == "completed")

    if not CALL_COMPLETED[call_sid]:
        return ("", 204)

    try:
        # Ensure required context exists
        if call_sid not in CALL_TRANSCRIPTS or call_sid not in CALL_CONTEXT:
            return ("", 204)

        transcript_lines = CALL_TRANSCRIPTS[call_sid]
        full_transcript = "\n".join(transcript_lines)
        context = CALL_CONTEXT[call_sid]
        system_content = context[0].get("content", "")

        # Extract patient info
        if "patient name is" in system_content:
            start = system_content.find("patient name is") + len("patient name is")
            end = system_content.find(", SSN", start)
            patient_name = system_content[start:end].strip() if end > start else "Unknown"
        else:
            patient_name = "Unknown"

        if "coverage for" in system_content:
            start = system_content.find("coverage for") + len("coverage for")
            end = system_content.find(". Patient", start)
            reason_for_procedure = system_content[start:end].strip() if end > start else "Unknown"
        else:
            reason_for_procedure = "Unknown"

        parse_result = parse_call_transcript(full_transcript, patient_name, reason_for_procedure)

        final_status = "UNCERTAIN"
        if str(parse_result.get("status")).lower() == "yes":
            final_status = "VERIFIED"
        elif str(parse_result.get("status")).lower() == "no":
            final_status = "NOT_COVERED"
        note = parse_result.get("summary") or "Insurance verification completed"

        # Push update to backend (best-effort)
        try:
            r = requests.get("http://localhost:8001/appointments", timeout=5)
            if r.ok:
                appts = r.json()
                target = next((a for a in appts if a.get("patientName", "").lower() == patient_name.lower()), None)
                if target:
                    requests.patch(
                        f"http://localhost:8001/appointments/{target['id']}",
                        json={
                            "insuranceStatus": final_status,
                            "insuranceNote": note,
                            "insuranceTranscript": full_transcript,
                            "insuranceCallSid": call_sid,
                        },
                        headers={"Content-Type": "application/json"},
                        timeout=5,
                    )
        except Exception:
            pass

        # Cache result for get_call_result consumers
        CALL_RESULTS[call_sid] = {
            "call_sid": call_sid,
            "status": "success",
            "parsing_result": parse_result,
            "transcript": full_transcript,
        }
    except Exception:
        pass

    return ("", 204)

@app.route("/gather", methods=["POST"])
def gather():
    # Handle conversation flow with insurance agent
    try:
        call_sid = request.values.get("CallSid", "unknown")
        
        # Ensure we have context for this call
        if call_sid not in CALL_CONTEXT:
            return {"status": "error", "message": "Call context not found"}, 400
        
        context = CALL_CONTEXT[call_sid]

        # Capture what the agent said
        rep_text = request.values.get("SpeechResult", "").strip()
        if rep_text:
            context.append({"role": "user", "content": rep_text})
            CALL_TRANSCRIPTS[call_sid].append(f"Agent: {rep_text}")

        # Get AI response
        resp = openai.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=context,
            temperature=0.7,
            max_tokens=50
        )
        bot_line = resp.choices[0].message.content.strip()
        context.append({"role": "assistant", "content": bot_line})
        CALL_TRANSCRIPTS[call_sid].append(f"AI: {bot_line}")
        
    except Exception as e:
        bot_line = "I'm sorry, I didn't catch that. Could you please repeat?"

    # Build response to continue conversation
    vr = VoiceResponse()
    g = Gather(input="speech", action="/gather", speech_timeout="auto", barge_in=True)
    g.say(bot_line, voice="Polly.Joanna")
    vr.append(g)
    vr.redirect("/gather")
    return Response(str(vr), mimetype="text/xml")


if __name__ == "__main__":
    app.run(port=5001)
