from typing import Dict, Any, List, Optional

class SignalExtractor:
    """
    Identifies the Top Signals and packages them for the LLM Engine.
    Handles missing data gracefully.
    """
    def __init__(self, context: Dict[str, Any]):
        self.context_id = context.get("context_id")
        self.payload = context.get("payload", {})
        self.merchant = self.payload.get("merchant", {})
        self.performance = self.merchant.get("performance", {})
        self.trigger = self.payload.get("trigger", {})
        self.category = (self.payload.get("category") or self.merchant.get("category") or "general").lower()
        self.merchant_name = self.merchant.get("name") or self.payload.get("name") or "Merchant"

    def get_signals(self) -> Dict[str, Any]:
        """
        Returns a structured dictionary of signals for Step 3 processing.
        Ensures all keys are present even if data is missing.
        """
        # Default/Fallback Signal
        signal_data = {
            "merchant_name": self.merchant_name,
            "category": self.category,
            "value": "high",
            "context": "growth opportunity",
            "offer": "No active offer",
            "type": self.trigger.get("type", "generic"),
            "rationale": "General growth pulse"
        }

        # 1. Check for Vertical Specific Signals first (High Priority)
        vertical_signal = self._get_vertical_signal()
        if vertical_signal:
            signal_data.update(vertical_signal)
        else:
            # 2. General Performance Signals
            dip = self.performance.get("dip_percentage") or self.payload.get("dip_percentage")
            if dip:
                signal_data.update({
                    "value": f"{dip}%",
                    "context": "dip in sales/traffic",
                    "rationale": f"Detected a {dip}% dip in metrics."
                })
            else:
                searches = (self.trigger.get("count") or 
                           self.performance.get("local_searches") or 
                           self.payload.get("local_intent_count"))
                if searches:
                    signal_data.update({
                        "value": str(searches),
                        "context": "people searching nearby",
                        "rationale": f"Identified {searches} local intent signals."
                    })

        # 3. Attach Offer if available
        offers = self.merchant.get("offers", []) or self.payload.get("offers", [])
        if offers:
            # Handle if offers is list of strings or list of dicts
            offer_val = offers[0]
            if isinstance(offer_val, dict):
                signal_data["offer"] = offer_val.get("title", "Special Deal")
            else:
                signal_data["offer"] = str(offer_val)

        return signal_data

    def _get_vertical_signal(self) -> Optional[Dict[str, str]]:
        if "dentist" in self.category:
            val = self.performance.get("appointment_gaps")
            if val: return {"value": str(val), "context": "appointment gaps today", "rationale": f"Dentist Signal: {val} gaps found."}
            
        elif "salon" in self.category:
            val = self.performance.get("off_peak_availability")
            if val: return {"value": str(val), "context": "off-peak slots available", "rationale": f"Salon Signal: {val} empty slots."}
            
        elif "restaurant" in self.category:
            val = self.performance.get("peak_hour_dip")
            if val: return {"value": f"{val}%", "context": "dip in peak hour orders", "rationale": f"Restaurant Signal: {val}% peak dip."}
            
        elif "gym" in self.category:
            val = self.performance.get("pending_renewals")
            if val: return {"value": str(val), "context": "memberships pending renewal", "rationale": f"Gym Signal: {val} renewals due."}
            
        elif "pharmacy" in self.category:
            val = self.performance.get("repeat_order_drop")
            if val: return {"value": f"{val}%", "context": "drop in repeat orders", "rationale": f"Pharmacy Signal: {val}% drop in repeats."}
            
        return None
