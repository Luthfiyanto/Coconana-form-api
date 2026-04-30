# Coconana API

A FastAPI-based backend service.

## Features

- FastAPI with async support
- CORS middleware configured
- Environment-based configuration
- Health check endpoint
- Auto-generated API documentation (Swagger UI & ReDoc)

## Project Structure

```
Coconana-api/
├── app/
│   ├── __init__.py
│   ├── main.py           # Main FastAPI application
│   └── core/
│       ├── __init__.py
│       └── config.py     # Application configuration
├── .env.example          # Example environment variables
├── .gitignore
├── requirements.txt
└── README.md
```

## Setup Instructions

### 1. Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment (Optional)

```bash
# Copy the example environment file
copy .env.example .env   # Windows
cp .env.example .env     # Linux/Mac

# Edit .env file with your settings
```

### 4. Run the Application

```bash
# Using uvicorn directly
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Or using Python
python -m uvicorn app.main:app --reload
```

## API Endpoints

- **Root**: `GET /` - Welcome message
- **Health Check**: `GET /api/health` - Health status
- **Swagger Docs**: `GET /api/docs` - Interactive API documentation
- **ReDoc**: `GET /api/redoc` - Alternative API documentation
- **OpenAPI Schema**: `GET /api/openapi.json` - OpenAPI schema

## Development

### Running Tests

```bash
# Install test dependencies
pip install pytest pytest-asyncio httpx

# Run tests
pytest
```

### Code Formatting

```bash
# Install formatting tools
pip install black isort flake8

# Format code
black app/
isort app/

# Lint code
flake8 app/
```

## License

MIT
