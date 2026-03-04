from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: str
    api_key_set: bool
    model: str


class SessionResponse(BaseModel):
    session_id: str
    summary: str


class AnswerResponse(BaseModel):
    answer: str


class StatusResponse(BaseModel):
    status: str
