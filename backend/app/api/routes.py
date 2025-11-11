"""
API routes for URL shortener
"""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.models.url import URL
from app.schemas.url import URLShortenRequest, URLShortenResponse, URLStatsResponse
from app.utils.base62 import generate_short_code
from app.utils.cache import cache

router = APIRouter()


@router.post(
    "/data/shorten",
    response_model=URLShortenResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Shorten a URL",
    description="Create a shortened URL from a long URL",
)
async def shorten_url(request: URLShortenRequest, db: Session = Depends(get_db)):
    """
    Shorten a long URL

    - **long_url**: The URL to shorten (required)

    Returns the shortened URL and metadata
    """
    long_url = request.long_url

    # Check if URL already exists in database
    existing_url = db.query(URL).filter(URL.long_url == long_url).first()

    if existing_url:
        # Return existing short URL
        short_url = f"{settings.BASE_URL}/{existing_url.short_url}"

        # Update cache
        cache.set(existing_url.short_url, existing_url.long_url)

        return URLShortenResponse(
            short_url=short_url,
            long_url=existing_url.long_url,
            created_at=existing_url.created_at,
        )

    # Create new URL entry
    new_url = URL(long_url=long_url, short_url="")  # Temporary empty short_url
    db.add(new_url)
    db.flush()  # Get the ID without committing

    # Generate short code from ID
    short_code = generate_short_code(new_url.id, min_length=7)
    new_url.short_url = short_code

    db.commit()
    db.refresh(new_url)

    # Cache the mapping
    cache.set(short_code, long_url)

    short_url = f"{settings.BASE_URL}/{short_code}"

    return URLShortenResponse(
        short_url=short_url, long_url=new_url.long_url, created_at=new_url.created_at
    )


@router.get(
    "/{short_code}",
    summary="Redirect to original URL",
    description="Redirect from shortened URL to original long URL",
)
async def redirect_url(short_code: str, db: Session = Depends(get_db)):
    """
    Redirect to the original URL

    - **short_code**: The short code from the shortened URL

    Returns 301 redirect to the original URL
    """
    # Try to get from cache first
    cached_url = cache.get(short_code)

    if cached_url:
        # Increment click count asynchronously (fire and forget)
        url_entry = db.query(URL).filter(URL.short_url == short_code).first()
        if url_entry:
            url_entry.click_count += 1
            db.commit()

        return RedirectResponse(
            url=cached_url, status_code=status.HTTP_301_MOVED_PERMANENTLY
        )

    # If not in cache, query database
    url_entry = db.query(URL).filter(URL.short_url == short_code).first()

    if not url_entry:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Short URL not found"
        )

    # Update cache
    cache.set(short_code, url_entry.long_url)

    # Increment click count
    url_entry.click_count += 1
    db.commit()

    return RedirectResponse(
        url=url_entry.long_url, status_code=status.HTTP_301_MOVED_PERMANENTLY
    )


@router.get(
    "/stats/{short_code}",
    response_model=URLStatsResponse,
    summary="Get URL statistics",
    description="Get statistics for a shortened URL",
)
async def get_url_stats(short_code: str, db: Session = Depends(get_db)):
    """
    Get statistics for a shortened URL

    - **short_code**: The short code from the shortened URL

    Returns statistics including click count
    """
    url_entry = db.query(URL).filter(URL.short_url == short_code).first()

    if not url_entry:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Short URL not found"
        )

    return URLStatsResponse(
        short_url=f"{settings.BASE_URL}/{url_entry.short_url}",
        long_url=url_entry.long_url,
        created_at=url_entry.created_at,
        click_count=url_entry.click_count,
    )
