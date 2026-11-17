"""
Security utilities: JWT handling and password/hash helpers.
"""

from typing import Any, Dict

import jwt

from app.core.config import settings
from app.core.errors import UnauthorizedError


def decode_jwt_token(token: str) -> Dict[str, Any]:
    try:
        payload = jwt.decode(
            token,
            settings.SUPABASE_JWT_SECRET,
            algorithms=["HS256"],
            options={"verify_aud": False},
        )
        return payload
    except jwt.PyJWTError as e:
        raise UnauthorizedError(f"Invalid authentication token: {str(e)}") from e
