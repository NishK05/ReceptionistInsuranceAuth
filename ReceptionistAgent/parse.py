import openai
import json
import os
from datetime import datetime
import pytz
from dotenv import load_dotenv

# Load environment variables
load_dotenv('/Users/nishanthkankipati/Documents/Dreams/HiyaFinal/ReceptionistAgent/.env.local')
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

def parse_call_transcript(transcript: str):
    # Parse call transcript to get appointment details

    prompt = f"""
Analyze this dental appointment call transcript:

TRANSCRIPT: {transcript}

Return JSON:
{{
  "tool_payload": {{
    "patient_name": string | null,
    "start_time": string | null,
    "end_time": string | null,
    "visit_type": string | null,
    "date_of_birth": string | null,
    "ssn": string | null,
    "phone": string | null,
    "email": string | null,
    "reason": string | null,
    "doctor": string | null,
    "room": string | null,
    "notes": string | null,
    "insurance_provider": string | null,
    "insurance_id": string | null
  }},
  "missing_required_fields": ["patient_name", "start_time", "end_time", "visit_type" minus present ones],
  "summary": "Brief call recap",
  "confidence": "high|medium|low"
}}

Rules:
- Use null for unknown fields
- All times in PST
- visit_type: 3-4 words max
- Current date: Tuesday, September 23, 2025
"""

    try:
        response = openai.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "Extract structured data from call transcripts. Return valid JSON only."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=900,
            temperature=0.2
        )

        result_text = response.choices[0].message.content.strip()

        try:
            return json.loads(result_text)
        except json.JSONDecodeError:
            return {
                "tool_payload": {},
                "missing_required_fields": ["patient_name", "start_time", "end_time", "visit_type"],
                "summary": "Unable to parse transcript",
                "confidence": "low"
            }

    except Exception as e:
        return {
            "tool_payload": {},
            "missing_required_fields": ["patient_name", "start_time", "end_time", "visit_type"],
            "summary": f"Error: {str(e)}",
            "confidence": "low"
        }

def analyze_multiple_calls(transcripts: list):
    # Analyze multiple call transcripts
    results = []
    
    for call_data in transcripts:
        result = parse_call_transcript(call_data.get('transcript', ''))
        results.append(result)
    
    ready_count = 0
    missing_count = 0
    for result in results:
        if result.get('missing_required_fields'):
            missing_count += 1
        else:
            ready_count += 1
    
    return {
        "total_calls": len(results),
        "ready_for_booking": ready_count,
        "needs_follow_up": missing_count,
        "individual_results": results,
        "summary": f"Analyzed {len(results)} calls: {ready_count} ready for booking"
    }

