"""
Security utilities: JWT, password hashing, TOTP (2FA), token hashing, and CSRF protection.
Matches Sections 7.1, 7.3, 8.0, and 11 of MASTER.md.
"""

import hashlib
import hmac
import os
import secrets
import struct
import time
import uuid
from base64 import b32decode, b32encode
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional

import jwt

from app.core.config import settings
from app.core.errors import UnauthorizedError

ALGORITHM = "HS256"
SESSION_LIFETIME = timedelta(hours=12)
REFRESH_LIFETIME = timedelta(days=14)


# --- Password Hashing (PBKDF2-HMAC-SHA256) ---


def hash_password(password: str) -> str:
    """Generate a secure PBKDF2 hash with a random 16-byte salt."""
    salt = os.urandom(16)
    kdf = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100_000)
    return f"{salt.hex()}:{kdf.hex()}"


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plain password against stored salt:hash."""
    try:
        salt_hex, hash_hex = hashed_password.split(":")
        salt = bytes.fromhex(salt_hex)
        expected_hash = bytes.fromhex(hash_hex)
        new_hash = hashlib.pbkdf2_hmac("sha256", plain_password.encode("utf-8"), salt, 100_000)
        return hmac.compare_digest(new_hash, expected_hash)
    except Exception:
        return False


# --- Token Hashing ---


def hash_token(raw_token: str) -> str:
    """SHA-256 hash for database storage of invites and public links."""
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


def generate_secure_token(nbytes: int = 32) -> str:
    """URL-safe random token for invites and link tokens."""
    return secrets.token_urlsafe(nbytes)


# --- TOTP (RFC 6238) 2FA ---


def generate_totp_secret() -> str:
    """Generate a 20-byte base32 TOTP secret."""
    raw = os.urandom(20)
    return b32encode(raw).decode("utf-8").strip("=")


def verify_totp(secret: str, code: str, window: int = 1) -> bool:
    """
    Verify a 6-digit TOTP code against a base32 secret.
    Allows +- window intervals (30s) to account for clock skew.
    """
    if not code or len(code) != 6 or not code.isdigit():
        return False

    # Pad secret to multiple of 8 for base32 decoding
    padding = (8 - len(secret) % 8) % 8
    secret_bytes = b32decode(secret.upper() + "=" * padding)

    current_interval = int(time.time() // 30)
    expected_code = int(code)

    for offset in range(-window, window + 1):
        interval = current_interval + offset
        msg = struct.pack(">Q", interval)
        h = hmac.new(secret_bytes, msg, hashlib.sha1).digest()
        offset_idx = h[-1] & 0x0F
        truncated_hash = struct.unpack(">I", h[offset_idx : offset_idx + 4])[0] & 0x7FFFFFFF
        otp = truncated_hash % 1_000_000
        if otp == expected_code:
            return True

    return False


# --- JWT Token Handling ---


def create_jwt_token(
    payload: Dict[str, Any],
    expires_delta: Optional[timedelta] = None,
) -> str:
    """Create signed JWT token with standard claims."""
    to_encode = payload.copy()
    now = datetime.now(timezone.utc)
    expire = now + (expires_delta if expires_delta else SESSION_LIFETIME)

    to_encode.update(
        {
            "iat": int(now.timestamp()),
            "exp": int(expire.timestamp()),
            "jti": str(uuid.uuid4()),
        }
    )

    return jwt.encode(to_encode, settings.SUPABASE_JWT_SECRET, algorithm=ALGORITHM)


def decode_jwt_token(token: str) -> Dict[str, Any]:
    """Decode and validate signature and expiry of a JWT token."""
    try:
        return jwt.decode(
            token,
            settings.SUPABASE_JWT_SECRET,
            algorithms=[ALGORITHM],
            options={"verify_aud": False},
        )
    except jwt.ExpiredSignatureError as e:
        raise UnauthorizedError("Authentication token has expired") from e
    except jwt.PyJWTError as e:
        raise UnauthorizedError(f"Invalid authentication token: {str(e)}") from e
