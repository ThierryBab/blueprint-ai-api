from openai import BaseModel


class ProjectionRequest(BaseModel):
    plan: list
    years: int
    monthly_amount: float