import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4
from sqlalchemy.ext.asyncio import AsyncSession

from src.data_access.product_repository import SQLAlchemyProductRepository
from src.models.product import Product


@pytest.fixture
def mock_session():
    session = AsyncMock(spec=AsyncSession)
    return session


@pytest.fixture
def product_repo(mock_session):
    return SQLAlchemyProductRepository(mock_session)


@pytest.fixture
def sample_product():
    return Product(
        id=uuid4(),
        name="Test Product",
        description="Test Description",
        price=99.99,
        stock_quantity=10,
    )


class TestSQLAlchemyProductRepository:
    @pytest.mark.asyncio
    async def test_add_product(self, product_repo, mock_session, sample_product):
        # Arrange
        mock_session.add = AsyncMock()
        mock_session.flush = AsyncMock()
        mock_session.refresh = AsyncMock()

        # Act
        result = await product_repo.add(sample_product)

        # Assert
        mock_session.add.assert_called_once_with(sample_product)
        mock_session.flush.assert_called_once()
        mock_session.refresh.assert_called_once_with(sample_product)
        assert result == sample_product

    @pytest.mark.asyncio
    async def test_get_by_id_found(self, product_repo, mock_session, sample_product):
        # Arrange
        mock_result = AsyncMock()
        mock_result.scalar_one_or_none.return_value = sample_product
        mock_session.execute.return_value = mock_result

        # Act
        result = await product_repo.get_by_id(sample_product.id)

        # Assert
        assert result == sample_product
        mock_session.execute.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_by_id_not_found(self, product_repo, mock_session):
        # Arrange
        mock_result = AsyncMock()
        mock_result.scalar_one_or_none.return_value = None
        mock_session.execute.return_value = mock_result

        # Act
        result = await product_repo.get_by_id(uuid4())

        # Assert
        assert result is None

    @pytest.mark.asyncio
    async def test_get_by_name_found(self, product_repo, mock_session, sample_product):
        # Arrange
        mock_result = AsyncMock()
        mock_result.scalar_one_or_none.return_value = sample_product
        mock_session.execute.return_value = mock_result

        # Act
        result = await product_repo.get_by_name(sample_product.name)

        # Assert
        assert result == sample_product

    @pytest.mark.asyncio
    async def test_get_all(self, product_repo, mock_session, sample_product):
        # Arrange
        mock_result = AsyncMock()
        mock_result.scalars.return_value.all.return_value = [sample_product]
        mock_session.execute.return_value = mock_result

        # Act
        result = await product_repo.get_all()

        # Assert
        assert result == [sample_product]

    @pytest.mark.asyncio
    async def test_update_product(self, product_repo, mock_session, sample_product):
        # Arrange
        mock_session.merge = AsyncMock()
        mock_session.flush = AsyncMock()
        mock_session.refresh = AsyncMock()

        # Act
        result = await product_repo.update(sample_product)

        # Assert
        mock_session.merge.assert_called_once_with(sample_product)
        mock_session.flush.assert_called_once()
        mock_session.refresh.assert_called_once_with(sample_product)
        assert result == sample_product

    @pytest.mark.asyncio
    async def test_delete_product_success(self, product_repo, mock_session):
        # Arrange
        product_id = uuid4()
        mock_result = AsyncMock()
        mock_result.rowcount = 1
        mock_session.execute.return_value = mock_result
        mock_session.flush = AsyncMock()

        # Act
        result = await product_repo.delete(product_id)

        # Assert
        assert result is True
        mock_session.execute.assert_called_once()
        mock_session.flush.assert_called_once()

    @pytest.mark.asyncio
    async def test_delete_product_not_found(self, product_repo, mock_session):
        # Arrange
        product_id = uuid4()
        mock_result = AsyncMock()
        mock_result.rowcount = 0
        mock_session.execute.return_value = mock_result
        mock_session.flush = AsyncMock()

        # Act
        result = await product_repo.delete(product_id)

        # Assert
        assert result is False

    @pytest.mark.asyncio
    async def test_exists_true(self, product_repo, mock_session):
        # Arrange
        product_id = uuid4()
        mock_result = AsyncMock()
        mock_result.scalar_one_or_none.return_value = product_id
        mock_session.execute.return_value = mock_result

        # Act
        result = await product_repo.exists(product_id)

        # Assert
        assert result is True

    @pytest.mark.asyncio
    async def test_exists_false(self, product_repo, mock_session):
        # Arrange
        product_id = uuid4()
        mock_result = AsyncMock()
        mock_result.scalar_one_or_none.return_value = None
        mock_session.execute.return_value = mock_result

        # Act
        result = await product_repo.exists(product_id)

        # Assert
        assert result is False

    @pytest.mark.asyncio
    async def test_exists_by_name_true(self, product_repo, mock_session):
        # Arrange
        product_id = uuid4()
        mock_result = AsyncMock()
        mock_result.scalar_one_or_none.return_value = product_id
        mock_session.execute.return_value = mock_result

        # Act
        result = await product_repo.exists_by_name("Test Product")

        # Assert
        assert result is True

    @pytest.mark.asyncio
    async def test_exists_by_name_false(self, product_repo, mock_session):
        # Arrange
        mock_result = AsyncMock()
        mock_result.scalar_one_or_none.return_value = None
        mock_session.execute.return_value = mock_result

        # Act
        result = await product_repo.exists_by_name("Non-existent Product")

        # Assert
        assert result is False
