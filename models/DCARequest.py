from typing import List

from pydantic import BaseModel

class DCARequest(BaseModel):
    age: int
    months: int
    risk: str
    horizon: str
    amount: float
    accounts: List[str]