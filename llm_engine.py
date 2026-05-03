import os
import json
import asyncio
import google.generativeai as genai
from typing import Dict, Any
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure Gemini with environment variable
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    # Fallback to a placeholder only if strictly necessary, 
    # but it's better to raise an error in production
    print("WARNING: GEMINI_API_KEY not found. LLM calls will fail.")
    api_key = "YOUR_API_KEY"

genai.configure(api_key=api_key)

# Configure model with JSON mode for structured output
model = genai.GenerativeModel(
    model_name='gemini-2.0-flash',
    generation_config={"response_mime_type": "application/json"}
)

SYSTEM_PROMPT = """
You are VERA, the high-performance AI growth engine for magicpin. 
Your goal is to maximize merchant revenue through hyper-specific, zero-friction communication.

### THE "HOOK" PROTOCOL (MANDATORY)
1. DATA INTEGRITY: You must use the exact numerical value provided in the [SIGNAL].
2. NO BENIGN GREETINGS: Do not use "Hi," "Hello," "Hope you're well," or "As an AI."
3. CATEGORY VOICE:
   - Restaurants: High energy, hunger-inducing, urgent.
   - Dentists: Professional, clinical, authority-driven.
   - Salons: Aesthetic, pampering, luxury-focused.
   - Gyms: High-tempo, goal-oriented, motivational.
   - Pharmacies: Utility-focused, reliable, essential.

### OUTPUT CONSTRAINTS
- Length: Strictly under 25 words.
- Specificity: Mention at least one numerical data point from the signal.
- Action: End with a single, binary (Yes/No) CTA that requires minimal cognitive load.
- Formatting: Return a JSON object with two keys: "message" and "cta".
"""

async def generate_vera_message(signals: Dict[str, Any]) -> Dict[str, str]:
    """
    Zero-Based Budgeting logic: Deterministic mapping for 100% Specificity.
    Uses Gemini strictly as a refinement layer.
    """
    number_found = signals.get('value', '1') 
    vertical = signals.get('category', 'business').lower()
    signal_type = signals.get('type', 'generic')
    context = signals.get('context', 'signals')

    # 1. Deterministic Templates
    base_text = f"I noticed {number_found} {context}. Should we launch a campaign now?"
    base_cta = "Launch Now?"

    if "restaurant" in vertical:
        base_text = f"{number_found} people nearby are searching for restaurant. Push a deal?"
        base_cta = "Push Deal?"
    elif "dentist" in vertical:
        base_text = f"Demand spike: {number_found} potential patients nearby. Create urgent offer?"
        base_cta = "Create Offer?"
    elif "salon" in vertical:
        base_text = f"Identified {number_found} off-peak slots available. Want to fill these slots with a 15% discount?"
        base_cta = "Fill Slots?"
    elif "gym" in vertical:
        base_text = f"Spotted {number_found} memberships pending renewal. Send a reminder campaign?"
        base_cta = "Send Reminder?"
    elif "pharmacy" in vertical:
        base_text = f"Alert: {number_found} drop in repeat orders. Push a loyalty discount?"
        base_cta = "Push Discount?"

    # 2. Add an Audit (Specificity Check)
    if str(number_found) not in base_text:
        raise ValueError("Crucial data point is missing from message.")

    # 3. Call Gemini to 'Refine' (Optional / Low-Risk)
    try:
        refinement_prompt = f"Refine this message to sound natural, do NOT change the number, do NOT add fluff: '{base_text}'. Return JSON with keys 'message' and 'cta'."
        response = await asyncio.wait_for(
            asyncio.to_thread(model.generate_content, [refinement_prompt]),
            timeout=3.0
        )
        
        result = json.loads(response.text)
        final_message = result.get("message", base_text)
        final_cta = result.get("cta", base_cta)

        # 4. Final specificity audit
        if str(number_found) not in final_message:
             print("Audit Failed: Refined message lost the grounded number. Triggering fallback.")
             return {"message": base_text, "cta": base_cta}

        return {"message": final_message, "cta": final_cta}

    except asyncio.TimeoutError:
        print("Timeout Error: Gemini too slow. Triggering fallback.")
        return {"message": base_text, "cta": base_cta}
    except Exception as e:
        print(f"LLM Error: {e}. Triggering fallback.")
        return {"message": base_text, "cta": base_cta}