MYSQL_URL = "mysql+pymysql://sql3831456:KCSRTnNAgB@sql3.freesqldatabase.com:3306/sql3831456" 

from fastapi import FastAPI
from sqlmodel import SQLModel, Field, create_engine, Session, select
from typing import List, Optional
from contextlib import asynccontextmanager

engine = create_engine(MYSQL_URL, echo=True)

class Item(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    price: float
    is_offer:bool = False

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

@app.get("/items/", response_model = List[Item])
def read_item():
    with Session(engine) as session:
        items = session.exec(select(Item)).all()
        return items