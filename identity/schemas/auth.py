from datetime import datetime
from typing import Annotated
from uuid import UUID

from pydantic import AfterValidator, BaseModel, ConfigDict, EmailStr, Field

# lowercased so that Alice@x.com and alice@x.com are the same account
Email=Annotated[EmailStr, AfterValidator(str.lower)]

class SignupRequest(BaseModel):
    email:Email
    password:str=Field(min_length=8, max_length=128)

class LoginRequest(BaseModel):
    email:Email
    password:str=Field(max_length=128)

class UserResponse(BaseModel):
    model_config=ConfigDict(from_attributes=True)

    id:UUID
    email:str
    created_at:datetime

class TokenResponse(BaseModel):
    access_token:str
    token_type:str='bearer'
    expires_in:int
