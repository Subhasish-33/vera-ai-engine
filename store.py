from typing import Dict, Optional
from models import ContextPayload

class ContextStore:
    def __init__(self):
        # In-memory store for rapid prototyping
        # context_id -> ContextPayload
        self._store: Dict[str, ContextPayload] = {}

    def save_context(self, payload: ContextPayload) -> bool:
        """
        Idempotent storage of merchant/customer/trigger data.
        Returns True if newly created, False if updated.
        """
        is_new = payload.context_id not in self._store
        self._store[payload.context_id] = payload
        return is_new

    def get_context(self, context_id: str) -> Optional[ContextPayload]:
        """
        Retrieve context by ID.
        """
        return self._store.get(context_id)

# Singleton instance for the app
store = ContextStore()
