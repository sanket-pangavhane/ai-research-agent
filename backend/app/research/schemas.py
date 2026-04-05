from datetime import datetime
from uuid import UUID

from pydantic import BaseModel

from app.research.models import ResearchDepth


class StartResearchRequest(BaseModel):
    topic: str
    depth: ResearchDepth = ResearchDepth.DEEP


class ReportResponse(BaseModel):
    id: UUID
    topic: str
    depth: str
    status: str
    result_markdown: str | None
    quality_score: float | None
    error_message: str | None
    created_at: datetime
    completed_at: datetime | None

    model_config = {"from_attributes": True}
