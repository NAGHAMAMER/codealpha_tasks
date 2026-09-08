from pydantic import BaseModel, ConfigDict, Field

from settings import MAX_QUERY_CHARACTERS


class ChatRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    message: str = Field(min_length=1, max_length=MAX_QUERY_CHARACTERS)


class ChatResponse(BaseModel):
    matched: bool
    answer: str
    matched_question: str | None
    faq_id: str | None
    category: str | None
    similarity: float = Field(ge=-1, le=1, allow_inf_nan=False)
