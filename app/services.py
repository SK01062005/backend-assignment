from app.schemas import OrganizationCreate, OrganizationUpdate, LoginRequest
from fastapi import HTTPException
from passlib.context import CryptContext
import jwt
import datetime

# Setup password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# SECURITY CONFIGURATION (In a real app, hide this in a .env file)
SECRET_KEY = "my_super_secret_key"
ALGORITHM = "HS256"

class OrganizationService:
    def __init__(self, db):
        self.db = db

    def get_password_hash(self, password):
        return pwd_context.hash(password)
    
    def verify_password(self, plain_password, hashed_password):
        return pwd_context.verify(plain_password, hashed_password)

    # --- TASK 1: CREATE ---
    def create_organization(self, data: OrganizationCreate):
        existing_org = self.db["organizations"].find_one({"organization_name": data.organization_name})
        if existing_org:
            raise HTTPException(status_code=400, detail="Organization already exists")

        hashed_password = self.get_password_hash(data.password)
        collection_name = f"org_{data.organization_name}"

        org_doc = {
            "organization_name": data.organization_name,
            "collection_name": collection_name,
            "admin_email": data.email,
            "password": hashed_password
        }

        self.db["organizations"].insert_one(org_doc)
        self.db.create_collection(collection_name)
        return {"message": "Organization created successfully"}

    # --- TASK 2: GET ---
    def get_organization(self, organization_name: str):
        org = self.db["organizations"].find_one({"organization_name": organization_name})
        if not org:
            raise HTTPException(status_code=404, detail="Organization not found")
        org["_id"] = str(org["_id"])
        return org

    # --- TASK 3: UPDATE ---
    def update_organization(self, current_name: str, update_data: OrganizationUpdate):
        org = self.db["organizations"].find_one({"organization_name": current_name})
        if not org:
            raise HTTPException(status_code=404, detail="Organization not found")

        if update_data.new_organization_name != current_name:
            if self.db["organizations"].find_one({"organization_name": update_data.new_organization_name}):
                raise HTTPException(status_code=400, detail="New organization name already exists")
            
            old_collection = org["collection_name"]
            new_collection = f"org_{update_data.new_organization_name}"
            
            if old_collection in self.db.list_collection_names():
                self.db[old_collection].rename(new_collection)
            
            org["organization_name"] = update_data.new_organization_name
            org["collection_name"] = new_collection

        org["admin_email"] = update_data.new_email
        org["password"] = self.get_password_hash(update_data.new_password)

        self.db["organizations"].update_one({"_id": org["_id"]}, {"$set": org})
        return {
            "message": "Organization updated successfully",
            "new_name": org["organization_name"],
            "new_collection": org["collection_name"]
        }

    # --- TASK 4: LOGIN ---
    def login_admin(self, login_data: LoginRequest):
        user = self.db["organizations"].find_one({"admin_email": login_data.email})
        if not user:
            raise HTTPException(status_code=401, detail="Invalid credentials")

        if not self.verify_password(login_data.password, user["password"]):
            raise HTTPException(status_code=401, detail="Invalid credentials")

        payload = {
            "sub": user["admin_email"],
            "org_name": user["organization_name"],
            "org_id": str(user["_id"]),
            "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=1)
        }
        
        token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
        return {"access_token": token, "token_type": "bearer"}

    # --- TASK 5: DELETE (NEW) ---
    def delete_organization(self, organization_name: str, current_user_email: str):
        # 1. Find the organization
        org = self.db["organizations"].find_one({"organization_name": organization_name})
        if not org:
            raise HTTPException(status_code=404, detail="Organization not found")

        # 2. Authorization Check (Token email vs Database email)
        if org["admin_email"] != current_user_email:
            raise HTTPException(status_code=403, detail="Not authorized to delete this organization")

        # 3. Delete the Dynamic Collection
        collection_name = org["collection_name"]
        if collection_name in self.db.list_collection_names():
            self.db[collection_name].drop()

        # 4. Delete from Master Database
        self.db["organizations"].delete_one({"_id": org["_id"]})

        return {"message": "Organization deleted successfully"}