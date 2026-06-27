from fastapi import FastAPI, HTTPException, Request
from passlib.context import CryptContext
from db import database, engine, metadata
from models import users
from schemas import UserLogin, UserCreate
import time

app = FastAPI()

metadata.create_all(engine)

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

@app.middleware("http")
async def log_request_time(request:Request, call_next ):
    start_time = time.time()
    response =await call_next(request)
    process_time = time.time() - start_time
    print(f"Request: {request.method} {request.url} - Time: {process_time:.4f} seconds")
    return response

@app.on_event("startup")
async def startup():
    await database.connect()

@app.on_event("shutdown")
async def shutdown():
    await database.disconnect()

@app.get("/")
async def entry():
    return {"Hello":"World"}

@app.post("/register/")
async def register(user:UserCreate):
    query = users.select().where(users.c.username == user.username)
    existing_user = await database.fetch_one(query)
    if existing_user:
        raise HTTPException(status_code=400, detail="Username already exists")
    hashed_password = pwd_context.hash(user.password)
    query = users.insert().values(username = user.username, password=hashed_password)
    await database.execute(query)
    return {"message":  "User registered succesfully"}

@app.post("/login/")
async def login(user: UserLogin):
    query = users.select().where(users.c.username == user.username)
    existing_user = await database.fetch_one(query)
    if not existing_user:
        raise HTTPException(status_code=400, detail="Invalid username or password")
    if not pwd_context.verify(user.password, existing_user["password"]):
        raise HTTPException(status_code=400, detail="Invalid username or password")
    return {"message":"Login successful"}
        
