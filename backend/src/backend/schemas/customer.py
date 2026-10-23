from __future__ import annotations

import re
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator, model_validator

CONTACT_REQUIRED_MESSAGE = "Please enter either an email address or a phone number."
PHONE_CHARACTERS = re.compile(r"\+?[\d\s()\-]+")


class CustomerBase(BaseModel):
    first_name: str = Field(..., min_length=2, max_length=80)
    last_name: str = Field(..., min_length=2, max_length=80)
    phone: str | None = Field(default=None, max_length=30)
    email: EmailStr | None = None


class CustomerContactInput(CustomerBase):
    """Customer details sent in a request: phone, email or both, but at least one."""

    @field_validator("phone", "email", mode="before")
    @classmethod
    def blank_to_none(cls, value):
        if isinstance(value, str):
            return value.strip() or None
        return value

    @field_validator("phone")
    @classmethod
    def check_phone_format(cls, value: str | None) -> str | None:
        if value is None:
            return value
        digit_count = sum(character.isdigit() for character in value)
        if not PHONE_CHARACTERS.fullmatch(value) or not 7 <= digit_count <= 15:
            raise ValueError("Enter a valid phone number using 7 to 15 digits (spaces, +, - and brackets allowed).")
        return value

    @model_validator(mode="after")
    def require_contact_method(self) -> CustomerContactInput:
        if self.phone is None and self.email is None:
            raise ValueError(CONTACT_REQUIRED_MESSAGE)
        return self


class CustomerCreate(CustomerContactInput):
    pass


class CustomerUpdate(CustomerContactInput):
    pass


class CustomerRead(CustomerBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
