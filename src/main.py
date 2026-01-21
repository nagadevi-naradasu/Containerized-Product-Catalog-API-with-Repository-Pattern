from fastapi import FastAPI, HTTPException, Request, status
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging
from datetime import datetime
from uuid import UUID

from src.config.settings import DatabaseSettings, APISettings
from src.data_access.unit_of_work import SQLAlchemyUnitOfWork
from src.services.product_service import (
    ProductService,
    ProductNotFoundError,
    ProductAlreadyExistsError,
)
from src.api.schemas import (
    ProductCreate,
    ProductUpdate,
    ProductResponse,
    ProductListResponse,
    ErrorResponse,
    HealthResponse,
)
from src.models.product import Base

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# Global variables for application state
product_service: ProductService = None
uow: SQLAlchemyUnitOfWork = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    global product_service, uow

    logger.info("Starting up Product Catalog API...")

    # Initialize database and unit of work
    uow = SQLAlchemyUnitOfWork(DatabaseSettings.get_database_url())

    # Create tables
    await uow.create_tables()
    logger.info("Database tables created successfully")

    # Initialize product service
    product_service = ProductService(uow)

    logger.info("Product Catalog API started successfully")
    yield

    # Shutdown
    logger.info("Shutting down Product Catalog API...")


# Create FastAPI application
app = FastAPI(
    title="Product Catalog API",
    description="A robust RESTful API for managing product catalog with Repository Pattern and Unit of Work",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Exception handlers
@app.exception_handler(ProductNotFoundError)
async def product_not_found_handler(request: Request, exc: ProductNotFoundError):
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content=ErrorResponse(error="ProductNotFound", message=str(exc)).dict(),
    )


@app.exception_handler(ProductAlreadyExistsError)
async def product_already_exists_handler(
    request: Request, exc: ProductAlreadyExistsError
):
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content=ErrorResponse(error="ProductAlreadyExists", message=str(exc)).dict(),
    )


@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content=ErrorResponse(error="ValidationError", message=str(exc)).dict(),
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unexpected error: {exc}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=ErrorResponse(
            error="InternalServerError", message="An unexpected error occurred"
        ).dict(),
    )


# Health check endpoint
@app.get("/health", response_model=HealthResponse, tags="Health")
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy", timestamp=datetime.utcnow(), version="1.0.0"
    )


# Product endpoints
@app.post(
    "/products",
    response_model=ProductResponse,
    status_code=status.HTTP_201_CREATED,
    tags="Products",
)
async def create_product(product_data: ProductCreate):
    """Create a new product"""
    try:
        product = await product_service.create_product(product_data)
        return ProductResponse(**product.to_dict())
    except ProductAlreadyExistsError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))


@app.get("/products", response_model=ProductListResponse, tags="Products")
async def get_all_products():
    """Get all products"""
    products = await product_service.get_all_products()
    product_list = [ProductResponse(**product.to_dict()) for product in products]
    return ProductListResponse(products=product_list, count=len(product_list))


@app.get("/products/{product_id}", response_model=ProductResponse, tags="Products")
async def get_product(product_id: UUID):
    """Get a product by ID"""
    try:
        product = await product_service.get_product_by_id(product_id)
        return ProductResponse(**product.to_dict())
    except ProductNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@app.put("/products/{product_id}", response_model=ProductResponse, tags="Products")
async def update_product(product_id: UUID, update_data: ProductUpdate):
    """Update a product"""
    try:
        product = await product_service.update_product(product_id, update_data)
        return ProductResponse(**product.to_dict())
    except ProductNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except ProductAlreadyExistsError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))


@app.delete(
    "/products/{product_id}", status_code=status.HTTP_204_NO_CONTENT, tags="Products"
)
async def delete_product(product_id: UUID):
    """Delete a product"""
    try:
        await product_service.delete_product(product_id)
    except ProductNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


# Root endpoint
@app.get("/", tags="Root")
async def root():
    """Root endpoint"""
    return {
        "message": "Product Catalog API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health",
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "src.main:app",
        host=APISettings.get_host(),
        port=APISettings.get_port(),
        reload=APISettings.is_debug(),
    )
