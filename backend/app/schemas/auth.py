import re
from typing import Literal, Optional
from pydantic import BaseModel, EmailStr, Field, field_validator, model_validator


def _validate_password_strength(password: str) -> str:
    """Enforce baseline password complexity rules."""
    if len(password) < 8:
        raise ValueError("Password must be at least 8 characters long.")
    if not re.search(r"[A-Za-z]", password) or not re.search(r"\d", password):
        raise ValueError("Password must include at least one letter and one number.")
    return password


class RegisterRequest(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)
    confirm_password: str = Field(..., min_length=8, max_length=128)
    phone_number: str = Field(..., min_length=7, max_length=30)
    location: str = Field(..., min_length=2, max_length=200)

    @field_validator("full_name", "location", "phone_number")
    @classmethod
    def strip_text(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Field cannot be blank.")
        return cleaned

    @field_validator("password")
    @classmethod
    def check_password_strength(cls, value: str) -> str:
        return _validate_password_strength(value)

    @model_validator(mode="after")
    def check_passwords_match(self) -> "RegisterRequest":
        if self.password != self.confirm_password:
            raise ValueError("Passwords do not match.")
        return self


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1, max_length=128)
    remember_me: bool = False


class RefreshTokenRequest(BaseModel):
    refresh_token: str = Field(..., min_length=10)


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str = Field(..., min_length=10)
    new_password: str = Field(..., min_length=8, max_length=128)
    confirm_password: str = Field(..., min_length=8, max_length=128)

    @field_validator("new_password")
    @classmethod
    def check_password_strength(cls, value: str) -> str:
        return _validate_password_strength(value)

    @model_validator(mode="after")
    def check_passwords_match(self) -> "ResetPasswordRequest":
        if self.new_password != self.confirm_password:
            raise ValueError("Passwords do not match.")
        return self


class UserProfileResponse(BaseModel):
    id: str
    full_name: str
    email: EmailStr
    phone_number: str
    location: str
    is_active: bool
    primary_state: Optional[str] = None
    primary_district: Optional[str] = None
    preferred_units: Literal["metric", "imperial"] = "metric"
    experience_years: Optional[int] = None
    bio: Optional[str] = None
    created_at: str
    updated_at: str


class UserProfileUpdate(BaseModel):
    full_name: Optional[str] = Field(default=None, min_length=2, max_length=120)
    phone_number: Optional[str] = Field(default=None, min_length=7, max_length=30)
    location: Optional[str] = Field(default=None, min_length=2, max_length=200)
    primary_state: Optional[str] = Field(default=None, max_length=100)
    primary_district: Optional[str] = Field(default=None, max_length=100)
    preferred_units: Optional[Literal["metric", "imperial"]] = None
    experience_years: Optional[int] = Field(default=None, ge=0, le=90)
    bio: Optional[str] = Field(default=None, max_length=1000)


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in_minutes: int
    user: UserProfileResponse


class MessageResponse(BaseModel):
    message: str
    dev_reset_token: Optional[str] = None
    email_delivery_mode: Optional[str] = None
