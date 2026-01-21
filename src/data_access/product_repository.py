from abc import ABC, abstractmethod
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete, update
from sqlalchemy.orm import selectinload
from src.models.product import Product
import uuid


class AbstractProductRepository(ABC):
    @abstractmethod
    async def add(self, product: Product) -> Product:
        pass

    @abstractmethod
    async def get_by_id(self, product_id: uuid.UUID) -> Optional[Product]:
        pass

    @abstractmethod
    async def get_by_name(self, name: str) -> Optional[Product]:
        pass

    @abstractmethod
    async def get_all(self) -> List[Product]:
        pass

    @abstractmethod
    async def update(self, product: Product) -> Product:
        pass

    @abstractmethod
    async def delete(self, product_id: uuid.UUID) -> bool:
        pass

    @abstractmethod
    async def exists(self, product_id: uuid.UUID) -> bool:
        pass

    @abstractmethod
    async def exists_by_name(self, name: str) -> bool:
        pass


class SQLAlchemyProductRepository(AbstractProductRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def add(self, product: Product) -> Product:
        self.session.add(product)
        await self.session.flush()
        await self.session.refresh(product)
        return product

    async def get_by_id(self, product_id: uuid.UUID) -> Optional[Product]:
        result = await self.session.execute(
            select(Product).where(Product.id == product_id)
        )
        return result.scalar_one_or_none()

    async def get_by_name(self, name: str) -> Optional[Product]:
        result = await self.session.execute(select(Product).where(Product.name == name))
        return result.scalar_one_or_none()

    async def get_all(self) -> List[Product]:
        result = await self.session.execute(
            select(Product).order_by(Product.created_at.desc())
        )
        return result.scalars().all()

    async def update(self, product: Product) -> Product:
        await self.session.merge(product)
        await self.session.flush()
        await self.session.refresh(product)
        return product

    async def delete(self, product_id: uuid.UUID) -> bool:
        result = await self.session.execute(
            delete(Product).where(Product.id == product_id)
        )
        await self.session.flush()
        return result.rowcount > 0

    async def exists(self, product_id: uuid.UUID) -> bool:
        result = await self.session.execute(
            select(Product.id).where(Product.id == product_id)
        )
        return result.scalar_one_or_none() is not None

    async def exists_by_name(self, name: str) -> bool:
        result = await self.session.execute(
            select(Product.id).where(Product.name == name)
        )
        return result.scalar_one_or_none() is not None
