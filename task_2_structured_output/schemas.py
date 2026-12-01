from pydantic import BaseModel, Field, ConfigDict

class TicketInfo(BaseModel):
    model_config = ConfigDict(extra="forbid")
    customer_name: str = Field(min_length=1)
    product: str = Field(min_length=1)
    issue_type: str = Field(min_length=1)
    urgency: int = Field(ge=1, le=5)
    summary: str = Field(min_length=5)
