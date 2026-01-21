import pytest
import httpx
from uuid import uuid4
import os
from typing import Dict, Any

# Test configuration
BASE_URL = f"http://localhost:{os.getenv('API_PORT', '8000')}"


class TestHealthEndpoint:
    @pytest.mark.asyncio
    async def test_health_check(self):
        """Test the health check endpoint"""
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{BASE_URL}/health")

            assert response.status_code == 200
            data = response.json()
            assert data["status"] == "healthy"
            assert "timestamp" in data
            assert data["version"] == "1.0.0"


class TestProductEndpoints:
    @pytest.fixture
    def sample_product_data(self) -> Dict[str, Any]:
        """Sample product data for testing"""
        return {
            "name": f"Test Product {uuid4()}",
            "description": "A test product for integration testing",
            "price": 99.99,
            "stock_quantity": 10,
        }

    @pytest.fixture
    def updated_product_data(self) -> Dict[str, Any]:
        """Sample updated product data"""
        return {
            "name": f"Updated Product {uuid4()}",
            "description": "An updated test product",
            "price": 149.99,
            "stock_quantity": 5,
        }

    @pytest.mark.asyncio
    async def test_create_product(self, sample_product_data):
        """Test creating a new product"""
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{BASE_URL}/products", json=sample_product_data
            )

            assert response.status_code == 201
            data = response.json()
            assert data["name"] == sample_product_data["name"]
            assert data["description"] == sample_product_data["description"]
            assert data["price"] == sample_product_data["price"]
            assert data["stock_quantity"] == sample_product_data["stock_quantity"]
            assert "id" in data
            assert "created_at" in data
            assert "updated_at" in data

            # Cleanup
            await client.delete(f"{BASE_URL}/products/{data['id']}")

    @pytest.mark.asyncio
    async def test_create_product_duplicate_name(self, sample_product_data):
        """Test creating a product with duplicate name should fail"""
        async with httpx.AsyncClient(timeout=30.0) as client:
            # Create first product
            response1 = await client.post(
                f"{BASE_URL}/products", json=sample_product_data
            )
            assert response1.status_code == 201
            product_id = response1.json()["id"]

            # Try to create second product with same name
            response2 = await client.post(
                f"{BASE_URL}/products", json=sample_product_data
            )
            assert response2.status_code == 409
            error_data = response2.json()
            assert error_data["error"] == "ProductAlreadyExists"

            # Cleanup
            await client.delete(f"{BASE_URL}/products/{product_id}")

    @pytest.mark.asyncio
    async def test_create_product_invalid_data(self):
        """Test creating a product with invalid data"""
        async with httpx.AsyncClient() as client:
            # Test with missing required fields
            invalid_data = {"description": "Product without name and price"}
            response = await client.post(f"{BASE_URL}/products", json=invalid_data)
            assert response.status_code == 422  # Validation error

            # Test with negative price
            invalid_data = {
                "name": "Invalid Product",
                "price": -10.99,
                "stock_quantity": 5,
            }
            response = await client.post(f"{BASE_URL}/products", json=invalid_data)
            assert response.status_code == 422

            # Test with negative stock quantity
            invalid_data = {
                "name": "Invalid Product",
                "price": 10.99,
                "stock_quantity": -5,
            }
            response = await client.post(f"{BASE_URL}/products", json=invalid_data)
            assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_get_product_by_id(self, sample_product_data):
        """Test getting a product by ID"""
        async with httpx.AsyncClient(timeout=30.0) as client:
            # Create product first
            create_response = await client.post(
                f"{BASE_URL}/products", json=sample_product_data
            )
            assert create_response.status_code == 201
            product_id = create_response.json()["id"]

            # Get product by ID
            response = await client.get(f"{BASE_URL}/products/{product_id}")
            assert response.status_code == 200
            data = response.json()
            assert data["id"] == product_id
            assert data["name"] == sample_product_data["name"]

            # Cleanup
            await client.delete(f"{BASE_URL}/products/{product_id}")

    @pytest.mark.asyncio
    async def test_get_product_not_found(self):
        """Test getting a non-existent product"""
        async with httpx.AsyncClient() as client:
            non_existent_id = str(uuid4())
            response = await client.get(f"{BASE_URL}/products/{non_existent_id}")
            assert response.status_code == 404
            error_data = response.json()
            assert error_data["error"] == "ProductNotFound"

    @pytest.mark.asyncio
    async def test_get_all_products(self, sample_product_data):
        """Test getting all products"""
        async with httpx.AsyncClient(timeout=30.0) as client:
            # Create a few products
            product_ids = []
            for i in range(3):
                product_data = {
                    "name": f"Test Product {i} {uuid4()}",
                    "description": f"Test product {i}",
                    "price": 99.99 + i,
                    "stock_quantity": 10 + i,
                }
                response = await client.post(f"{BASE_URL}/products", json=product_data)
                assert response.status_code == 201
                product_ids.append(response.json()["id"])

            # Get all products
            response = await client.get(f"{BASE_URL}/products")
            assert response.status_code == 200
            data = response.json()
            assert "products" in data
            assert "count" in data
            assert data["count"] >= len(product_ids)  # At least our products

            # Cleanup
            for product_id in product_ids:
                await client.delete(f"{BASE_URL}/products/{product_id}")

    @pytest.mark.asyncio
    async def test_update_product(self, sample_product_data, updated_product_data):
        """Test updating a product"""
        async with httpx.AsyncClient(timeout=30.0) as client:
            # Create product first
            create_response = await client.post(
                f"{BASE_URL}/products", json=sample_product_data
            )
            assert create_response.status_code == 201
            product_id = create_response.json()["id"]

            # Update product
            response = await client.put(
                f"{BASE_URL}/products/{product_id}", json=updated_product_data
            )
            assert response.status_code == 200
            data = response.json()
            assert data["id"] == product_id
            assert data["name"] == updated_product_data["name"]
            assert data["description"] == updated_product_data["description"]
            assert data["price"] == updated_product_data["price"]
            assert data["stock_quantity"] == updated_product_data["stock_quantity"]

            # Cleanup
            await client.delete(f"{BASE_URL}/products/{product_id}")

    @pytest.mark.asyncio
    async def test_update_product_not_found(self, updated_product_data):
        """Test updating a non-existent product"""
        async with httpx.AsyncClient() as client:
            non_existent_id = str(uuid4())
            response = await client.put(
                f"{BASE_URL}/products/{non_existent_id}", json=updated_product_data
            )
            assert response.status_code == 404
            error_data = response.json()
            assert error_data["error"] == "ProductNotFound"

    @pytest.mark.asyncio
    async def test_update_product_duplicate_name(self, sample_product_data):
        """Test updating a product with a duplicate name"""
        async with httpx.AsyncClient(timeout=30.0) as client:
            # Create two products
            response1 = await client.post(
                f"{BASE_URL}/products", json=sample_product_data
            )
            assert response1.status_code == 201
            product1_id = response1.json()["id"]

            product2_data = {
                "name": f"Second Product {uuid4()}",
                "description": "Second test product",
                "price": 49.99,
                "stock_quantity": 20,
            }
            response2 = await client.post(f"{BASE_URL}/products", json=product2_data)
            assert response2.status_code == 201
            product2_id = response2.json()["id"]

            # Try to update product2 with product1's name
            update_data = {"name": sample_product_data["name"]}
            response3 = await client.put(
                f"{BASE_URL}/products/{product2_id}", json=update_data
            )
            assert response3.status_code == 409
            error_data = response3.json()
            assert error_data["error"] == "ProductAlreadyExists"

            # Cleanup
            await client.delete(f"{BASE_URL}/products/{product1_id}")
            await client.delete(f"{BASE_URL}/products/{product2_id}")

    @pytest.mark.asyncio
    async def test_delete_product(self, sample_product_data):
        """Test deleting a product"""
        async with httpx.AsyncClient(timeout=30.0) as client:
            # Create product first
            create_response = await client.post(
                f"{BASE_URL}/products", json=sample_product_data
            )
            assert create_response.status_code == 201
            product_id = create_response.json()["id"]

            # Delete product
            response = await client.delete(f"{BASE_URL}/products/{product_id}")
            assert response.status_code == 204

            # Verify deletion
            response = await client.get(f"{BASE_URL}/products/{product_id}")
            assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_delete_product_not_found(self):
        """Test deleting a non-existent product"""
        async with httpx.AsyncClient() as client:
            non_existent_id = str(uuid4())
            response = await client.delete(f"{BASE_URL}/products/{non_existent_id}")
            assert response.status_code == 404
            error_data = response.json()
            assert error_data["error"] == "ProductNotFound"


class TestRootEndpoint:
    @pytest.mark.asyncio
    async def test_root_endpoint(self):
        """Test the root endpoint"""
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{BASE_URL}/")
            assert response.status_code == 200
            data = response.json()
            assert "message" in data
            assert "version" in data
            assert "docs" in data
            assert "health" in data
