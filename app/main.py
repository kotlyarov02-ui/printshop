from fastapi import FastAPI, HTTPException, Query, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import Annotated

from app.database import get_db
from app.models import Product as ProductModel
from app.schemas import ProductCreate, ProductUpdate, ProductResponse

app = FastAPI(
    title="PrintShop API", 
    description="Backend for printing company", 
    version="0.1.0"
    )



class ProductCreate(BaseModel):
    name: str
    category: str


@app.get("/api/v1/health")
def health_check() -> dict:
    return { 
        "status": "ok",
        "service": "printshop-api", 
    }



products_list = [
    {"id": 1, "name": "Визитки", "category": "Полиграфия", "internal_cost": 150},
    {"id": 2, "name": "Листовки", "category": "Полиграфия"},
    {"id": 3, "name": "Буклеты", "category": "Полиграфия"}
]

# ВЫВЕСТИ ВСЕ ПРОДУКТЫ
@app.get("/api/v1/products", response_model=list[ProductResponse])
async def get_products_list(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(ProductModel))
    products = result.scalars().all()

    return products

# ВЫВЕСТИ ПРОДУКТ ПОД КОНКРЕТНЫМ НОМЕРОМ
@app.get("/api/v1/products/{product_id}", response_model=ProductResponse)
async def get_product(product_id: int, db: AsyncSession = Depends(get_db)) -> ProductResponse:
    result = await db.execute(select(ProductModel).where(ProductModel.id == product_id))
    product = result.scalar_one_or_none()

    if product is None:
        raise HTTPException( # Ошибка 404
            status_code=404,
            detail="Product not found"
        )
    
    return product

# СОЗДАТЬ НОВЫЙ ПРОДУКТ
@app.post("/api/v1/products", status_code=201, response_model=ProductResponse)
def create_product(data: ProductCreate):
    new_id = max((product["id"] for product in products_list), default=0) + 1 # генерация нового id (max(id)+1)

    new_product = ProductResponse(
        id=new_id, 
        name=data.name, 
        category=data.category
        )
    products_list.append(new_product.model_dump())
    return new_product

@app.delete("/api/v1/products/{product_id}")
async def delete_product(
    product_id: int,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(ProductModel).where(ProductModel.id == product_id))
    product = result.scalar_one_or_none()

    if product is None:
        raise HTTPException( # Ошибка 404
            status_code=404,
            detail="Product not found"
        )
    await db.delete(product)
    await db.commit()

    return {"message": "Product deleted successfully"}

@app.put("/api/v1/products/{product_id}", response_model=ProductResponse)
async def update_product(
    product_id: int,
    product_data: ProductUpdate,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(ProductModel).where(ProductModel.id == product_id))
    product = result.scalar_one_or_none()

    if product is None:
        raise HTTPException( # Ошибка 404
            status_code=404,
            detail="Product not found"
        )

    for field, value in product_data.model_dump().items():
        setattr(product, field, value)
    await db.commit()

    return product