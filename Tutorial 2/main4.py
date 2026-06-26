# connection_uri = "postgresql://postgres:ERohFjmI1P1Unchz@db.ljybraogjtthdiwdegaw.supabase.co:5432/postgres"
conn = "postgresql://postgres.ljybraogjtthdiwdegaw:ERohFjmI1P1Unchz@aws-1-us-west-2.pooler.supabase.com:6543/postgres"

from sqlmodel import SQLModel, Field, select
from typing import Optional

class Item(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name:str
    price:float
    is_offer:bool = False

from sqlmodel import create_engine, Session

engine = create_engine(conn, echo=True)

from fastapi import FastAPI
from contextlib import asynccontextmanager

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)

@asynccontextmanager
async def lifespan(app:FastAPI):
    create_db_and_tables()
    yield
    
app = FastAPI(lifespan=lifespan)

@app.post("/items/")
def create_item(item:Item):
    with Session(engine) as session:
        session.add(item)
        session.commit()
        session.refresh(item)
        return item
    
from typing import List
from sqlmodel import select

@app.get("/items/", response_model = List[Item])
def read_item():
    with Session(engine) as session:
        items = session.exec(select(Item)).all()
        return items