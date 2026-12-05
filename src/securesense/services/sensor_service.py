from datetime import datetime, timezone
from uuid import uuid4


class SensorService:
    # Application logic stays independent of FastAPI and Streamlit.
    def accept_simulated_event(self, event) -> dict:
        if event.mode != "simulation":
            raise ValueError("Only simulation-mode events are enabled in this milestone.")
        return {
            "accepted": True,
            "event_id": str(uuid4()),
            "received_at": datetime.now(timezone.utc),
            "message": "Simulation event accepted; cryptographic verification is not implied.",
        }
