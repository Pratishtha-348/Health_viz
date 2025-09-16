from pydantic import BaseModel
from typing import Optional

class HealthMetrics(BaseModel):
    heart_rate: Optional[int] = None
    blood_pressure: Optional[str] = None
    cholesterol: Optional[int] = None
    glucose: Optional[int] = None
    bmi: Optional[float] = None


class UploadResponse(BaseModel):
    filename: str
    metrics: HealthMetrics
    message: str
 