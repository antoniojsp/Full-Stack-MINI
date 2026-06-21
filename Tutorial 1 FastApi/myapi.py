from pprint import pprint

from fastapi import FastAPI, HTTPException, status, Path
from typing import Optional
from pydantic import BaseModel

app = FastAPI()

# base Pydantic Models
class User(BaseModel):
    name:str
    website:str
    age:int
    role:str

class UpdateUser(BaseModel):
    name:str | None
    website:str | None
    age:int | None
    role:str | None

users = {
    1:{
        "name":"josh",
        "website":"www.zerotoknowing.com",
        "age":28,
        "role":"developer"
    }
}

@app.get("/")
def root():
    return {"Welcome"}

@app.get("/users/{user_id}")
def get_user(user_id:int = Path(..., description="The id you want", gt=0, lt=100)):
    pprint(users)
    if user_id not in users:
        raise HTTPException(status_code=404, detail="User Not Found")
    return users[user_id]

@app.post("/users/{user_id}", status_code=status.HTTP_201_CREATED)
def create_user(user_id:int, user:User):
    # print(user)
    if user_id in users:
        raise HTTPException(status_code=400, detail="User already exists")
    users[user_id] = user.dict()
    return user

@app.put("/users/{user_id}")
def update_user(user_id:int, user:UpdateUser):
    if user_id not in users:
        raise HTTPException(status_code=404, detail="User is not here")
    current_user = users[user_id]

    if user.name is not None:
        current_user["name"] = user.name
    if user.website is not None:
        current_user["website"] = user.website
    if user.age is not None:
        current_user["age"] = user.age
    if user.role is not None:
        current_user["role"] = user.role

    return current_user


@app.delete("/users/{user_id}")
def delete_user(user_id:int):
    if user_id not in users:
        raise HTTPException(status_code=404, detail="User is not here")
    
    deleted_user = users.pop(user_id)
    return {"message":"User has been deleted.", "deleted_user":deleted_user}

@app.get("/users/search/")
def search_by_name(name:Optional[str] = None):
    print(name)
    if not name:
        return {"message":"Name parameter is required"}

    for user in users.values():
        if user["name"] == name:
            return user
    raise HTTPException(status_code=404, detail="User not found!")