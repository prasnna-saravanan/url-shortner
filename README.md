# URL Shortener Service

A high-performance URL shortening service built with FastAPI, implementing the **Base 62 conversion** approach for generating short URLs.

## System Design Overview

This implementation follows the classic URL shortener design pattern:

- **Write Operations**: ~1,160 URLs/second (100M URLs/day)
- **Read Operations**: ~11,600 requests/second (10:1 read/write ratio)
- **Storage**: Designed to handle 365 billion records over 10 years
- **Short URL Length**: 7 characters using Base62 encoding (62^7 = ~3.5 trillion possible URLs)

### Key Features

✅ **Base 62 Encoding**: Uses 0-9, a-z, A-Z for maximum efficiency  
✅ **No Collisions**: Guaranteed unique short URLs via auto-incrementing IDs  
✅ **Caching**: In-memory cache for fast URL lookups  
✅ **Analytics**: Click tracking for each shortened URL  
✅ **301 Redirects**: Permanent redirects with browser caching  
✅ **RESTful API**: Clean, documented API endpoints  
✅ **Database**: SQLAlchemy ORM with SQLite (easily swappable to PostgreSQL)

## Architecture

```
┌─────────────┐
│   Client    │
└──────┬──────┘
       │
       ▼
┌─────────────────────────────┐
│   FastAPI Application       │
│  ┌────────────────────────┐ │
│  │  API Routes            │ │
│  │  - POST /data/shorten  │ │
│  │  - GET /{short_code}   │ │
│  │  - GET /stats/{code}   │ │
│  └────────────────────────┘ │
│  ┌────────────────────────┐ │
│  │  Base62 Encoder        │ │
│  └────────────────────────┘ │
└──────┬──────────────┬───────┘
       │              │
       ▼              ▼
┌─────────────┐ ┌──────────┐
│   Cache     │ │ Database │
│ (In-Memory) │ │ (SQLite) │
└─────────────┘ └──────────┘
```

## Base 62 Conversion

The system uses **Base 62 encoding** to convert auto-incrementing database IDs into short URLs:

- **Character Set**: `0-9a-zA-Z` (62 characters)
- **Algorithm**: Standard base conversion
- **Example**: ID `11157` → `2TX`

### Why Base 62?

1. **No Collisions**: Each ID maps to exactly one short code
2. **Predictable Length**: 7 characters supports 3.5 trillion URLs
3. **URL-Safe**: All characters are safe for URLs
4. **Efficient**: Simple mathematical conversion

## API Endpoints

### 1. Shorten URL

**POST** `/api/v1/data/shorten`

Create a shortened URL.

**Request:**
```json
{
  "long_url": "https://www.example.com/very/long/url"
}
```

**Response:**
```json
{
  "short_url": "http://localhost:3000/0000001",
  "long_url": "https://www.example.com/very/long/url",
  "created_at": "2024-01-01T12:00:00"
}
```

### 2. Redirect to Original URL

**GET** `/api/v1/{short_code}`

Redirects to the original long URL.

**Response:** `301 Moved Permanently` with `Location` header

### 3. Get URL Statistics

**GET** `/api/v1/stats/{short_code}`

Get analytics for a shortened URL.

**Response:**
```json
{
  "short_url": "http://localhost:3000/0000001",
  "long_url": "https://www.example.com/very/long/url",
  "created_at": "2024-01-01T12:00:00",
  "click_count": 42
}
```

## Installation & Setup

### Prerequisites

- Python 3.9+
- pip

### Installation

1. **Navigate to backend directory:**
```bash
cd backend
```

2. **Create virtual environment:**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

4. **Run the application:**
```bash
python run.py
```

The API will be available at `http://localhost:8000`

### API Documentation

Once running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Configuration

Create a `.env` file in the `backend` directory:

```env
DATABASE_URL=sqlite:///./url_shortener.db
BASE_URL=http://localhost:3000
ALLOWED_ORIGINS=["http://localhost:3000"]
CACHE_TTL=3600
RATE_LIMIT_PER_MINUTE=10
```

### Configuration Options

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | Database connection string | `sqlite:///./url_shortener.db` |
| `BASE_URL` | Base URL for short links | `http://localhost:3000` |
| `ALLOWED_ORIGINS` | CORS allowed origins | `["http://localhost:3000"]` |
| `CACHE_TTL` | Cache TTL in seconds | `3600` |
| `RATE_LIMIT_PER_MINUTE` | Rate limit per IP | `10` |

## Database Schema

```sql
CREATE TABLE urls (
    id BIGINT PRIMARY KEY AUTOINCREMENT,
    short_url VARCHAR(10) UNIQUE NOT NULL,
    long_url VARCHAR(2048) NOT NULL,
    created_at DATETIME NOT NULL,
    click_count INTEGER DEFAULT 0
);

CREATE INDEX idx_short_url ON urls(short_url);
```

## Production Considerations

### Database

For production, switch to PostgreSQL:

```python
DATABASE_URL=postgresql://user:password@localhost:5432/url_shortener
```

### Caching

Replace in-memory cache with Redis:

```python
# Install redis
pip install redis

# Update cache.py to use Redis
import redis
cache = redis.Redis(host='localhost', port=6379, db=0)
```

### Rate Limiting

Implement proper rate limiting middleware:

```python
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
```

### Load Balancing

Deploy multiple instances behind a load balancer (Nginx, HAProxy, or cloud load balancer).

### Monitoring

Add observability:
- **Logging**: Structured logging with correlation IDs
- **Metrics**: Prometheus metrics for requests, latency, errors
- **Tracing**: OpenTelemetry for distributed tracing

## Testing

```bash
# Run tests
pytest

# With coverage
pytest --cov=app --cov-report=html
```

## Deployment

### Docker

```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app/ ./app/
COPY run.py .

CMD ["python", "run.py"]
```

### Deploy to Render/Fly.io

The application is stateless and ready for serverless deployments:

1. Push to GitHub
2. Connect to Render/Fly.io
3. Configure environment variables
4. Deploy

## Performance Optimizations

1. **Database Indexing**: Index on `short_url` for O(1) lookups
2. **Connection Pooling**: Reuse database connections
3. **Caching**: Cache hot URLs in memory/Redis
4. **CDN**: Serve redirects via CDN edge locations
5. **Async Operations**: Click count updates can be async

## Scaling Strategy

### Horizontal Scaling
- Stateless web servers (add more instances)
- Database read replicas for high read load
- Redis cluster for distributed caching

### Vertical Scaling
- Increase database resources
- Optimize queries and indexes

### Sharding
For 1B+ URLs, implement database sharding by ID ranges.

## Security

- **Input Validation**: Pydantic schemas validate all inputs
- **SQL Injection**: SQLAlchemy ORM prevents SQL injection
- **Rate Limiting**: Prevent abuse with rate limits
- **CORS**: Configured for specific origins only

## License

MIT License

## References

- [System Design Interview Book](https://www.amazon.com/System-Design-Interview-insiders-Second/dp/B08CMF2CQF)
- [Base62 Encoding](https://en.wikipedia.org/wiki/Base62)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)

