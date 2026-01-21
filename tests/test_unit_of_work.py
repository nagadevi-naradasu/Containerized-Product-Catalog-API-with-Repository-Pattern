import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine

from src.data_access.unit_of_work import SQLAlchemyUnitOfWork
from src.data_access.product_repository import (
    AbstractProductRepository,
    SQLAlchemyProductRepository,
)
from src.models.product import Product, Base


@pytest.fixture
def db_url():
    return "sqlite+aiosqlite:///:memory:"


@pytest.fixture
async def unit_of_work(db_url):
    """Create a real unit of work for integration testing"""
    uow = SQLAlchemyUnitOfWork(db_url)
    await uow.create_tables()
    return uow


@pytest.fixture
def mock_uow():
    """Create a mock unit of work for unit testing"""
    with patch("src.data_access.unit_of_work.create_async_engine") as mock_engine:
        mock_session = AsyncMock(spec=AsyncSession)
        mock_session_factory = AsyncMock()
        mock_session_factory.return_value = mock_session

        uow = SQLAlchemyUnitOfWork("test://url")
        uow.SessionLocal = mock_session_factory
        return uow, mock_session


class TestSQLAlchemyUnitOfWork:
    @pytest.mark.asyncio
    async def test_context_manager(self, mock_uow):
        # Arrange
        uow, mock_session = mock_uow

        # Act
        async with uow as context_uow:
            # Assert
            assert context_uow == uow
            assert uow.session == mock_session
            assert isinstance(uow.products, SQLAlchemyProductRepository)
            assert uow.products.session == mock_session

    @pytest.mark.asyncio
    async def test_commit(self, mock_uow):
        # Arrange
        uow, mock_session = mock_uow
        mock_session.commit = AsyncMock()

        async with uow:
            # Act
            await uow.commit()

            # Assert
            mock_session.commit.assert_called_once()

    @pytest.mark.asyncio
    async def test_rollback(self, mock_uow):
        # Arrange
        uow, mock_session = mock_uow
        mock_session.rollback = AsyncMock()

        async with uow:
            # Act
            await uow.rollback()

            # Assert
            mock_session.rollback.assert_called_once()

    @pytest.mark.asyncio
    async def test_exit_with_exception_calls_rollback(self, mock_uow):
        # Arrange
        uow, mock_session = mock_uow
        mock_session.rollback = AsyncMock()
        mock_session.close = AsyncMock()

        # Act & Assert
        with pytest.raises(ValueError):
            async with uow:
                raise ValueError("Test exception")

        mock_session.rollback.assert_called_once()
        mock_session.close.assert_called_once()

    @pytest.mark.asyncio
    async def test_exit_without_exception_calls_close(self, mock_uow):
        # Arrange
        uow, mock_session = mock_uow
        mock_session.rollback = AsyncMock()
        mock_session.close = AsyncMock()

        # Act
        async with uow:
            pass

        # Assert
        mock_session.rollback.assert_not_called()
        mock_session.close.assert_called_once()

    @pytest.mark.asyncio
    async def test_create_tables(self, mock_uow):
        # Arrange
        uow, _ = mock_uow
        mock_conn = AsyncMock()
        mock_engine = AsyncMock()
        uow.engine = mock_engine

        with patch(
            "src.data_access.unit_of_work.Base.metadata.create_all"
        ) as mock_create_all:
            # Act
            await uow.create_tables()

            # Assert
            mock_engine.begin.assert_called_once()
            mock_create_all.assert_called_once()

    @pytest.mark.asyncio
    async def test_drop_tables(self, mock_uow):
        # Arrange
        uow, _ = mock_uow
        mock_conn = AsyncMock()
        mock_engine = AsyncMock()
        uow.engine = mock_engine

        with patch(
            "src.data_access.unit_of_work.Base.metadata.drop_all"
        ) as mock_drop_all:
            # Act
            await uow.drop_tables()

            # Assert
            mock_engine.begin.assert_called_once()
            mock_drop_all.assert_called_once()


class TestSQLAlchemyUnitOfWorkIntegration:
    """Integration tests with real in-memory database"""

    @pytest.mark.asyncio
    async def test_full_crud_cycle(self, unit_of_work):
        # Arrange
        product_id = uuid4()
        product = Product(
            id=product_id,
            name="Integration Test Product",
            description="Test Description",
            price=29.99,
            stock_quantity=5,
        )

        # Act & Assert - Create
        async with unit_of_work as uow:
            created_product = await uow.products.add(product)
            await uow.commit()

            assert created_product.id == product_id
            assert created_product.name == "Integration Test Product"

        # Act & Assert - Read by ID
        async with unit_of_work as uow:
            retrieved_product = await uow.products.get_by_id(product_id)

            assert retrieved_product is not None
            assert retrieved_product.id == product_id
            assert retrieved_product.name == "Integration Test Product"

        # Act & Assert - Update
        async with unit_of_work as uow:
            retrieved_product = await uow.products.get_by_id(product_id)
            retrieved_product.price = 39.99
            retrieved_product.stock_quantity = 10

            updated_product = await uow.products.update(retrieved_product)
            await uow.commit()

            assert updated_product.price == 39.99
            assert updated_product.stock_quantity == 10

        # Act & Assert - Get all
        async with unit_of_work as uow:
            all_products = await uow.products.get_all()

            assert len(all_products) == 1
            assert all_products[0].id == product_id

        # Act & Assert - Delete
        async with unit_of_work as uow:
            deleted = await uow.products.delete(product_id)
            await uow.commit()

            assert deleted is True

        # Act & Assert - Verify deletion
        async with unit_of_work as uow:
            deleted_product = await uow.products.get_by_id(product_id)

            assert deleted_product is None
