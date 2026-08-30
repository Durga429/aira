from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

class DiagnosisResponse(BaseModel):
    classification: str = Field(..., description="The type of failure detected, e.g., DATA_VOLUME_SPIKE, API_FAILURE")
    confidence: float = Field(..., description="Confidence level between 0.0 and 1.0")
    evidence: List[str] = Field(..., description="List of evidence gathered from MCP tools")
    recommended_action: str = Field(..., description="The recommended recovery action (must match a policy action)")
    reasoning: str = Field(..., description="Explanation of why this action is recommended")

class AuditEvent(BaseModel):
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    status: str = Field(..., description="Status string: DETECTED, INVESTIGATING, DIAGNOSED, DECISION, RECOVERY, VERIFICATION, SELF_HEALED, ESCALATED")
    details: Optional[str] = Field(None, description="Extra details, such as tool calls or AI reasoning")
    dag_id: str
    task_id: str
    run_id: str
