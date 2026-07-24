from pydantic import BaseModel, ConfigDict, Field


class ComplaintBase(BaseModel):
    customer_name: str = ''
    product_name: str = ''
    strength: str = ''
    batch_number: str = ''
    manufacturing_date: str = ''
    expiry_date: str = ''
    quantity: str = ''
    description: str = ''
    status: str = 'Draft'


class ComplaintCreate(ComplaintBase):
    pass


class ComplaintRead(ComplaintBase):
    id: int
    model_config = ConfigDict(from_attributes=True)


class AIResultRead(BaseModel):
    complaint_id: int
    summary: str
    severity: str
    risk_level: str
    next_action: str
    recommendation: str
    root_cause: str
    model_config = ConfigDict(from_attributes=True)


class ComplaintState(BaseModel):
    id: str | None = None
    customer_name: str = ''
    product_name: str = ''
    product_strength: str = ''
    batch_number: str = ''
    manufacturing_date: str = ''
    expiry_date: str = ''
    affected_quantity: str = ''
    complaint_category: str = ''
    complaint_description: str = ''
    severity: str = 'Minor'
    risk_level: str = 'Low'
    next_action: str = ''
    recommendation: str = ''
    root_cause: str = ''
    summary: str = ''
    completeness_score: int = 0
    duplicate_match: str = ''
    status: str = 'Draft'
    model_config = ConfigDict(extra='ignore')


class ComplaintSaveRequest(BaseModel):
    state: ComplaintState


class ComplaintWithAIResult(ComplaintRead):
    ai_result: AIResultRead | None = None
    model_config = ConfigDict(from_attributes=True)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1)
    complaint_state: ComplaintState | None = None


class ChatResponse(BaseModel):
    state: ComplaintState
    assistant_message: str
