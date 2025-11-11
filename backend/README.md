# URL Shortener Backend API

FastAPI backend for URL shortening service with Base 62 encoding.

## Quick Start

1. **Install dependencies:**
```bash
pip install -r requirements.txt
```

2. **Run the server:**
```bash
python run.py
```

3. **Access API documentation:**
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Project Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application entry point
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes.py        # API endpoints
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py        # Configuration settings
│   │   └── database.py      # Database setup
│   ├── models/
│   │   ├── __init__.py
│   │   └── url.py           # SQLAlchemy models
│   ├── schemas/
│   │   ├── __init__.py
│   │   └── url.py           # Pydantic schemas
│   └── utils/
│       ├── __init__.py
│       ├── base62.py        # Base 62 encoding/decoding
│       └── cache.py         # In-memory caching
├── run.py                   # Application runner
└── requirements.txt         # Python dependencies
```

## API Endpoints

### Health Check
```bash
curl http://localhost:8000/health
```

### Shorten URL
```bash
curl -X POST http://localhost:8000/api/v1/data/shorten \
  -H "Content-Type: application/json" \
  -d '{"long_url": "https://www.example.com/very/long/url"}'
```

### Redirect (Browser)
```bash
# In browser, navigate to:
http://localhost:8000/api/v1/0000001
```

### Get Statistics
```bash
curl http://localhost:8000/api/v1/stats/0000001
```

## Base 62 Algorithm

### Encoding Example
```python
from app.utils.base62 import encode_base62

# ID 11157 -> "2TX"
short_code = encode_base62(11157)
print(short_code)  # Output: 2TX
```

### Decoding Example
```python
from app.utils.base62 import decode_base62

# "2TX" -> 11157
id = decode_base62("2TX")
print(id)  # Output: 11157
```

### How It Works

Base 62 uses characters `0-9a-zA-Z` (62 total):
- `0` = 0
- `9` = 9
- `a` = 10
- `z` = 35
- `A` = 36
- `Z` = 61

**Conversion Process:**
```
11157 (base 10) = 2×62² + 55×62¹ + 59×62⁰
                = [2, 55, 59]
                = [2, T, X]
                = "2TX"
```

## Database Model

```python
class URL(Base):
    id = BigInteger (Primary Key, Auto-increment)
    short_url = String(10) (Unique, Indexed)
    long_url = String(2048)
    created_at = DateTime
    click_count = Integer (Default: 0)
```

## Configuration

Environment variables (`.env`):

```env
DATABASE_URL=sqlite:///./url_shortener.db
BASE_URL=http://localhost:3000
ALLOWED_ORIGINS=["http://localhost:3000"]
CACHE_TTL=3600
```

## Development

### Add New Dependencies
```bash
pip install <package>
pip freeze > requirements.txt
```

### Database Migrations (with Alembic)
```bash
# Install alembic
pip install alembic

# Initialize
alembic init alembic

# Create migration
alembic revision --autogenerate -m "Add new field"

# Apply migration
alembic upgrade head
```

### Run with Auto-reload
```bash
uvicorn app.main:app --reload --port 8000
```

## Production Deployment

### Update Database to PostgreSQL

1. Install PostgreSQL driver:
```bash
pip install psycopg2-binary
```

2. Update `.env`:
```env
DATABASE_URL=postgresql://user:password@localhost:5432/url_shortener
```

### Use Redis for Caching

1. Install Redis:
```bash
pip install redis
```

2. Update `app/utils/cache.py` to use Redis instead of in-memory cache.

### Docker Deployment

```bash
# Build image
docker build -t url-shortener-backend .

# Run container
docker run -p 8000:8000 url-shortener-backend
```

## Testing

### Manual Testing

```bash
# Shorten a URL
curl -X POST http://localhost:8000/api/v1/data/shorten \
  -H "Content-Type: application/json" \
  -d '{"long_url": "https://github.com/fastapi/fastapi"}'

# Response:
# {
#   "short_url": "http://localhost:3000/0000001",
#   "long_url": "https://github.com/fastapi/fastapi",
#   "created_at": "2024-01-01T12:00:00"
# }

# Test redirect
curl -L http://localhost:8000/api/v1/0000001

# Get stats
curl http://localhost:8000/api/v1/stats/0000001
```

### Unit Tests (TODO)

```bash
pytest tests/
```

## Performance Tips

1. **Use PostgreSQL in production** for better concurrency
2. **Add Redis** for distributed caching
3. **Use connection pooling** for database connections
4. **Enable async database queries** with SQLAlchemy async
5. **Add CDN** for global redirect performance

## Security Considerations

- Input validation via Pydantic
- SQL injection protection via SQLAlchemy ORM
- CORS configured for specific origins
- Rate limiting recommended for production
- HTTPS required in production

## Troubleshooting

### Database locked error (SQLite)
SQLite doesn't handle high concurrency well. Use PostgreSQL for production.

### Port already in use
```bash
# Change port in run.py or:
uvicorn app.main:app --port 8001
```

### Module import errors
```bash
# Ensure you're in the backend directory
cd backend
python run.py
```

## License

MIT

