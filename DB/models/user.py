from pydantic import BaseModel
from typing import Optional

class User(BaseModel):
    id: Optional[str] = None  # Ahora acepta texto o nada (opcional)
    username: str
    email: str
    full_name: str            # Asegúrate de que aquí diga 'full_name'

class UserDb(User):
    password: str