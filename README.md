# Containerized Product Catalog API with Repository Pattern

A robust and scalable RESTful API for managing product catalogs, built with FastAPI, PostgreSQL, and following clean architecture principles with Repository Pattern and Unit of Work pattern.

## 🚀 Features

- **RESTful API**: Complete CRUD operations for product management
- **Repository Pattern**: Clean separation of concerns between business logic and data access
- **Unit of Work Pattern**: Transaction management and data consistency
- **Asynchronous Operations**: Non-blocking database interactions with SQLAlchemy
- **Input Validation**: Comprehensive request validation using Pydantic
- **Error Handling**: Structured error responses with appropriate HTTP status codes
- **Containerized**: Docker and Docker Compose for easy deployment
- **Health Check**: Monitoring endpoint for service health
- **Comprehensive Testing**: Unit tests and integration tests
- **API Documentation**: Auto-generated OpenAPI/Swagger documentation

## 📋 Requirements

- Docker and Docker Compose
- Python 3.11+ (for local development)
- PostgreSQL (if running locally without Docker)

## 🛠️ Technology Stack

- **API Framework**: FastAPI 0.104.1
- **Database**: PostgreSQL 15
- **ORM**: SQLAlchemy 2.0.23 (async)
- **Validation**: Pydantic 2.5.0
- **Containerization**: Docker & Docker Compose
- **Testing**: Pytest, httpx
- **Database Driver**: asyncpg

## 📁 Project Structure

```
product-catalog-api/
├── src/
│   ├── api/
│   │   ├── __init__.py
│   │   └── schemas.py              # Pydantic models for request/response
│   ├── config/
│   │   ├── __init__.py
│   │   └── settings.py             # Configuration settings
│   ├── data_access/
│   │   ├── __init__.py
│   │   ├── product_repository.py   # Repository pattern implementation
│   │   └── unit_of_work.py         # Unit of Work pattern
│   ├── models/
│   │   ├── __init__.py
│   │   └── product.py              # SQLAlchemy models
│   ├── services/
│   │   ├── __init__.py
│   │   └── product_service.py       # Business logic layer
│   └── main.py                     # FastAPI application entry point
├── tests/
│   ├── __init__.py
│   ├── test_api.py                 # Integration tests
│   ├── test_repository.py          # Unit tests for repository
│   └── test_unit_of_work.py        # Unit tests for unit of work
├── scripts/
│   └── init-db.sql                 # Database initialization script
├── Dockerfile                      # Multi-stage Docker build
├── docker-compose.yml              # Service orchestration
├── requirements.txt                # Python dependencies
├── pytest.ini                      # Pytest configuration
├── .env.example                    # Environment variables template
└── README.md                       # This file
```

## 🚀 Quick Start

### Using Docker Compose (Recommended)

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd product-catalog-api
   ```

2. **Create environment file**:
   ```bash
   cp .env.example .env
   ```
   Edit `.env` with your preferred settings (defaults work out of the box).

3. **Start the services**:
   ```bash
   docker-compose up -d
   ```

4. **Verify the API is running**:
   ```bash
   curl http://localhost:8000/health
   ```
   Expected response:
   ```json
   {
     "status": "healthy",
     "timestamp": "2023-01-01T00:00:00",
     "version": "1.0.0"
   }
   ```

5. **Access API Documentation**:
   - Swagger UI: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc

### Local Development

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up PostgreSQL**:
   ```bash
   # Create database
   createdb productdb
   
   # Create user (optional)
   createuser user
   ```

3. **Configure environment**:
   ```bash
   cp .env.example .env
   # Edit .env with your database connection details
   ```

4. **Run the application**:
   ```bash
   python src/main.py
   ```

## 📚 API Documentation

### Base URL
```
http://localhost:8000
```

### Endpoints

#### Health Check
- **GET** `/health`
- Returns service health status
- **Response**: `HealthResponse`

#### Products
- **GET** `/products`
  - Get all products
  - **Response**: `ProductListResponse`

- **POST** `/products`
  - Create a new product
  - **Request Body**: `ProductCreate`
  - **Response**: `ProductResponse` (201 Created)

- **GET** `/products/{product_id}`
  - Get product by ID
  - **Response**: `ProductResponse`

- **PUT** `/products/{product_id}`
  - Update product
  - **Request Body**: `ProductUpdate`
  - **Response**: `ProductResponse`

- **DELETE** `/products/{product_id}`
  - Delete product
  - **Response**: 204 No Content

### Data Models

#### ProductCreate
```json
{
  "name": "string (1-255 chars, required)",
  "description": "string (optional, max 1000 chars)",
  "price": "number (> 0, required)",
  "stock_quantity": "integer (>= 0, required)"
}
```

#### ProductUpdate
```json
{
  "name": "string (1-255 chars, optional)",
  "description": "string (optional, max 1000 chars)",
  "price": "number (> 0, optional)",
  "stock_quantity": "integer (>= 0, optional)"
}
```

#### ProductResponse
```json
{
  "id": "string (UUID)",
  "name": "string",
  "description": "string or null",
  "price": "number",
  "stock_quantity": "integer",
  "created_at": "datetime (ISO 8601)",
  "updated_at": "datetime (ISO 8601)"
}
```

## 🧪 Testing

### Running Tests

1. **Unit Tests** (Repository and Unit of Work):
   ```bash
   pytest tests/test_repository.py tests/test_unit_of_work.py -v
   ```

2. **Integration Tests** (API endpoints):
   ```bash
   # Start services first
   docker-compose up -d
   
   # Run integration tests
   pytest tests/test_api.py -v
   ```

3. **All Tests**:
   ```bash
   pytest -v
   ```

### Test Coverage

- **Unit Tests**: Test Repository and Unit of Work patterns in isolation
- **Integration Tests**: Test all API endpoints with real database
- **Error Scenarios**: Test validation, not found, and conflict cases

## 🏗️ Architecture

### Repository Pattern
The Repository Pattern abstracts data access logic, providing a clean interface between the service layer and database operations.

```python
# Abstract interface
class AbstractProductRepository(ABC):
    @abstractmethod
    async def add(self, product: Product) -> Product: ...
    @abstractmethod
    async def get_by_id(self, product_id: UUID) -> Optional[Product]: ...
    # ... other methods

# Concrete implementation
class SQLAlchemyProductRepository(AbstractProductRepository):
    def __init__(self, session: AsyncSession):
        self.session = session
    # ... implementation
```

### Unit of Work Pattern
The Unit of Work pattern manages transactions and ensures data consistency across multiple operations.

```python
class AbstractUnitOfWork(ABC):
    products: AbstractProductRepository

    @abstractmethod
    async def __aenter__(self): ...
    @abstractmethod
    async def __aexit__(self, *args): ...
    @abstractmethod
    async def commit(self): ...
    @abstractmethod
    async def rollback(self): ...
```

### Service Layer
Business logic is encapsulated in service classes, which use repositories for data access.

```python
class ProductService:
    def __init__(self, uow: AbstractUnitOfWork):
        self.uow = uow
    
    async def create_product(self, product_data: ProductCreate) -> Product:
        async with self.uow as uow:
            # Business logic and validation
            # Data operations through repository
            # Transaction management
```

## 🔧 Configuration

### Environment Variables

Create a `.env` file based on `.env.example`:

```bash
# Database Configuration
DB_NAME=productdb
DB_USER=user
DB_PASSWORD=password
DB_PORT=5432

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
API_DEBUG=false
```

### Docker Configuration

The application uses a multi-stage Docker build for optimization:

1. **Builder Stage**: Installs dependencies and builds virtual environment
2. **Runtime Stage**: Copies only necessary files for production

## 📊 Error Handling

The API provides structured error responses:

```json
{
  "error": "ErrorType",
  "message": "Human-readable error message",
  "details": { ... }  // Optional additional details
}
```

### Common Error Types

- **ValidationError** (400): Invalid request data
- **ProductNotFound** (404): Product does not exist
- **ProductAlreadyExists** (409): Product name already exists
- **InternalServerError** (500): Unexpected server error

## 🚀 Deployment

### Production Deployment

1. **Build and push Docker image**:
   ```bash
   docker build -t your-registry/product-catalog-api:latest .
   docker push your-registry/product-catalog-api:latest
   ```

2. **Update docker-compose.yml** for production:
   - Remove volume mounts for development
   - Use proper environment variables
   - Add resource limits
   - Configure proper networking

3. **Deploy with Docker Compose**:
   ```bash
   docker-compose -f docker-compose.prod.yml up -d
   ```

### Scaling Considerations

- **Database**: Use managed PostgreSQL service (AWS RDS, etc.)
- **Load Balancing**: Add reverse proxy (nginx, traefik)
- **Monitoring**: Add health checks and metrics
- **Caching**: Consider Redis for caching (commented in docker-compose.yml)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

## 📝 Development Notes

### Database Migrations

For this project, SQLAlchemy automatically creates tables on startup. For production, consider using Alembic for database migrations.

### Performance Optimizations

- Database indexes on frequently queried fields
- Connection pooling configuration
- Query optimization for large datasets
- Caching layer for read-heavy operations

### Security Considerations

- Input validation and sanitization
- SQL injection prevention through ORM
- Rate limiting (can be added with middleware)
- Authentication/authorization (future enhancement)

## 🐛 Troubleshooting

### Common Issues

1. **Database Connection Error**:
   - Verify PostgreSQL is running
   - Check connection string in `.env`
   - Ensure database exists

2. **Docker Build Issues**:
   - Clear Docker cache: `docker system prune -a`
   - Check for syntax errors in Dockerfile

3. **Test Failures**:
   - Ensure services are running for integration tests
   - Check test database configuration
   - Verify API endpoints are accessible

### Logs

View application logs:
```bash
docker-compose logs app
```

View database logs:
```bash
docker-compose logs db
```

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- FastAPI team for the excellent framework
- SQLAlchemy developers for the powerful ORM
- Docker team for containerization technology
- The Python community for amazing libraries and tools