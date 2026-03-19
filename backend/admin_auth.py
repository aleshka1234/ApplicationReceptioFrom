import os
import secrets
from typing import Optional, Dict

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer


_tokens: Dict[str, str] = {}
security = HTTPBearer()


def authenticate(username: str, password: str) -> Optional[str]:
    admin_user = os.getenv("ADMIN_USERNAME", "admin")
    admin_password = os.getenv("ADMIN_PASSWORD", "admin123")

    if username != admin_user or password != admin_password:
        return None

    token = secrets.token_hex(32)
    _tokens[token] = username
    return token


def require_admin(credentials: HTTPAuthorizationCredentials = Depends(security)) -> str:
    token = credentials.credentials
    if token not in _tokens:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неавторизовано",
        )
    return _tokens[token]