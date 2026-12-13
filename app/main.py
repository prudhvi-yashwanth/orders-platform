from fastapi import FastAPI
from pydantic import BaseModel

class Order(BaseModel):
    item: str
    qty: int

app = FastAPI()

orders = []

@app.get("/health")
async def health():
    return {"status": "OK"}

@app.get("/orders")
async def list_orders():
    return orders

@app.post("/orders")
async def create_order(order: Order):
    order_data = {
        "id": len(orders) + 1,
        **order.model_dump()
    }

    orders.append(order_data)
    return order_data
