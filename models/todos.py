from pydantic import BaseModel
from enum import Enum
from datetime import datetime, date, time

class Priority(Enum):
    low ="Low"
    medium = "Medium"
    high = "High"

class Status(Enum):
    pending = "Pending"
    in_progress = "In_progress"
    completed = "Completed"
    cancelled = "Cancelled"


class Todo(BaseModel):
    id: int
    title: str
    description: str
    status: Status
    created_at: datetime
    updated_at: datetime
    priority: Priority
    due_date: date
    due_time: time
    reminder: datetime
    user_id: int



