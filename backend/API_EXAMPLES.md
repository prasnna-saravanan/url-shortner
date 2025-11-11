# API Examples

Complete examples for testing the URL Shortener API.

## Prerequisites

Start the server:
```bash
cd backend
python run.py
```

Server runs on: `http://localhost:8000`

## 1. Health Check

Check if the API is running:

```bash
curl http://localhost:8000/health
```

**Response:**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "database": "connected"
}
```

## 2. Shorten URL

### Example 1: Basic URL Shortening

```bash
curl -X POST http://localhost:8000/api/v1/data/shorten \
  -H "Content-Type: application/json" \
  -d '{
    "long_url": "https://www.github.com/fastapi/fastapi"
  }'
```

**Response:**
```json
{
  "short_url": "http://localhost:3000/0000001",
  "long_url": "https://www.github.com/fastapi/fastapi",
  "created_at": "2024-11-11T12:00:00"
}
```

### Example 2: Shorten Multiple URLs

```bash
# First URL
curl -X POST http://localhost:8000/api/v1/data/shorten \
  -H "Content-Type: application/json" \
  -d '{"long_url": "https://en.wikipedia.org/wiki/Systems_design"}'

# Second URL
curl -X POST http://localhost:8000/api/v1/data/shorten \
  -H "Content-Type: application/json" \
  -d '{"long_url": "https://www.amazon.com/dp/B017V4NTFA"}'

# Third URL
curl -X POST http://localhost:8000/api/v1/data/shorten \
  -H "Content-Type: application/json" \
  -d '{"long_url": "https://fastapi.tiangolo.com/tutorial/"}'
```

### Example 3: Duplicate URL (Returns Existing Short URL)

```bash
# Shorten same URL twice - should return the same short URL
curl -X POST http://localhost:8000/api/v1/data/shorten \
  -H "Content-Type: application/json" \
  -d '{"long_url": "https://www.github.com/fastapi/fastapi"}'
```

## 3. URL Redirection

### Using Browser

Simply visit: `http://localhost:8000/api/v1/0000001`

The browser will redirect to the original URL.

### Using cURL (Follow Redirects)

```bash
curl -L http://localhost:8000/api/v1/0000001
```

The `-L` flag tells curl to follow redirects.

### Using cURL (See Redirect Headers)

```bash
curl -I http://localhost:8000/api/v1/0000001
```

**Response Headers:**
```
HTTP/1.1 301 Moved Permanently
location: https://www.github.com/fastapi/fastapi
```

## 4. Get URL Statistics

Get analytics for a shortened URL:

```bash
curl http://localhost:8000/api/v1/stats/0000001
```

**Response:**
```json
{
  "short_url": "http://localhost:3000/0000001",
  "long_url": "https://www.github.com/fastapi/fastapi",
  "created_at": "2024-11-11T12:00:00",
  "click_count": 5
}
```

## 5. Error Cases

### Invalid Short Code (Not Found)

```bash
curl http://localhost:8000/api/v1/stats/invalid123
```

**Response:**
```json
{
  "detail": "Short URL not found"
}
```

**Status Code:** `404 Not Found`

### Invalid Long URL (Validation Error)

```bash
curl -X POST http://localhost:8000/api/v1/data/shorten \
  -H "Content-Type: application/json" \
  -d '{"long_url": ""}'
```

**Response:**
```json
{
  "detail": [
    {
      "loc": ["body", "long_url"],
      "msg": "ensure this value has at least 1 characters",
      "type": "value_error.any_str.min_length"
    }
  ]
}
```

**Status Code:** `422 Unprocessable Entity`

## 6. Python Examples

### Using `requests` library

```python
import requests

# Base URL
BASE_URL = "http://localhost:8000/api/v1"

# 1. Shorten a URL
def shorten_url(long_url: str):
    response = requests.post(
        f"{BASE_URL}/data/shorten",
        json={"long_url": long_url}
    )
    return response.json()

# 2. Get URL stats
def get_stats(short_code: str):
    response = requests.get(f"{BASE_URL}/stats/{short_code}")
    return response.json()

# Usage
if __name__ == "__main__":
    # Shorten URL
    result = shorten_url("https://www.github.com/fastapi/fastapi")
    print(f"Short URL: {result['short_url']}")
    
    # Extract short code from URL
    short_code = result['short_url'].split('/')[-1]
    
    # Visit the URL (this increments click count)
    redirect_response = requests.get(
        f"{BASE_URL}/{short_code}",
        allow_redirects=False
    )
    print(f"Redirects to: {redirect_response.headers['location']}")
    
    # Get statistics
    stats = get_stats(short_code)
    print(f"Click count: {stats['click_count']}")
```

## 7. JavaScript/Node.js Examples

### Using `fetch` (Node.js 18+)

```javascript
const BASE_URL = "http://localhost:8000/api/v1";

// 1. Shorten a URL
async function shortenUrl(longUrl) {
  const response = await fetch(`${BASE_URL}/data/shorten`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ long_url: longUrl }),
  });
  return await response.json();
}

// 2. Get URL stats
async function getStats(shortCode) {
  const response = await fetch(`${BASE_URL}/stats/${shortCode}`);
  return await response.json();
}

// Usage
(async () => {
  // Shorten URL
  const result = await shortenUrl("https://www.github.com/fastapi/fastapi");
  console.log(`Short URL: ${result.short_url}`);
  
  // Extract short code
  const shortCode = result.short_url.split('/').pop();
  
  // Get statistics
  const stats = await getStats(shortCode);
  console.log(`Click count: ${stats.click_count}`);
})();
```

## 8. Load Testing

### Using Apache Bench (ab)

```bash
# Test shortening endpoint
ab -n 1000 -c 10 -T 'application/json' \
  -p <(echo '{"long_url":"https://example.com"}') \
  http://localhost:8000/api/v1/data/shorten

# Test redirect endpoint (after creating some URLs)
ab -n 10000 -c 100 \
  http://localhost:8000/api/v1/0000001
```

### Using wrk

```bash
# Install wrk first: brew install wrk (macOS)

# Test redirect performance
wrk -t4 -c100 -d30s http://localhost:8000/api/v1/0000001
```

## 9. API Documentation

### Swagger UI (Interactive)

Visit: http://localhost:8000/docs

Features:
- Try out API calls directly from browser
- See request/response schemas
- View all available endpoints

### ReDoc (Readable)

Visit: http://localhost:8000/redoc

Features:
- Clean, readable documentation
- Code samples in multiple languages
- Schema definitions

## 10. Base 62 Examples

### Understanding the Encoding

```bash
# ID 1 -> 0000001 (padded to 7 chars)
# ID 11157 -> 00002TX (padded to 7 chars)
# ID 100000 -> 000q0g (padded to 7 chars)
```

### Character Mapping

```
0-9   → 0-9
10-35 → a-z
36-61 → A-Z
```

### Calculation Example

For ID `11157`:
```
11157 ÷ 62 = 179 remainder 59 (X)
179 ÷ 62 = 2 remainder 55 (T)
2 ÷ 62 = 0 remainder 2 (2)

Result: 2TX (read remainders bottom to top)
```

## 11. Production Testing

### Test with HTTPS (Production)

```bash
# Replace with your production domain
PROD_URL="https://your-app.com"

curl -X POST $PROD_URL/api/v1/data/shorten \
  -H "Content-Type: application/json" \
  -d '{"long_url": "https://www.example.com"}'
```

### Monitor Performance

```bash
# Check response time
time curl http://localhost:8000/api/v1/0000001

# Check concurrent requests
seq 1 100 | xargs -P 10 -I {} curl -s http://localhost:8000/api/v1/0000001 > /dev/null
```

## 12. Troubleshooting

### Check if server is running

```bash
curl http://localhost:8000/health
```

### View server logs

```bash
# If running with python run.py, logs show in terminal

# If running with docker-compose
docker-compose logs -f api
```

### Test database connection

```bash
# Check if database file exists
ls -la backend/*.db

# Count URLs in database (requires sqlite3)
sqlite3 backend/url_shortener.db "SELECT COUNT(*) FROM urls;"
```

## Rate Limiting (Future)

When rate limiting is implemented:

```bash
# Exceed rate limit
for i in {1..20}; do
  curl -X POST http://localhost:8000/api/v1/data/shorten \
    -H "Content-Type: application/json" \
    -d "{\"long_url\": \"https://example.com/$i\"}"
done
```

**Expected Response (after 10 requests):**
```json
{
  "detail": "Rate limit exceeded. Please try again later."
}
```

**Status Code:** `429 Too Many Requests`

