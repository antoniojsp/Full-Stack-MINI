from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, computed_field
from db import engine, SessionLocal
from models import Base, Item
from typing import List
app = FastAPI()

Base.metadata.create_all(bind=engine)

class ItemList(BaseModel):
    name:str

class ItemSchema(BaseModel):
    name:str
    quantity: int
    price: float

class ItemResult(BaseModel):
    id:int
    name:str
    quantity:int
    verification:str = "Verificado"

    @computed_field
    @property
    def add(self) -> int:
        return self.quantity * 10

    class config:
        from_attributes = True

@app.get("/list/", response_model=List[ItemList])
def show_list():
    db = SessionLocal()
    item = db.query(Item).all()
    db.close()
    return item


@app.post("/items/")
def create_item(item: ItemSchema):
    db = SessionLocal()
    db_item = Item(name=item.name, quantity=item.quantity, price=item.price)
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    db.close()
    return db_item

@app.get("/items/{item_id}/", response_model=ItemResult)
def get_item(item_id:int):
    db = SessionLocal()
    item = db.query(Item).filter(Item.id == item_id).first()
    db.close()
    if not item:
        raise HTTPException(status_code=404,
                            detail="Item not found")
    return item

@app.put("/items/{item_id}/")
def update_item(item_id:int, item:ItemSchema):
    db = SessionLocal()
    db_item = db.query(Item).filter(Item.id == item_id).first()
    if not db_item:
        db.close()
        return {"error":"item not found"}
    
    db_item.name = item.name
    db_item.quantity = item.quantity
    db_item.price = item.price

    db.commit()
    db.refresh(db_item)
    db.close()
    return db_item

@app.delete("/items/{item_id}/")
def delete_item(item_id:int):
    db = SessionLocal()
    db_item = db.query(Item).filter(Item.id == item_id).first()
    if not db_item:
        db.close()
        return {"error":"item not found"}
    db.delete(db_item)
    db.commit()
    db.close()
    return {"message":"Item deleted succesfully"}