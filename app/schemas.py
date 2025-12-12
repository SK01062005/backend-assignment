from pydantic import BaseModel, EmailStr

# --- TASK 1: CREATE (This was missing!) ---
class OrganizationCreate(BaseModel):
    organization_name: str
    email: EmailStr
    password: str

# --- TASK 3: UPDATE (The new part) ---
class OrganizationUpdate(BaseModel):
    new_organization_name: str
    new_email: EmailStr
    new_password: str
# --- TASK 4: LOGIN ---
class LoginRequest(BaseModel):
    email: EmailStr
    password: str