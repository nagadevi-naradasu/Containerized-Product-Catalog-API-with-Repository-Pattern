from typing import List, Optional
from uuid import UUID
from src.data_access.unit_of_work import AbstractUnitOfWork
from src.models.product import Product
from src.api.schemas import ProductCreate, ProductUpdate
from decimal import Decimal


class ProductServiceError(Exception):
    pass


class ProductNotFoundError(ProductServiceError):
    pass


class ProductAlreadyExistsError(ProductServiceError):
    pass


class ProductService:
    def __init__(self, uow: AbstractUnitOfWork):
        self.uow = uow

    async def create_product(self, product_data: ProductCreate) -> Product:
        async with self.uow as uow:
            # Check if product with same name already exists
            if await uow.products.exists_by_name(product_data.name):
                raise ProductAlreadyExistsError(
                    f"Product with name '{product_data.name}' already exists"
                )

            # Create new product
            product = Product(
                name=product_data.name,
                description=product_data.description,
                price=Decimal(str(product_data.price)),
                stock_quantity=product_data.stock_quantity,
            )

            created_product = await uow.products.add(product)
            await uow.commit()
            return created_product

    async def get_product_by_id(self, product_id: UUID) -> Product:
        async with self.uow as uow:
            product = await uow.products.get_by_id(product_id)
            if not product:
                raise ProductNotFoundError(f"Product with ID {product_id} not found")
            return product

    async def get_product_by_name(self, name: str) -> Optional[Product]:
        async with self.uow as uow:
            return await uow.products.get_by_name(name)

    async def get_all_products(self) -> List[Product]:
        async with self.uow as uow:
            return await uow.products.get_all()

    async def update_product(
        self, product_id: UUID, update_data: ProductUpdate
    ) -> Product:
        async with self.uow as uow:
            # Check if product exists
            product = await uow.products.get_by_id(product_id)
            if not product:
                raise ProductNotFoundError(f"Product with ID {product_id} not found")

            # Check if name is being updated and if new name already exists
            if update_data.name and update_data.name != product.name:
                if await uow.products.exists_by_name(update_data.name):
                    raise ProductAlreadyExistsError(
                        f"Product with name '{update_data.name}' already exists"
                    )

            # Update fields
            if update_data.name is not None:
                product.name = update_data.name
            if update_data.description is not None:
                product.description = update_data.description
            if update_data.price is not None:
                product.price = Decimal(str(update_data.price))
            if update_data.stock_quantity is not None:
                product.stock_quantity = update_data.stock_quantity

            updated_product = await uow.products.update(product)
            await uow.commit()
            return updated_product

    async def delete_product(self, product_id: UUID) -> bool:
        async with self.uow as uow:
            # Check if product exists
            if not await uow.products.exists(product_id):
                raise ProductNotFoundError(f"Product with ID {product_id} not found")

            deleted = await uow.products.delete(product_id)
            await uow.commit()
            return deleted

    async def product_exists(self, product_id: UUID) -> bool:
        async with self.uow as uow:
            return await uow.products.exists(product_id)

    async def get_products_count(self) -> int:
        async with self.uow as uow:
            products = await uow.products.get_all()
            return len(products)
