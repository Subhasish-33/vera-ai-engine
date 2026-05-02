import os
import json
import asyncio
import google.generativeai as genai
from typing import Dict, Any
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure Gemini with environment variable
genai.configure(api_key=os.getenv("GEMINI_API_KEY", "YOUR_API_KEY"))
model = genai.GenerativeModel('gemini-2.0-flash')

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
    Calls Gemini with a 4-second timeout and specificity auditing.
    """
    hook_data = (
        f"MERCHANT: {signals.get('merchant_name')}\n"
        f"CATEGORY: {signals.get('category')}\n"
        f"SIGNAL: {signals.get('value')} {signals.get('context')}\n"
        f"OFFER_LEVER: {signals.get('offer')}"
    )

    try:
        # 1. Call Gemini with Timeout (4s)
        # Using asyncio.wait_for to prevent 504 Gateway Timeouts
        response = await asyncio.wait_for(
            asyncio.to_thread(model.generate_content, [SYSTEM_PROMPT, hook_data]),
            timeout=4.0
        )
        
        # 2. Parse JSON response
        text = response.text.strip()
        if "```json" in text:
            text = text.split("```json")[1].split("```")[0].strip()
        elif "```" in text:
            text = text.split("```")[1].split("```")[0].strip()
            
        result = json.loads(text)
        generated_message = result.get("message", "")

        # 3. SPECIFICITY AUDIT: If no digits are found, force fallback for grounding
        if not any(char.isdigit() for char in generated_message):
            print("Audit Failed: No digits in message. Triggering grounded fallback.")
            return get_fallback_message(signals)

        return result

    except asyncio.TimeoutError:
        print("Timeout Error: Gemini too slow. Triggering fallback.")
        return get_fallback_message(signals)
    except Exception as e:
        print(f"LLM Error: {e}. Triggering fallback.")
        return get_fallback_message(signals)

def get_fallback_message(signals: Dict[str, Any]) -> Dict[str, str]:
    """
    Deterministic grounded fallback.
    """
    val = signals.get('value', 'new')
    ctx = signals.get('context', 'growth opportunity')
    
    # Ensure value has digits if possible, otherwise keep as is
    msg = f"I noticed {val} {ctx}. Should we launch a campaign now?"
    cta = "Launch Now?"
    
    cat = signals.get('category', '').lower()
    if "restaurant" in cat:
        msg = f"Demand spike: {val} {ctx}. Push a flash deal?"
        cta = "Push Deal?"
    elif "dentist" in cat:
        msg = f"Found {val} {ctx}. Open more appointment slots?"
        cta = "Open Slots?"
    elif "salon" in cat:
        msg = f"Identified {val} {ctx}. Want to fill these slots with a 15% discount?"
        cta = "Fill Slots?"
        
    return {"message": msg, "cta": cta}
