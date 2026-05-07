from pydantic import BaseModel, Field
from typing import List, Optional

class StudentGoal(BaseModel):
    status: str = Field(description="Either 'COMPLETE' if all info is present, or 'INCOMPLETE' if details are missing.")
    
    topic: Optional[str] = Field(None, description="The subject. Leave null if not specified.")
    experience_level: Optional[str] = Field(None, description="Beginner, Intermediate, or Advanced. Leave null if unknown.")
    preferred_format: Optional[List[str]] = Field(None, description="e.g., ['video', 'text']. Leave null if unknown.")
    
    clarification_question: Optional[str] = Field(
        None, 
        description="If status is INCOMPLETE, write a friendly question to ask the user for the missing info."
    )