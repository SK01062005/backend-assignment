from fastapi import APIRouter, Query, Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.schemas import OrganizationCreate, OrganizationUpdate, LoginRequest
from app.database import db
from app.services import OrganizationService, SECRET_KEY, ALGORITHM
import jwt

router = APIRouter()
service = OrganizationService(db)
security = HTTPBearer() # Enables the "Authorize" button in Swagger

# Helper function to validate Token and get Email
def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        return email
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired")
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

# --- TASK 1: CREATE ---
@router.post("/org/create")
def create_org(org_data: OrganizationCreate):
    return service.create_organization(org_data)

# --- TASK 2: GET ---
@router.get("/org/get")
def get_org(organization_name: str = Query(..., description="The name of the organization to fetch")):
    return service.get_organization(organization_name)

# --- TASK 3: UPDATE ---
@router.put("/org/update")
def update_org(
    org_data: OrganizationUpdate,
    current_name: str = Query(..., description="The CURRENT name of the organization you want to update")
):
    return service.update_organization(current_name, org_data)

# --- TASK 4: LOGIN ---
@router.post("/admin/login")
def login(login_data: LoginRequest):
    return service.login_admin(login_data)

# --- TASK 5: DELETE (NEW) ---
@router.delete("/org/delete")
def delete_org(
    organization_name: str = Query(..., description="Name of the organization to delete"),
    current_user_email: str = Depends(get_current_user) # Protected Route
):
    return service.delete_organization(organization_name, current_user_email)