"""
Database models for URL mapping
"""
from sqlalchemy import Column, BigInteger, String, DateTime, Integer
from datetime import datetime
from app.core.database import Base


class URL(Base):
    """
    URL mapping model
    Stores the mapping between short and long URLs
    """
    __tablename__ = "urls"
    
    id = Column(BigInteger, primary_key=True, index=True, autoincrement=True)
    short_url = Column(String(10), unique=True, index=True, nullable=False)
    long_url = Column(String(2048), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    click_count = Column(Integer, default=0, nullable=False)
    
    def __repr__(self):
        return f"<URL(id={self.id}, short_url={self.short_url})>"

