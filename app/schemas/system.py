from pydantic import BaseModel


class SystemStatus(BaseModel):
    message: str
