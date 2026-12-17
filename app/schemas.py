from pydantic import BaseModel, ConfigDict


class ProductCreate(BaseModel):
    name: str
    category: str


class ProductUpdate(BaseModel):
    name: str
    category: str


class ProductResponse(BaseModel):
    id: int
    name: str
    category: str

    model_config = ConfigDict(from_attributes=True)