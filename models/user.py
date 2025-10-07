from dataclasses import dataclass
from datetime import datetime

@dataclass
class User:
    user_id: int
    username: str
    first_name: str
    last_name: str
    department: str
    is_active: bool
    registered_at: datetime