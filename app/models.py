from pydantic import BaseModel, EmailStr
from typing import Optional

# 1. Schema for Creating an Organization
class OrganizationCreate(BaseModel):
    organization_name: str
    email: EmailStr  # Admin email
    password: str    # Admin password

# 2. Schema for Login Input
class AdminLogin(BaseModel):
    email: EmailStr
    password: str

# 3. Schema for Organization Response (What we send back to the user)
class OrganizationResponse(BaseModel):
    organization_name: str
    collection_name: str
    admin_email: str
    message: str

# 4. Schema for JWT Token
class Token(BaseModel):
    access_token: str
    token_type: str