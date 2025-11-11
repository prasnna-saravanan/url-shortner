# URL Shortener - System Architecture

## System Design Overview

This document describes the architecture and design decisions for the URL shortener service.

## High-Level Architecture

```
┌──────────────────────────────────────────────────────────────┐
│                         Client Layer                          │
│  (Browser, Mobile App, API Clients)                          │
└────────────────────────┬─────────────────────────────────────┘
                         │
                         ▼
┌──────────────────────────────────────────────────────────────┐
│                      Load Balancer                            │
│           (Nginx, HAProxy, Cloud LB)                         │
└────────────────────────┬─────────────────────────────────────┘
                         │
         ┌───────────────┼───────────────┐
         ▼               ▼               ▼
┌─────────────┐  ┌─────────────┐  ┌─────────────┐
│  Web Server │  │  Web Server │  │  Web Server │
│   (FastAPI) │  │   (FastAPI) │  │   (FastAPI) │
└──────┬──────┘  └──────┬──────┘  └──────┬──────┘
       │                │                │
       └────────────────┼────────────────┘
                        │
           ┌────────────┼────────────┐
           ▼            ▼            ▼
    ┌──────────┐  ┌──────────┐  ┌──────────────┐
    │  Cache   │  │ Database │  │  ID Generator│
    │ (Redis)  │  │(Postgres)│  │  (DB Auto-   │
    │          │  │          │  │  increment)  │
    └──────────┘  └──────────┘  └──────────────┘
```

## Request Flow

### URL Shortening Flow

```
1. Client → POST /api/v1/data/shorten {"long_url": "..."}
            ↓
2. Web Server: Validate input (Pydantic)
            ↓
3. Check if URL exists in DB
            ↓
4. If exists → Return existing short URL
            ↓
5. If not exists:
   a. Insert new record (get auto-increment ID)
   b. Convert ID to Base62 (e.g., 11157 → 2TX)
   c. Update record with short_url
   d. Cache mapping (short_url → long_url)
            ↓
6. Return short URL to client
```

### URL Redirect Flow

```
1. Client → GET /api/v1/{short_code}
            ↓
2. Web Server: Check cache for short_code
            ↓
3. Cache HIT?
   Yes → Return long_url (301 redirect)
   No  → Continue to step 4
            ↓
4. Query database for short_code
            ↓
5. Found?
   Yes → Update cache + increment click_count
   No  → Return 404 error
            ↓
6. Return 301 redirect to long_url
```

## Key Design Decisions

### 1. Base 62 vs Hash + Collision Resolution

**Decision:** Use Base 62 conversion

**Rationale:**
- ✅ No collisions (ID is unique)
- ✅ Simple implementation
- ✅ Predictable length
- ✅ No need for collision detection
- ❌ Slightly longer URLs initially
- ❌ Sequential IDs reveal growth (security consideration)

**Alternative (Hash + Collision):**
- ✅ Fixed length from start
- ✅ Harder to predict next URL
- ❌ Collision handling complexity
- ❌ Multiple DB queries on collision
- ❌ Bloom filter overhead

### 2. 301 vs 302 Redirect

**Decision:** Use 301 (Permanent Redirect)

**Rationale:**
- ✅ Browser caching reduces server load
- ✅ Better for SEO
- ✅ Faster for users (subsequent visits cached)
- ❌ Less accurate analytics (cached visits not counted)

**When to use 302:**
- Analytics tracking is critical
- Need to change destination URL
- A/B testing scenarios

### 3. Database Choice

**Development:** SQLite
**Production:** PostgreSQL

**Rationale:**
- SQLite: Easy setup, no external dependencies
- PostgreSQL: Better concurrency, replication, scaling

**Schema:**
```sql
CREATE TABLE urls (
    id BIGINT PRIMARY KEY AUTOINCREMENT,  -- Source of uniqueness
    short_url VARCHAR(10) UNIQUE NOT NULL, -- Base62 encoded ID
    long_url VARCHAR(2048) NOT NULL,       -- Original URL
    created_at TIMESTAMP NOT NULL,         -- Creation time
    click_count INTEGER DEFAULT 0          -- Analytics
);

CREATE INDEX idx_short_url ON urls(short_url);
CREATE INDEX idx_long_url ON urls(long_url); -- For duplicate detection
```

### 4. Caching Strategy

**Current:** In-memory cache (development)
**Production:** Redis cluster

**Cache Strategy:**
- **Key:** short_code
- **Value:** long_url
- **TTL:** 1 hour (configurable)
- **Pattern:** Cache-aside (lazy loading)

**Why Cache?**
- Read:Write ratio is 10:1
- Same URLs accessed repeatedly
- Reduces database load by 90%+

### 5. Short URL Length

**Decision:** 7 characters minimum

**Calculation:**
```
62^7 = 3,521,614,606,208 (3.5 trillion URLs)

Requirements: 365 billion URLs (10 years)
Safety margin: 10x capacity
```

**Character Set:**
```
0-9  → 10 characters (digits)
a-z  → 26 characters (lowercase)
A-Z  → 26 characters (uppercase)
Total: 62 characters
```

## Scalability Considerations

### Horizontal Scaling

1. **Stateless Web Servers**
   - Each FastAPI instance is stateless
   - Can add unlimited instances behind load balancer
   - Session data not stored in memory

2. **Database Replication**
   - Master-Slave replication
   - Writes → Master
   - Reads → Slaves (read replicas)
   - Handles high read load

3. **Caching Layer**
   - Redis Cluster for distributed caching
   - Consistent hashing for key distribution
   - Handles millions of requests/second

### Vertical Scaling

1. **Database Optimization**
   - Indexes on short_url (unique)
   - Connection pooling
   - Query optimization

2. **Application Optimization**
   - Async database operations
   - Connection reuse
   - Efficient serialization

### Database Sharding (1B+ URLs)

**Shard by ID Range:**
```
Shard 1: ID 1 - 1,000,000,000
Shard 2: ID 1,000,000,001 - 2,000,000,000
Shard 3: ID 2,000,000,001 - 3,000,000,000
```

**Shard Lookup:**
```python
def get_shard(short_code: str) -> int:
    id = decode_base62(short_code)
    return id // 1_000_000_000
```

## Performance Targets

### Latency

- URL Shortening: < 50ms (p99)
- URL Redirect (cached): < 10ms (p99)
- URL Redirect (uncached): < 50ms (p99)

### Throughput

- Writes: 1,200 requests/second
- Reads: 12,000 requests/second
- Cache hit rate: > 90%

### Availability

- Target: 99.9% uptime (8.76 hours downtime/year)
- Strategy: Multi-region deployment
- Failover: Automatic with health checks

## Security Considerations

### Input Validation

```python
# Pydantic schema enforces:
- URL length: 1-2048 characters
- Valid URL format
- No SQL injection (ORM handles escaping)
```

### Rate Limiting

```python
# Per IP address:
- 10 requests/minute (configurable)
- 429 Too Many Requests on exceed
```

### URL Abuse Prevention

1. **Malicious URLs**
   - URL blacklist checking
   - Integration with safe browsing APIs
   - User reporting mechanism

2. **Spam Prevention**
   - CAPTCHA for web interface
   - API key requirements
   - Pattern detection

## Monitoring & Observability

### Key Metrics

1. **Application Metrics**
   - Request rate (requests/second)
   - Error rate (errors/second)
   - Latency (p50, p95, p99)
   - Cache hit rate

2. **Business Metrics**
   - URLs created/day
   - Redirects/day
   - Popular URLs (click count)
   - Geographic distribution

3. **Infrastructure Metrics**
   - CPU/Memory usage
   - Database connections
   - Cache memory usage
   - Network bandwidth

### Logging

```python
# Structured logging with:
- Request ID (correlation)
- Timestamp
- User IP
- Endpoint
- Response time
- Status code
```

### Alerting

- Response time > 100ms (p99)
- Error rate > 1%
- Database connection pool exhausted
- Cache miss rate > 20%

## Disaster Recovery

### Backup Strategy

1. **Database Backups**
   - Automated daily backups
   - Point-in-time recovery (PITR)
   - Cross-region replication

2. **Recovery Time Objective (RTO)**
   - Target: < 1 hour
   - Automated failover to standby

3. **Recovery Point Objective (RPO)**
   - Target: < 5 minutes
   - Continuous replication

## Future Enhancements

### Phase 2 Features

1. **Custom Short URLs**
   - User-defined aliases
   - Vanity URLs (e.g., /github)

2. **URL Expiration**
   - Time-based expiration
   - Click-based expiration

3. **Advanced Analytics**
   - Referrer tracking
   - Geographic data
   - Device information
   - Time-series analysis

4. **QR Code Generation**
   - Generate QR codes for short URLs
   - Customizable QR codes

5. **URL Management**
   - Update destination URL
   - Soft delete URLs
   - Bulk operations

### Phase 3 Features

1. **Multi-tenancy**
   - Organization accounts
   - User authentication
   - API keys per user

2. **Premium Features**
   - Branded domains
   - Advanced analytics
   - API rate limits by tier

## Technology Stack

### Backend
- **Framework:** FastAPI 0.104+
- **Language:** Python 3.9+
- **ORM:** SQLAlchemy 2.0+
- **Validation:** Pydantic 2.5+
- **Server:** Uvicorn (ASGI)

### Database
- **Development:** SQLite
- **Production:** PostgreSQL 15+
- **Cache:** Redis 7+ (production)

### Infrastructure
- **Containerization:** Docker
- **Orchestration:** Docker Compose / Kubernetes
- **Deployment:** Render, Fly.io, AWS, GCP

## API Versioning

- Current version: v1
- URL pattern: `/api/v1/*`
- Backwards compatibility maintained
- Deprecation notices 6 months in advance

## Conclusion

This architecture provides:
- ✅ High availability (99.9%+)
- ✅ Horizontal scalability (unlimited web servers)
- ✅ Low latency (< 50ms p99)
- ✅ High throughput (12K+ requests/second)
- ✅ No collisions (guaranteed unique URLs)
- ✅ Simple maintenance (stateless design)

The system is production-ready and can scale from prototype to billions of URLs with minimal changes.

