from pydantic import BaseModel
from typing import List, Dict, Any, Optional

class QueryRequest(BaseModel):
    session_id: str
    question: str

class QueryResponse(BaseModel):
    sql: str
    data: List[Dict[str, Any]]
    chart: Optional[str] = None
    answer: Optional[str] = None

class UploadResponse(BaseModel):
    session_id: str
    message: str

class PreviewResponse(BaseModel):
    tables: List[Dict[str, Any]]
