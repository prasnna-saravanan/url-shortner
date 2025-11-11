"""
Base62 encoding/decoding utilities for URL shortening
"""

# Base62 character set: 0-9, a-z, A-Z
BASE62_CHARSET = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
BASE = len(BASE62_CHARSET)


def encode_base62(num: int) -> str:
    """
    Encode a number to base62 string
    
    Args:
        num: The number to encode (must be positive)
        
    Returns:
        Base62 encoded string
        
    Example:
        >>> encode_base62(11157)
        '2TX'
    """
    if num == 0:
        return BASE62_CHARSET[0]
    
    result = []
    while num > 0:
        remainder = num % BASE
        result.append(BASE62_CHARSET[remainder])
        num = num // BASE
    
    return ''.join(reversed(result))


def decode_base62(encoded: str) -> int:
    """
    Decode a base62 string to number
    
    Args:
        encoded: The base62 encoded string
        
    Returns:
        Decoded integer
        
    Example:
        >>> decode_base62('2TX')
        11157
    """
    num = 0
    for char in encoded:
        num = num * BASE + BASE62_CHARSET.index(char)
    return num


def generate_short_code(id: int, min_length: int = 7) -> str:
    """
    Generate a short code from an ID with minimum length
    
    Args:
        id: The unique ID to encode
        min_length: Minimum length of the short code (default: 7)
        
    Returns:
        Short code string
    """
    encoded = encode_base62(id)
    
    # Pad with leading zeros if needed to meet minimum length
    if len(encoded) < min_length:
        encoded = BASE62_CHARSET[0] * (min_length - len(encoded)) + encoded
    
    return encoded

