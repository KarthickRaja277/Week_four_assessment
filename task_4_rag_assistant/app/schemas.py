from pydantic import BaseModel, Field

class AskRequest(BaseModel):
    question: str = Field(min_length=1)

class ClassifyRequest(BaseModel):
    ticket: str = Field(min_length=1)

class ChatRequest(BaseModel):
    message: str = Field(min_length=1)
