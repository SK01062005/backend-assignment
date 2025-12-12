from fastapi import FastAPI
from app.routes import router

app = FastAPI()

# Include the routes we just created
app.include_router(router)

@app.get("/")
def read_root():
    return {"message": "Organization Service is running"}