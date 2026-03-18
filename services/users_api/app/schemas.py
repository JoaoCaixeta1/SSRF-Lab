from pydantic import BaseModel, EmailStr


class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str
    nome: str
    cpf: str


class User(BaseModel):
    id: int
    username: str
    email: EmailStr
    nome: str
    cpf: str

    model_config = {"from_attributes": True}


class Token(BaseModel):
    access_token: str
    token_type: str


class AuditEventCreate(BaseModel):
    event_type: str
    actor_user_id: int | None = None
    target_user_id: int | None = None
    details: dict = {}
