"""
Manual RFC 6238 TOTP implementation (no pyotp or similar libraries).
TOTP = HOTP(K, T) where T = floor(UnixTime / 30)
HOTP(K, C) = Truncate(HMAC-SHA-1(K, C)) mod 10^6
"""
import base64
import hashlib
import hmac
import os
import struct
import time
from typing import Optional

# RFC 4648 Base32 alphabet
_BASE32_ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567"
_BASE32_LOOKUP = {c: i for i, c in enumerate(_BASE32_ALPHABET)}

# TOTP time step in seconds (RFC 6238 default)
TIME_STEP = 30
DIGITS = 6


def _base32_decode(encoded: str) -> bytes:
    """Decode Base32 string to bytes (RFC 4648)."""
    # Remove padding
    encoded = encoded.upper().rstrip("=")
    # Handle empty
    if not encoded:
        return b""

    # Decode 5 bits per character into bytes
    bits = 0
    bit_count = 0
    result = bytearray()

    for char in encoded:
        if char not in _BASE32_LOOKUP:
            raise ValueError(f"Invalid Base32 character: {char}")
        bits = (bits << 5) | _BASE32_LOOKUP[char]
        bit_count += 5
        if bit_count >= 8:
            bit_count -= 8
            result.append((bits >> bit_count) & 0xFF)

    return bytes(result)


def _base32_encode(data: bytes) -> str:
    """Encode bytes to Base32 string (RFC 4648)."""
    if not data:
        return ""

    result = []
    buffer = 0
    bits_stored = 0

    for byte in data:
        buffer = (buffer << 8) | byte
        bits_stored += 8
        while bits_stored >= 5:
            bits_stored -= 5
            result.append(_BASE32_ALPHABET[(buffer >> bits_stored) & 0x1F])

    if bits_stored > 0:
        result.append(_BASE32_ALPHABET[(buffer << (5 - bits_stored)) & 0x1F])

    # Add padding
    pad_len = (8 - len(result) % 8) % 8
    return "".join(result) + "=" * pad_len


def generate_secret(length: int = 20) -> str:
    """Generate a random secret, Base32-encoded. Default 20 bytes (160 bits)."""
    raw = os.urandom(length)
    return _base32_encode(raw)


def _dynamic_truncate(hash_bytes: bytes) -> int:
    """
    RFC 4226 Section 5.4 - Dynamic truncation.
    Extract 4 bytes, offset = low 4 bits of last byte, return as 31-bit int.
    """
    offset = hash_bytes[-1] & 0x0F
    p = hash_bytes[offset : offset + 4]
    return struct.unpack(">I", p)[0] & 0x7FFFFFFF


def _hotp(secret: str, counter: int) -> str:
    """HOTP(K, C) = Truncate(HMAC-SHA-1(K, C)) mod 10^6"""
    key = _base32_decode(secret)
    counter_bytes = struct.pack(">Q", counter)
    mac = hmac.new(key, counter_bytes, hashlib.sha1).digest()
    otp = _dynamic_truncate(mac) % (10 ** DIGITS)
    return str(otp).zfill(DIGITS)


def get_totp_token(secret: str, timestamp: Optional[int] = None) -> str:
    """
    Generate TOTP token for given secret at given timestamp.
    T = floor(timestamp / 30)
    """
    if timestamp is None:
        timestamp = int(time.time())
    time_counter = timestamp // TIME_STEP
    return _hotp(secret, time_counter)


def verify_totp(secret: str, token: str, window: int = 1) -> bool:
    """
    Verify TOTP token. Accepts current time step ± window.
    window=1 means accept current, previous, and next 30-second window.
    """
    if not token or len(token) != DIGITS or not token.isdigit():
        return False

    now = int(time.time())
    base_counter = now // TIME_STEP

    for offset in range(-window, window + 1):
        ts = (base_counter + offset) * TIME_STEP
        expected = get_totp_token(secret, ts)
        if hmac.compare_digest(expected, token):
            return True

    return False


def get_provisioning_uri(
    secret: str,
    account_name: str,
    issuer: str = "Security Dashboard",
) -> str:
    """Generate otpauth:// URI for QR code (Google Authenticator compatible)."""
    # URL-encode account_name and issuer
    import urllib.parse
    label = urllib.parse.quote(f"{issuer}:{account_name}")
    issuer_enc = urllib.parse.quote(issuer)
    return f"otpauth://totp/{label}?secret={secret}&issuer={issuer_enc}&algorithm=SHA1&digits={DIGITS}&period={TIME_STEP}"
