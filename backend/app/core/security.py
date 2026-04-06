"""JWT token creation/verification, password hashing, and auth dependency."""

from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone
from enum import Enum
from typing import Any

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
import bcrypt
from jose import JWTError, jwt
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.database import get_async_session

# ---------------------------------------------------------------------------
# Password hashing — using bcrypt directly (passlib has Python 3.14 issues)
# ---------------------------------------------------------------------------


def hash_password(plain: str) -> str:
    return bcrypt.hashpw(plain.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(plain: str, hashed: str) -> bool:
    return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))


# ---------------------------------------------------------------------------
# RBAC roles
# ---------------------------------------------------------------------------


class Role(str, Enum):
    OWNER = "owner"
    ADMIN = "admin"
    EDITOR = "editor"
    VIEWER = "viewer"

    @property
    def level(self) -> int:
        return {
            Role.OWNER: 40,
            Role.ADMIN: 30,
            Role.EDITOR: 20,
            Role.VIEWER: 10,
        }[self]

    def has_at_least(self, required: Role) -> bool:
        return self.level >= required.level


# ---------------------------------------------------------------------------
# JWT helpers
# ---------------------------------------------------------------------------


class TokenType(str, Enum):
    ACCESS = "access"
    REFRESH = "refresh"


class TokenPayload(BaseModel):
    sub: str  # user id
    tenant_id: str
    role: str
    type: str
    exp: datetime
    iat: datetime
    jti: str


def create_token(
    user_id: uuid.UUID,
    tenant_id: uuid.UUID,
    role: Role,
    token_type: TokenType = TokenType.ACCESS,
    extra_claims: dict[str, Any] | None = None,
) -> str:
    settings = get_settings()
    now = datetime.now(timezone.utc)

    if token_type == TokenType.ACCESS:
        expires = now + timedelta(minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES)
    else:
        expires = now + timedelta(days=settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS)

    payload: dict[str, Any] = {
        "sub": str(user_id),
        "tenant_id": str(tenant_id),
        "role": role.value,
        "type": token_type.value,
        "exp": expires,
        "iat": now,
        "jti": str(uuid.uuid4()),
    }
    if extra_claims:
        payload.update(extra_claims)

    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def decode_token(token: str) -> TokenPayload:
    settings = get_settings()
    try:
        raw = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
        )
        return TokenPayload(**raw)
    except JWTError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc


def create_token_pair(
    user_id: uuid.UUID,
    tenant_id: uuid.UUID,
    role: Role,
) -> dict[str, str]:
    return {
        "access_token": create_token(user_id, tenant_id, role, TokenType.ACCESS),
        "refresh_token": create_token(user_id, tenant_id, role, TokenType.REFRESH),
        "token_type": "bearer",
    }


# ---------------------------------------------------------------------------
# FastAPI auth dependency
# ---------------------------------------------------------------------------

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_async_session),
) -> Any:
    """Decode JWT and load the user row from DB.

    Returns the ORM User object. The import is deferred to avoid circular
    imports at module level — models import security, so security must not
    import models at the top.
    """
    payload = decode_token(token)

    if payload.type != TokenType.ACCESS.value:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token type — access token required",
        )

    # Deferred import to break circular dependency
    from app.models.user import User  # noqa: WPS433

    result = await db.execute(
        select(User).where(
            User.id == uuid.UUID(payload.sub),
            User.is_active.is_(True),
        )
    )
    user = result.scalar_one_or_none()

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or deactivated",
        )
    return user


def require_role(minimum: Role):
    """Return a dependency that enforces a minimum RBAC role."""

    async def _checker(current_user: Any = Depends(get_current_user)) -> Any:
        user_role = Role(current_user.role)
        if not user_role.has_at_least(minimum):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Role '{minimum.value}' or higher required",
            )
        return current_user

    return _checker
