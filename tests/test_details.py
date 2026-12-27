from app.agents.detail_agent import extract_details

def test_hindi_extraction():
    x=extract_details("Mere refrigerator mein cooling nahi ho rahi. Mera ghar bus stand ke paas hai. Mujhe dopahar ka time chahiye.")
    assert x.appliance_type=="refrigerator" and x.preferred_time_slot=="afternoon" and x.language=="Hindi"

def test_english_extraction():
    x=extract_details("My washing machine is leaking water. My landmark is near the Apollo Pharmacy. I prefer the morning slot.")
    assert x.appliance_type=="washing machine" and x.preferred_time_slot=="morning" and x.address_landmark
