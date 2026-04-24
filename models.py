from pydantic import BaseModel


class ClassifyRequest(BaseModel):
    text: str


class ClassifyResponse(BaseModel):
    stage: str
    is_pre_production: bool
    confidence_score: float
    signals: list[str]
    method: str
    payload_type: str
    production_name: str | None = None
