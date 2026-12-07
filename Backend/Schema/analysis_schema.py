from pydantic import BaseModel
from typing import List
class AnalysisResponse(BaseModel):
    performance_summary : str
    priority_topics : List[str]
    revision_plan : str