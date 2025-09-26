import openai
import json
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv('/Users/nishanthkankipati/Documents/Dreams/HiyaFinal/InsuranceBot/.env.local')
openai.api_key = os.getenv("OPENAI_API_KEY")

def parse_call_transcript(transcript: str, patient_name: str, reason_for_procedure: str):
    # Parse call transcript to get insurance coverage info
    
    prompt = f"""
Analyze this insurance call transcript:

PATIENT: {patient_name}
REASON: {reason_for_procedure}
TRANSCRIPT: {transcript}

Return JSON with:
{{
    "status": "yes|no|maybe",
    "summary": "What happened in the call",
    "coverage_details": {{
        "is_covered": true/false/null,
        "coverage_percentage": "percentage or null",
        "prior_authorization_required": true/false/null,
        "copay_amount": "amount or null",
        "deductible_applies": true/false/null
    }},
    "deductible_info": {{
        "annual_deductible": "amount or null",
        "remaining_deductible": "amount or null",
        "deductible_met": true/false/null
    }},
    "next_steps": "Any follow-up needed"
}}

Status: yes=got clear info, no=not covered, maybe=unclear
"""

    try:
        response = openai.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "You are an insurance analyst. Return valid JSON only."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=1000,
            temperature=0.1
        )
        
        result_text = response.choices[0].message.content.strip()
        
        try:
            return json.loads(result_text)
        except json.JSONDecodeError:
            return {
                "status": "maybe",
                "summary": "Unable to parse transcript",
                "coverage_details": {},
                "deductible_info": {},
                "next_steps": "Manual review required"
            }
        
    except Exception as e:
        return {
            "status": "maybe",
            "summary": f"Error: {str(e)}",
            "coverage_details": {},
            "deductible_info": {},
            "next_steps": "Technical error"
        }

def analyze_multiple_calls(transcripts: list):
    # Analyze multiple call transcripts
    results = []
    
    for call_data in transcripts:
        result = parse_call_transcript(
            call_data.get('transcript', ''),
            call_data.get('patient_name', ''),
            call_data.get('reason_for_procedure', '')
        )
        results.append(result)
    
    status_counts = {"yes": 0, "no": 0, "maybe": 0}
    for result in results:
        status_counts[result.get('status', 'maybe')] += 1
    
    return {
        "total_calls": len(results),
        "status_breakdown": status_counts,
        "individual_results": results,
        "summary": f"Analyzed {len(results)} calls: {status_counts['yes']} successful"
    }

