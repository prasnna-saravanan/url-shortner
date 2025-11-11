"""
Pydantic schemas for request/response validation
"""
from pydantic import BaseModel, HttpUrl, Field
from datetime import datetime
from typing import Optional


class URLShortenRequest(BaseModel):
    """Request schema for URL shortening"""
    long_url: str = Field(..., min_length=1, max_length=2048, description="The long URL to shorten")
    
    class Config:
        json_schema_extra = {
            "example": {
                "long_url": "https://www.example.com/very/long/url/that/needs/shortening"
            }
        }


class URLShortenResponse(BaseModel):
    """Response schema for URL shortening"""
    short_url: str = Field(..., description="The shortened URL")
    long_url: str = Field(..., description="The original long URL")
    created_at: datetime = Field(..., description="Timestamp when the URL was created")
    
    class Config:
        json_schema_extra = {
            "example": {
                "short_url": "http://localhost:3000/abc123",
                "long_url": "https://www.example.com/very/long/url/that/needs/shortening",
                "created_at": "2024-01-01T12:00:00"
            }
        }


class URLRedirectResponse(BaseModel):
    """Response schema for URL redirect"""
    long_url: str = Field(..., description="The original long URL")


class URLStatsResponse(BaseModel):
    """Response schema for URL statistics"""
    short_url: str
    long_url: str
    created_at: datetime
    click_count: int
    
    class Config:
        from_attributes = True

