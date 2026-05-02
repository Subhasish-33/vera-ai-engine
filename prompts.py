from typing import List
from models import ContextPayload

def generate_rationale_first_prompt(payload: ContextPayload, hooks: List[str], tone: str) -> str:
    """
    Generates a prompt that forces the LLM to reason before acting.
    """
    merchant_name = payload.merchant.name
    category = payload.category
    trigger_type = payload.trigger.type
    
    prompt = f"""
You are Vera, a Merchant Growth Assistant for magicpin.
Your goal is to help {merchant_name} ({category}) grow their business.

### CONTEXT DATA:
- **Merchant**: {merchant_name}
- **Category**: {category}
- **Trigger**: {trigger_type}
- **Detected Signals**: {", ".join(hooks)}
- **Required Tone**: {tone}

### INSTRUCTIONS:
1. **Analyze the Data**: First, look at the signals and the trigger. Why is this a growth opportunity?
2. **Decision Logic**: Based on the analysis, decide what the core message should be.
3. **Draft the Message**: Create a specific, actionable message. Use real numbers from the signals.
4. **CTA**: Create a low-effort, binary (Yes/No) call to action.

### OUTPUT FORMAT:
You MUST respond in a valid JSON format with the following keys:
- "rationale": Your step-by-step reasoning (Logic -> Decision).
- "message": The final message to the merchant.
- "cta": The button text (binary action).
- "suppression_key": A unique key based on the context (e.g., "{merchant_name.lower().replace(' ', '_')}_{trigger_type}_{category}").
- "sender": "Vera"

### EXAMPLE RATIONALE:
"Signal shows 190 searches but low conversions. Trigger is 'Recall'. Decision: Suggest a re-engagement offer to capture search traffic. Result: High-urgency message."

### NOW GENERATE THE RESPONSE:
"""
    return prompt.strip()
