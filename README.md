# AI-Powered Medical Prescription Digitizer Backend

A production-ready FastAPI backend system for processing handwritten prescription images, extracting medical information using OCR, and managing healthcare data with HIPAA-compliant security measures.

## Features

- 🔐 **Secure Authentication**: JWT-based authentication with bcrypt password hashing
- 👥 **Role-Based Access Control**: Support for ASHA Workers, Supervisors, and Admins
- 📸 **OCR Integration**: Sarvome AI OCR API integration for prescription text extraction
- 💊 **Medical Entity Extraction**: Regex-based parsing for medicines, dosages, and frequencies
- 📱 **Offline Sync**: Batch synchronization for offline-first mobile applications
- 🗄️ **PostgreSQL Database**: SQLAlchemy ORM with proper relationships and migrations
- 📝 **Structured Logging**: JSON-formatted logs with sensitive data filtering
- 🐳 **Docker Ready**: Containerized deployment with Docker Compose
- 📚 **API Documentation**: Auto-generated OpenAPI/Swagger documentation

## Project Structure

```
prescription-digitizer-backend/
├── app/
│   ├── api/              # API route handlers
│   ├── models/           # SQLAlchemy database models
│   ├── schemas/          # Pydantic validation schemas
│   ├── security/         # Authentication and authorization
│   ├── services/         # Business logic layer
│   ├── utils/            # Configuration, logging, database
│   └── main.py           # FastAPI application entry point
├── tests/                # Test suite
├── pyproject.toml        # Python dependencies
├── Dockerfile            # Docker container configuration
├── docker-compose.yml    # Multi-container orchestration
└── .env.example          # Environment variable template

```

## Quick Start

### Prerequisites

- Python 3.11+
- PostgreSQL 14+
- Docker & Docker Compose (optional)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd prescription-digitizer-backend
   ```

2. **Install dependencies**
   ```bash
   pip install poetry
   poetry install
   ```

3. **Configure environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

4. **Run database migrations**
   ```bash
   poetry run alembic upgrade head
   ```

5. **Start the server**
   ```bash
   poetry run uvicorn app.main:app --reload
   ```

The API will be available at `http://localhost:8000`

### Docker Deployment

```bash
docker-compose up -d
```

## API Endpoints

### Authentication
- `POST /api/v1/auth/register` - User registration
- `POST /api/v1/auth/login` - User login
- `POST /api/v1/auth/refresh` - Token refresh
- `POST /api/v1/auth/logout` - User logout

### Prescriptions
- `POST /api/v1/prescriptions/upload` - Upload prescription image
- `GET /api/v1/prescriptions/{id}` - Get prescription details
- `GET /api/v1/prescriptions/` - List prescriptions
- `PUT /api/v1/prescriptions/{id}` - Update prescription
- `DELETE /api/v1/prescriptions/{id}` - Delete prescription

### Offline Sync
- `POST /api/v1/sync/prescriptions` - Batch sync offline prescriptions
- `GET /api/v1/sync/status/{batch_id}` - Get sync status

### Patients
- `POST /api/v1/patients/` - Create patient
- `GET /api/v1/patients/{id}` - Get patient details
- `GET /api/v1/patients/` - List patients
- `PUT /api/v1/patients/{id}` - Update patient

### Health & Monitoring
- `GET /health` - Health check
- `GET /metrics` - Metrics endpoint

## Configuration

Key environment variables:

```env
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/prescription_db

# JWT
JWT_SECRET_KEY=your-secret-key-here
ACCESS_TOKEN_EXPIRE_MINUTES=60

# OCR Service
SARVOME_API_URL=https://api.sarvome.ai/ocr
SARVOME_API_TOKEN=your-api-token-here

# Application
DEBUG=false
LOG_LEVEL=INFO
CORS_ORIGINS=["http://localhost:3000"]
```

## Testing

Run the test suite:

```bash
poetry run pytest
```

Run with coverage:

```bash
poetry run pytest --cov=app --cov-report=html
```

## Security Features

- JWT token-based authentication
- Bcrypt password hashing (cost factor 12)
- Role-based access control (RBAC)
- Input validation and sanitization
- SQL injection prevention
- CORS configuration
- HTTPS enforcement in production
- Sensitive data filtering in logs

## Architecture

The system follows a layered architecture:

1. **API Layer**: FastAPI routes handling HTTP requests
2. **Service Layer**: Business logic for OCR, parsing, sync
3. **Data Layer**: SQLAlchemy models and Pydantic schemas
4. **Security Layer**: JWT handling, password hashing, RBAC
5. **Utilities**: Configuration, logging, database management

## Development

### Code Quality

```bash
# Format code
poetry run black app tests

# Lint code
poetry run ruff check app tests

# Type checking
poetry run mypy app
```

### Database Migrations

```bash
# Create new migration
poetry run alembic revision --autogenerate -m "description"

# Apply migrations
poetry run alembic upgrade head

# Rollback migration
poetry run alembic downgrade -1
```

## Deployment

### Cloud Deployment

The application is ready for deployment on:
- AWS (ECS, EC2, or App Runner)
- Azure (Container Instances or App Service)
- DigitalOcean (App Platform or Droplets)
- Google Cloud (Cloud Run or GKE)

### Production Checklist

- [ ] Set strong JWT_SECRET_KEY
- [ ] Configure DATABASE_URL for production database
- [ ] Set DEBUG=false
- [ ] Configure CORS_ORIGINS with actual frontend URLs
- [ ] Set up SSL/TLS certificates
- [ ] Configure log aggregation
- [ ] Set up monitoring and alerting
- [ ] Configure backup strategy
- [ ] Review and test security settings

## License

[Your License Here]

## Support

For issues and questions, please open an issue on GitHub or contact the development team.
