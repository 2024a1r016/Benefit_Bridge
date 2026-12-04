from pydantic import BaseModel, ConfigDict, Field


class ChatRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    message: str = Field(min_length=2, max_length=500)
    state: str | None = Field(default=None, max_length=80)


class ChatSource(BaseModel):
    name: str
    official_url: str | None = None
    verification_status: str
    similarity: float
    # Filled only when the user has a saved profile (rule-based check).
    eligibility_status: str | None = None
    eligibility_summary: str | None = None


class ChatResponse(BaseModel):
    found: bool
    answer_mode: str
    answer: str
    sources: list[ChatSource]
    disclaimer: str
    # What the agent actually did for this question, in order.
    agent_steps: list[str] = Field(default_factory=list)
