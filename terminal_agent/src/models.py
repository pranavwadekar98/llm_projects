from pydantic import BaseModel

class PlanModel(BaseModel):
    """Data model for the command plan."""
    action: str
    command: str
    explanation: str