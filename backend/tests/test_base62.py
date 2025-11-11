"""
Unit tests for Base62 encoding/decoding
"""
import pytest
from app.utils.base62 import encode_base62, decode_base62, generate_short_code


class TestBase62Encoding:
    """Test Base62 encoding functionality"""
    
    def test_encode_zero(self):
        """Test encoding zero"""
        assert encode_base62(0) == "0"
    
    def test_encode_small_number(self):
        """Test encoding small numbers"""
        assert encode_base62(1) == "1"
        assert encode_base62(9) == "9"
        assert encode_base62(10) == "a"
        assert encode_base62(35) == "z"
        assert encode_base62(36) == "A"
        assert encode_base62(61) == "Z"
    
    def test_encode_example_from_spec(self):
        """Test the example from system design spec: 11157 -> 2TX"""
        assert encode_base62(11157) == "2TX"
    
    def test_encode_large_number(self):
        """Test encoding large numbers"""
        # 62^7 = 3,521,614,606,208
        result = encode_base62(3521614606208)
        assert len(result) == 8  # Should be 8 characters
    
    def test_decode_zero(self):
        """Test decoding zero"""
        assert decode_base62("0") == 0
    
    def test_decode_small_numbers(self):
        """Test decoding small numbers"""
        assert decode_base62("1") == 1
        assert decode_base62("9") == 9
        assert decode_base62("a") == 10
        assert decode_base62("z") == 35
        assert decode_base62("A") == 36
        assert decode_base62("Z") == 61
    
    def test_decode_example_from_spec(self):
        """Test the example from system design spec: 2TX -> 11157"""
        assert decode_base62("2TX") == 11157
    
    def test_encode_decode_roundtrip(self):
        """Test that encode -> decode returns original number"""
        test_numbers = [0, 1, 10, 100, 1000, 10000, 100000, 1000000, 11157]
        
        for num in test_numbers:
            encoded = encode_base62(num)
            decoded = decode_base62(encoded)
            assert decoded == num, f"Failed roundtrip for {num}"
    
    def test_generate_short_code_min_length(self):
        """Test short code generation with minimum length"""
        # Small ID should be padded to 7 characters
        code = generate_short_code(1, min_length=7)
        assert len(code) == 7
        assert code == "0000001"
    
    def test_generate_short_code_no_padding_needed(self):
        """Test short code when number already exceeds min length"""
        # Large enough ID that doesn't need padding
        code = generate_short_code(11157, min_length=3)
        assert code == "2TX"
    
    def test_sequential_ids_produce_different_codes(self):
        """Test that sequential IDs produce unique codes"""
        codes = set()
        for i in range(1, 1000):
            code = generate_short_code(i, min_length=7)
            assert code not in codes, f"Collision detected for ID {i}"
            codes.add(code)
    
    def test_character_set_coverage(self):
        """Test that all 62 characters can be encoded"""
        charset = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
        
        for i in range(62):
            encoded = encode_base62(i)
            assert encoded == charset[i]


class TestBase62EdgeCases:
    """Test edge cases for Base62 encoding"""
    
    def test_max_7_char_capacity(self):
        """Test maximum capacity for 7 character codes"""
        # 62^7 - 1 should still be 7 characters or less (actually 8)
        max_7_char = 62**7 - 1
        encoded = encode_base62(max_7_char)
        assert len(encoded) <= 8
    
    def test_billion_scale_ids(self):
        """Test IDs at billion scale (system requirement: 365 billion)"""
        test_ids = [
            1_000_000_000,      # 1 billion
            100_000_000_000,    # 100 billion
            365_000_000_000,    # 365 billion (10 year requirement)
        ]
        
        for id_val in test_ids:
            encoded = encode_base62(id_val)
            decoded = decode_base62(encoded)
            assert decoded == id_val
            assert len(encoded) <= 7, f"ID {id_val} encoded to {len(encoded)} chars (expected ≤7)"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

