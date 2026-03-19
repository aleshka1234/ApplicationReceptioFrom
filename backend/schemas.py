from datetime import datetime
from pydantic import BaseModel, EmailStr, Field


class CaptchaOut(BaseModel):
    id: str
    question: str


class RequestBase(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=255)
    email: EmailStr
    phone: str | None = None
    comment: str | None = Field(default=None, max_length=2000)


class RequestCreate(RequestBase):
    captcha_id: str
    captcha_answer: str


class RequestOut(RequestBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class AdminLogin(BaseModel):
    username: str
    password: str


class TokenOut(BaseModel):
    access_token: str