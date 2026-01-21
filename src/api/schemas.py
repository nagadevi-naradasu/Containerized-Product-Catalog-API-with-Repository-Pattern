from pydantic import BaseModel, Field, validator
from typing import Optional
from datetime import datetime
import uuid


class ProductCreate(BaseModel):
    name: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="Product name must be between 1 and 255 characters",
    )
    description: Optional[str] = Field(
        None, max_length=1000, description="Product description (optional)"
    )
    price: float = Field(..., gt=0, description="Price must be greater than 0")
    stock_quantity: int = Field(
        ..., ge=0, description="Stock quantity must be non-negative"
    )

    @validator("name")
    def name_must_not_be_empty(cls, v):
        if not v.strip():
            raise ValueError("Name cannot be empty or whitespace")
        return v.strip()

    class Config:
        schema_extra = {
            "example": {
                "name": "Laptop",
                "description": "High-performance laptop",
                "price": 1299.99,
                "stock_quantity": 50,
            }
        }


class ProductUpdate(BaseModel):
    name: Optional[str] = Field(
        None,
        min_length=1,
        max_length=255,
        description="Product name must be between 1 and 255 characters",
    )
    description: Optional[str] = Field(
        None, max_length=1000, description="Product description (optional)"
    )
    price: Optional[float] = Field(
        None, gt=0, description="Price must be greater than 0"
    )
    stock_quantity: Optional[int] = Field(
        None, ge=0, description="Stock quantity must be non-negative"
    )

    @validator("name")
    def name_must_not_be_empty(cls, v):
        if v is not None and not v.strip():
            raise ValueError("Name cannot be empty or whitespace")
        return v.strip() if v else v

    class Config:
        schema_extra = {
            "example": {
                "name": "Laptop Pro",
                "description": "High-performance laptop with upgraded specs",
                "price": 1499.99,
                "stock_quantity": 30,
            }
        }


class ProductResponse(BaseModel):
    id: str
    name: str
    description: Optional[str]
    price: float
    stock_quantity: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
        schema_extra = {
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174000",
                "name": "Laptop",
                "description": "High-performance laptop",
                "price": 1299.99,
                "stock_quantity": 50,
                "created_at": "2023-01-01T00:00:00",
                "updated_at": "2023-01-01T00:00:00",
            }
        }


class ProductListResponse(BaseModel):
    products: list[ProductResponse]
    count: int

    class Config:
        schema_extra = {
            "example": {
                "products": [
                    {
                        "id": "123e4567-e89b-12d3-a456-426614174000",
                        "name": "Laptop",
                        "description": "High-performance laptop",
                        "price": 1299.99,
                        "stock_quantity": 50,
                        "created_at": "2023-01-01T00:00:00",
                        "updated_at": "2023-01-01T00:00:00",
                    }
                ],
                "count": 1,
            }
        }


class ErrorResponse(BaseModel):
    error: str
    message: str
    details: Optional[dict] = None

    class Config:
        schema_extra = {
            "example": {
                "error": "ValidationError",
                "message": "Invalid input data",
                "details": {"name": "Name is required"},
            }
        }


class HealthResponse(BaseModel):
    status: str
    timestamp: datetime
    version: str = "1.0.0"

    class Config:
        schema_extra = {
            "example": {
                "status": "healthy",
                "timestamp": "2023-01-01T00:00:00",
                "version": "1.0.0",
            }
        }
