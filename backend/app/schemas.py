
from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional


class RegisterIn(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)

    @field_validator("full_name")
    @classmethod
    def validate_name(cls, value):
        value = value.strip()
        if len(value) < 2:
            raise ValueError("Name must contain at least 2 characters.")
        return value


class LoginIn(BaseModel):
    email: EmailStr
    password: str


class JobIn(BaseModel):
    job_title: str = Field(default="", max_length=150)
    company_name: str = Field(default="", max_length=150)
    job_description: str = Field(min_length=20, max_length=10000)
    salary_details: str = Field(default="", max_length=500)
    job_location: str = Field(default="", max_length=200)
    application_requirements: str = Field(default="", max_length=2000)
    company_website: Optional[str] = Field(default="", max_length=500)

    @field_validator("job_description")
    @classmethod
    def validate_description(cls, value):
        value = value.strip()
        if len(value) < 20:
            raise ValueError(
                "Please enter a job description with at least 20 characters."
            )
        return value


class ProfileIn(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)

    @field_validator("full_name")
    @classmethod
    def validate_profile_name(cls, value):
        value = value.strip()
        if len(value) < 2:
            raise ValueError("Name must contain at least 2 characters.")
        return value


class PasswordIn(BaseModel):
    current_password: str
    new_password: str = Field(min_length=8, max_length=128)
