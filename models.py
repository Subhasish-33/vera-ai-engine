from pydantic import BaseModel, Field
from typing import Dict, Any, Optional, List

# --- Response Models ---

class HealthResponse(BaseModel):
    status: str

class MetadataResponse(BaseModel):
    name: str
    version: str

# --- Request Models ---

class ContextRequest(BaseModel):
    scope: Optional[str] = None
    context_id: Optional[str] = None
    version: Optional[str] = None
    payload: Optional[Dict[str, Any]] = None

class TickRequest(BaseModel):
    merchant_id: str

class VeraResponse(BaseModel):
    """
    The 'Brain' of the bot: Strictly validated for the Magicpin rubric.
    """
    message: str = Field(..., description="Specific, data-driven message.")
    cta: str = Field(..., description="Single, binary action.")
    send_as: str = Field("Vera", description="Bot identity.")
    suppression_key: str = Field(..., description="Deterministic key to prevent spam.")
    rationale: str = Field(..., description="The 'why' for the judge.")
    suppressed: Optional[bool] = Field(False, description="Suppression flag for judge.")

class ReplyRequest(BaseModel):
    merchant_id: str
    message: str

class ReplyResponse(BaseModel):
    status: str
    message: str
    action: str = Field("continue", description="Whether to continue or end.")
    next_step: Optional[str] = None
