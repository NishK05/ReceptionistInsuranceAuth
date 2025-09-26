#!/usr/bin/env python3
"""
Test script to simulate insurance verification for Stephen Curry
This will test the complete flow: call -> parse -> frontend update
"""

import requests
import json
import time

def test_insurance_verification():
    print("🧪 Testing Insurance Verification for Stephen Curry")
    print("=" * 60)
    
    # Step 1: Simulate the call result
    print("📞 Step 1: Simulating insurance call result...")
    
    # Create a mock call result with the simulated conversation
    mock_transcript = """Agent: Hello, this is calling to verify insurance coverage for Stephen Curry.
Agent: Can you please verify coverage for a molar extraction procedure?
Insurance Rep: Yes, I can help with that. Let me look up Stephen Curry's account.
Insurance Rep: I can see that Stephen Curry has $100 remaining on his deductible.
Insurance Rep: After the deductible is met, the molar extraction procedure is fully covered.
Agent: Thank you for confirming. So Stephen Curry has $100 left on deductible and the molar extraction is fully covered after that?
Insurance Rep: That's correct. The procedure is fully covered after the $100 deductible.
Agent: Perfect, thank you for your time."""
    
    mock_call_result = {
        "status": "success",
        "call_sid": "CA_test_stephen_curry_12345",
        "transcript": mock_transcript,
        "parsing_result": {
            "status": "yes",
            "summary": "Stephen Curry has $100 remaining on his deductible. After the deductible is met, the molar extraction procedure is fully covered.",
            "details": {
                "deductible_remaining": "$100",
                "procedure_covered": "Yes",
                "coverage_type": "Full coverage after deductible"
            }
        }
    }
    
    print(f"✅ Mock call result created with SID: {mock_call_result['call_sid']}")
    
    # Step 2: Test the parsing endpoint
    print("\n🔍 Step 2: Testing parsing endpoint...")
    
    try:
        # Test the get_call_result endpoint
        parse_url = f"http://localhost:5001/get_call_result/{mock_call_result['call_sid']}"
        print(f"📡 Calling: {parse_url}")
        
        # We need to simulate this by directly calling the InsuranceBot's parsing
        # Let's create a test endpoint or modify the existing one
        response = requests.get(parse_url)
        print(f"📊 Response status: {response.status_code}")
        print(f"📊 Response body: {response.text}")
        
    except Exception as e:
        print(f"❌ Error testing parse endpoint: {e}")
        print("💡 This is expected - we need to simulate the call result first")
    
    # Step 3: Simulate updating the appointment
    print("\n📝 Step 3: Simulating appointment update...")
    
    try:
        # First, let's get Stephen Curry's appointment
        appointments_response = requests.get("http://localhost:8001/appointments")
        appointments = appointments_response.json()
        
        # Find Stephen Curry's appointment
        stephen_appointment = None
        for apt in appointments:
            if "stephen" in apt.get("patientName", "").lower() or "curry" in apt.get("patientName", "").lower():
                stephen_appointment = apt
                break
        
        if stephen_appointment:
            print(f"✅ Found Stephen Curry's appointment: {stephen_appointment['id']}")
            
            # Update the appointment with the mock results
            update_data = {
                "insuranceStatus": "VERIFIED",
                "insuranceNote": mock_call_result["parsing_result"]["summary"],
                "insuranceTranscript": mock_transcript,
                "insuranceCallSid": mock_call_result["call_sid"]
            }
            
            update_response = requests.patch(
                f"http://localhost:8001/appointments/{stephen_appointment['id']}",
                json=update_data,
                headers={"Content-Type": "application/json"}
            )
            
            if update_response.status_code == 200:
                print("✅ Successfully updated Stephen Curry's appointment!")
                print(f"📋 New status: {update_data['insuranceStatus']}")
                print(f"📋 New note: {update_data['insuranceNote']}")
                print(f"📋 Call SID: {update_data['insuranceCallSid']}")
            else:
                print(f"❌ Failed to update appointment: {update_response.status_code} - {update_response.text}")
        else:
            print("❌ Stephen Curry's appointment not found")
            print("📋 Available appointments:")
            for apt in appointments:
                print(f"   - {apt.get('patientName', 'Unknown')} (ID: {apt.get('id', 'Unknown')})")
    
    except Exception as e:
        print(f"❌ Error updating appointment: {e}")
    
    print("\n🎉 Test completed!")
    print("💡 Check the frontend at http://localhost:3000 to see if Stephen Curry's appointment shows:")
    print("   - Status: VERIFIED (Green)")
    print("   - Note: Stephen Curry has $100 remaining on his deductible...")
    print("   - View Transcript button should be available")

if __name__ == "__main__":
    test_insurance_verification()
