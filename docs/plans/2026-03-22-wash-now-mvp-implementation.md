# Wash Now MVP Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Build the FastAPI backend for Wash Now - a gig economy laundry service matching customers with local crews and coin laundromats.

**Architecture:** Monolithic FastAPI application with async SQLAlchemy 2.0, PostgreSQL+PostGIS for location queries, and Redis for crew location caching. JWT authentication with Kakao/Naver social login. All services containerized via Docker Compose.

**Tech Stack:** Python 3.10+, FastAPI, SQLAlchemy 2.0 (async), PostgreSQL 16 + PostGIS, Redis 7, Alembic, python-jose, httpx, Docker Compose, Nginx, pytest + pytest-asyncio

---

### Task 1: Project Scaffolding & Dependencies

**Files:**
- Create: `pyproject.toml`
- Create: `requirements.txt`
- Create: `app/__init__.py`
- Create: `app/main.py`
- Create: `.env.example`
- Create: `.gitignore`

**Step 1: Create pyproject.toml**

```toml
[project]
name = "wash-now"
version = "0.1.0"
description = "Gig economy smart laundry service API"
requires-python = ">=3.10"

[tool.pytest.ini_options]
asyncio_mode = "auto"
testpaths = ["tests"]
```

**Step 2: Create requirements.txt**

```
fastapi==0.115.6
uvicorn[standard]==0.34.0
sqlalchemy[asyncio]==2.0.36
asyncpg==0.30.0
alembic==1.14.1
geoalchemy2==0.15.2
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
httpx==0.28.1
python-multipart==0.0.20
python-dotenv==1.0.1
redis==5.2.1
pydantic-settings==2.7.1
boto3==1.36.2
```

**Step 3: Create test dependencies**

Create `requirements-dev.txt`:
```
pytest==8.3.4
pytest-asyncio==0.25.2
httpx==0.28.1
aiosqlite==0.20.0
```

**Step 4: Create .env.example**

```env
# Database
DATABASE_URL=postgresql+asyncpg://washnow:washnow@localhost:5432/washnow

# Redis
REDIS_URL=redis://localhost:6379/0

# JWT
SECRET_KEY=your-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# OAuth - Kakao
KAKAO_CLIENT_ID=
KAKAO_CLIENT_SECRET=
KAKAO_REDIRECT_URI=http://localhost:8000/api/v1/auth/kakao/callback

# OAuth - Naver
NAVER_CLIENT_ID=
NAVER_CLIENT_SECRET=
NAVER_REDIRECT_URI=http://localhost:8000/api/v1/auth/naver/callback

# Google Maps
GOOGLE_MAPS_API_KEY=

# AWS S3 (for photo uploads)
AWS_ACCESS_KEY_ID=
AWS_SECRET_ACCESS_KEY=
AWS_S3_BUCKET=
AWS_REGION=ap-northeast-2
```

**Step 5: Create .gitignore**

```gitignore
__pycache__/
*.py[cod]
.env
.venv/
venv/
*.egg-info/
dist/
build/
.pytest_cache/
.mypy_cache/
alembic/versions/*.py
!alembic/versions/.gitkeep
```

**Step 6: Create app/__init__.py (empty)**

```python
```

**Step 7: Create minimal app/main.py**

```python
from fastapi import FastAPI

app = FastAPI(
    title="Wash Now API",
    description="Gig economy smart laundry service",
    version="0.1.0",
)


@app.get("/health")
async def health_check():
    return {"status": "ok"}
```

**Step 8: Write smoke test**

Create `tests/__init__.py` (empty) and `tests/test_health.py`:

```python
import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app


@pytest.mark.asyncio
async def test_health_check():
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        response = await client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
```

**Step 9: Run test to verify it passes**

Run: `cd /Users/herald/Projects/apps/wash-now && pip install -r requirements.txt -r requirements-dev.txt && pytest tests/test_health.py -v`
Expected: PASS

**Step 10: Commit**

```bash
git add -A
git commit -m "feat: project scaffolding with FastAPI and health check"
```

---

### Task 2: Core Configuration & Database Setup

**Files:**
- Create: `app/core/__init__.py`
- Create: `app/core/config.py`
- Create: `app/core/database.py`

**Step 1: Create app/core/__init__.py (empty)**

```python
```

**Step 2: Create app/core/config.py**

```python
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "postgresql+asyncpg://washnow:washnow@localhost:5432/washnow"
    DATABASE_URL_SYNC: str = "postgresql://washnow:washnow@localhost:5432/washnow"

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # JWT
    SECRET_KEY: str = "dev-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # OAuth - Kakao
    KAKAO_CLIENT_ID: str = ""
    KAKAO_CLIENT_SECRET: str = ""
    KAKAO_REDIRECT_URI: str = "http://localhost:8000/api/v1/auth/kakao/callback"

    # OAuth - Naver
    NAVER_CLIENT_ID: str = ""
    NAVER_CLIENT_SECRET: str = ""
    NAVER_REDIRECT_URI: str = "http://localhost:8000/api/v1/auth/naver/callback"

    # Google Maps
    GOOGLE_MAPS_API_KEY: str = ""

    # AWS S3
    AWS_ACCESS_KEY_ID: str = ""
    AWS_SECRET_ACCESS_KEY: str = ""
    AWS_S3_BUCKET: str = ""
    AWS_REGION: str = "ap-northeast-2"

    model_config = {"env_file": ".env", "extra": "ignore"}


settings = Settings()
```

**Step 3: Create app/core/database.py**

```python
from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.core.config import settings

engine = create_async_engine(settings.DATABASE_URL, echo=False)
async_session_factory = async_sessionmaker(engine, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with async_session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
```

**Step 4: Write test for config**

Create `tests/test_config.py`:

```python
from app.core.config import Settings


def test_settings_defaults():
    s = Settings(DATABASE_URL="postgresql+asyncpg://test:test@localhost/test")
    assert s.ALGORITHM == "HS256"
    assert s.ACCESS_TOKEN_EXPIRE_MINUTES == 30
    assert s.REFRESH_TOKEN_EXPIRE_DAYS == 7
```

**Step 5: Run tests**

Run: `pytest tests/test_config.py -v`
Expected: PASS

**Step 6: Commit**

```bash
git add app/core/ tests/test_config.py
git commit -m "feat: add core config and async database setup"
```

---

### Task 3: Database Models (Users, Orders, OrderLogs)

**Files:**
- Create: `app/models/__init__.py`
- Create: `app/models/user.py`
- Create: `app/models/order.py`
- Create: `app/models/log.py`

**Step 1: Create app/models/__init__.py**

```python
from app.models.log import OrderLog
from app.models.order import Order
from app.models.user import User

__all__ = ["User", "Order", "OrderLog"]
```

**Step 2: Create app/models/user.py**

```python
import enum
import uuid

from geoalchemy2 import Geography
from sqlalchemy import DateTime, Enum, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class UserRole(str, enum.Enum):
    CUSTOMER = "customer"
    CREW = "crew"


class UserStatus(str, enum.Enum):
    ACTIVE = "active"
    IDLE = "idle"
    OFFLINE = "offline"


class User(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(100))
    phone: Mapped[str | None] = mapped_column(String(20), nullable=True)
    role: Mapped[UserRole] = mapped_column(Enum(UserRole), default=UserRole.CUSTOMER)
    status: Mapped[UserStatus] = mapped_column(
        Enum(UserStatus), default=UserStatus.OFFLINE
    )
    social_provider: Mapped[str | None] = mapped_column(String(20), nullable=True)
    social_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
    location = mapped_column(Geography(geometry_type="POINT", srid=4326), nullable=True)
    created_at: Mapped[str] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[str] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    customer_orders = relationship(
        "Order", back_populates="customer", foreign_keys="Order.customer_id"
    )
    crew_orders = relationship(
        "Order", back_populates="crew", foreign_keys="Order.crew_id"
    )
```

**Step 3: Create app/models/order.py**

```python
import enum
import uuid

from geoalchemy2 import Geography
from sqlalchemy import DateTime, Enum, ForeignKey, String, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class OrderStatus(str, enum.Enum):
    ORDERED = "ordered"
    MATCHING = "matching"
    PICKED_UP = "picked_up"
    WASHING = "washing"
    DELIVERING = "delivering"
    DELIVERED = "delivered"
    CANCELED = "canceled"


class Order(Base):
    __tablename__ = "orders"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    customer_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    crew_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=True
    )
    status: Mapped[OrderStatus] = mapped_column(
        Enum(OrderStatus), default=OrderStatus.ORDERED
    )
    pickup_address: Mapped[str] = mapped_column(String(500))
    pickup_location = mapped_column(
        Geography(geometry_type="POINT", srid=4326), nullable=False
    )
    delivery_address: Mapped[str] = mapped_column(String(500))
    delivery_location = mapped_column(
        Geography(geometry_type="POINT", srid=4326), nullable=False
    )
    memo: Mapped[str | None] = mapped_column(Text, nullable=True)
    estimated_at: Mapped[str | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    created_at: Mapped[str] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[str] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    customer = relationship(
        "User", back_populates="customer_orders", foreign_keys=[customer_id]
    )
    crew = relationship("User", back_populates="crew_orders", foreign_keys=[crew_id])
    logs = relationship("OrderLog", back_populates="order", cascade="all, delete-orphan")
```

**Step 4: Create app/models/log.py**

```python
import uuid

from sqlalchemy import DateTime, ForeignKey, String, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class OrderLog(Base):
    __tablename__ = "order_logs"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    order_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("orders.id"), nullable=False
    )
    status: Mapped[str] = mapped_column(String(50))
    photo_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    note: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[str] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    order = relationship("Order", back_populates="logs")
```

**Step 5: Write model import test**

Create `tests/test_models.py`:

```python
from app.models import Order, OrderLog, User
from app.models.order import OrderStatus
from app.models.user import UserRole, UserStatus


def test_user_model_exists():
    assert User.__tablename__ == "users"


def test_order_model_exists():
    assert Order.__tablename__ == "orders"


def test_order_log_model_exists():
    assert OrderLog.__tablename__ == "order_logs"


def test_user_role_enum():
    assert UserRole.CUSTOMER == "customer"
    assert UserRole.CREW == "crew"


def test_order_status_enum():
    assert OrderStatus.ORDERED == "ordered"
    assert OrderStatus.DELIVERED == "delivered"
    assert OrderStatus.CANCELED == "canceled"
```

**Step 6: Run tests**

Run: `pytest tests/test_models.py -v`
Expected: PASS

**Step 7: Commit**

```bash
git add app/models/ tests/test_models.py
git commit -m "feat: add User, Order, OrderLog database models with PostGIS"
```

---

### Task 4: Pydantic Schemas

**Files:**
- Create: `app/schemas/__init__.py`
- Create: `app/schemas/auth.py`
- Create: `app/schemas/user.py`
- Create: `app/schemas/order.py`
- Create: `app/schemas/laundromat.py`

**Step 1: Create app/schemas/__init__.py (empty)**

```python
```

**Step 2: Create app/schemas/auth.py**

```python
from pydantic import BaseModel


class SocialLoginRequest(BaseModel):
    code: str  # OAuth authorization code


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenRefreshRequest(BaseModel):
    refresh_token: str
```

**Step 3: Create app/schemas/user.py**

```python
import uuid
from datetime import datetime

from pydantic import BaseModel, EmailStr

from app.models.user import UserRole, UserStatus


class UserResponse(BaseModel):
    id: uuid.UUID
    email: str
    name: str
    phone: str | None = None
    role: UserRole
    status: UserStatus
    created_at: datetime

    model_config = {"from_attributes": True}


class UserUpdate(BaseModel):
    name: str | None = None
    phone: str | None = None


class UserLocationUpdate(BaseModel):
    latitude: float
    longitude: float


class UserStatusUpdate(BaseModel):
    status: UserStatus
```

**Step 4: Create app/schemas/order.py**

```python
import uuid
from datetime import datetime

from pydantic import BaseModel

from app.models.order import OrderStatus


class OrderCreate(BaseModel):
    pickup_address: str
    pickup_latitude: float
    pickup_longitude: float
    delivery_address: str
    delivery_latitude: float
    delivery_longitude: float
    memo: str | None = None


class OrderResponse(BaseModel):
    id: uuid.UUID
    customer_id: uuid.UUID
    crew_id: uuid.UUID | None = None
    status: OrderStatus
    pickup_address: str
    delivery_address: str
    memo: str | None = None
    estimated_at: datetime | None = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class OrderStatusUpdate(BaseModel):
    status: OrderStatus


class OrderLogCreate(BaseModel):
    photo_url: str | None = None
    note: str | None = None


class OrderLogResponse(BaseModel):
    id: uuid.UUID
    order_id: uuid.UUID
    status: str
    photo_url: str | None = None
    note: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}
```

**Step 5: Create app/schemas/laundromat.py**

```python
from pydantic import BaseModel


class LaundromatResponse(BaseModel):
    place_id: str
    name: str
    address: str
    latitude: float
    longitude: float
    is_open_now: bool | None = None
    rating: float | None = None
    opening_hours: list[str] | None = None
    distance_meters: float | None = None


class NearbyRequest(BaseModel):
    latitude: float
    longitude: float
    radius: int = 2000  # meters


class RouteResponse(BaseModel):
    pickup_to_laundromat_minutes: float | None = None
    laundromat_to_delivery_minutes: float | None = None
    total_minutes: float | None = None
    recommended_laundromat: LaundromatResponse | None = None
```

**Step 6: Write schema tests**

Create `tests/test_schemas.py`:

```python
from app.schemas.auth import SocialLoginRequest, TokenResponse
from app.schemas.order import OrderCreate, OrderResponse
from app.schemas.user import UserLocationUpdate, UserResponse


def test_social_login_request():
    req = SocialLoginRequest(code="abc123")
    assert req.code == "abc123"


def test_token_response():
    token = TokenResponse(access_token="a", refresh_token="b")
    assert token.token_type == "bearer"


def test_order_create():
    order = OrderCreate(
        pickup_address="서울시 강남구",
        pickup_latitude=37.4979,
        pickup_longitude=127.0276,
        delivery_address="서울시 서초구",
        delivery_latitude=37.4837,
        delivery_longitude=127.0324,
    )
    assert order.memo is None


def test_user_location_update():
    loc = UserLocationUpdate(latitude=37.4979, longitude=127.0276)
    assert loc.latitude == 37.4979
```

**Step 7: Run tests**

Run: `pytest tests/test_schemas.py -v`
Expected: PASS

**Step 8: Commit**

```bash
git add app/schemas/ tests/test_schemas.py
git commit -m "feat: add Pydantic schemas for auth, user, order, laundromat"
```

---

### Task 5: JWT Security & Dependencies

**Files:**
- Create: `app/core/security.py`
- Create: `app/core/dependencies.py`

**Step 1: Create app/core/security.py**

```python
from datetime import datetime, timedelta, timezone

from jose import JWTError, jwt

from app.core.config import settings


def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )
    to_encode.update({"exp": expire, "type": "access"})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def create_refresh_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(
        days=settings.REFRESH_TOKEN_EXPIRE_DAYS
    )
    to_encode.update({"exp": expire, "type": "refresh"})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def decode_token(token: str) -> dict | None:
    try:
        payload = jwt.decode(
            token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
        )
        return payload
    except JWTError:
        return None
```

**Step 2: Create app/core/dependencies.py**

```python
import uuid

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import decode_token
from app.models.user import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/token", auto_error=False)


async def get_current_user(
    token: str | None = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db),
) -> User:
    if token is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )

    payload = decode_token(token)
    if payload is None or payload.get("type") != "access":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user_id = payload.get("sub")
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload",
        )

    result = await db.execute(select(User).where(User.id == uuid.UUID(user_id)))
    user = result.scalar_one_or_none()

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    return user
```

**Step 3: Write JWT tests**

Create `tests/test_security.py`:

```python
from app.core.security import create_access_token, create_refresh_token, decode_token


def test_create_and_decode_access_token():
    data = {"sub": "test-user-id"}
    token = create_access_token(data)
    payload = decode_token(token)
    assert payload is not None
    assert payload["sub"] == "test-user-id"
    assert payload["type"] == "access"


def test_create_and_decode_refresh_token():
    data = {"sub": "test-user-id"}
    token = create_refresh_token(data)
    payload = decode_token(token)
    assert payload is not None
    assert payload["sub"] == "test-user-id"
    assert payload["type"] == "refresh"


def test_decode_invalid_token():
    payload = decode_token("invalid-token")
    assert payload is None
```

**Step 4: Run tests**

Run: `pytest tests/test_security.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add app/core/security.py app/core/dependencies.py tests/test_security.py
git commit -m "feat: add JWT token creation/validation and auth dependencies"
```

---

### Task 6: Auth Service (Kakao/Naver OAuth)

**Files:**
- Create: `app/services/__init__.py`
- Create: `app/services/auth_service.py`

**Step 1: Create app/services/__init__.py (empty)**

```python
```

**Step 2: Create app/services/auth_service.py**

```python
import httpx
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.security import create_access_token, create_refresh_token
from app.models.user import User, UserRole
from app.schemas.auth import TokenResponse


async def get_kakao_user_info(code: str) -> dict:
    """Exchange Kakao auth code for user info."""
    async with httpx.AsyncClient() as client:
        # Get access token from Kakao
        token_response = await client.post(
            "https://kauth.kakao.com/oauth/token",
            data={
                "grant_type": "authorization_code",
                "client_id": settings.KAKAO_CLIENT_ID,
                "client_secret": settings.KAKAO_CLIENT_SECRET,
                "redirect_uri": settings.KAKAO_REDIRECT_URI,
                "code": code,
            },
        )
        token_data = token_response.json()
        access_token = token_data["access_token"]

        # Get user info from Kakao
        user_response = await client.get(
            "https://kapi.kakao.com/v2/user/me",
            headers={"Authorization": f"Bearer {access_token}"},
        )
        return user_response.json()


async def get_naver_user_info(code: str) -> dict:
    """Exchange Naver auth code for user info."""
    async with httpx.AsyncClient() as client:
        # Get access token from Naver
        token_response = await client.post(
            "https://nid.naver.com/oauth2.0/token",
            data={
                "grant_type": "authorization_code",
                "client_id": settings.NAVER_CLIENT_ID,
                "client_secret": settings.NAVER_CLIENT_SECRET,
                "code": code,
            },
        )
        token_data = token_response.json()
        access_token = token_data["access_token"]

        # Get user info from Naver
        user_response = await client.get(
            "https://openapi.naver.com/v1/nid/me",
            headers={"Authorization": f"Bearer {access_token}"},
        )
        return user_response.json()


async def authenticate_social(
    db: AsyncSession,
    provider: str,
    social_id: str,
    email: str,
    name: str,
) -> TokenResponse:
    """Find or create user from social login, return JWT tokens."""
    result = await db.execute(
        select(User).where(
            User.social_provider == provider, User.social_id == social_id
        )
    )
    user = result.scalar_one_or_none()

    if user is None:
        user = User(
            email=email,
            name=name,
            role=UserRole.CUSTOMER,
            social_provider=provider,
            social_id=social_id,
        )
        db.add(user)
        await db.flush()

    token_data = {"sub": str(user.id)}
    return TokenResponse(
        access_token=create_access_token(token_data),
        refresh_token=create_refresh_token(token_data),
    )
```

**Step 3: Write auth service test**

Create `tests/test_auth_service.py`:

```python
from app.core.security import create_refresh_token, decode_token
from app.schemas.auth import TokenResponse


def test_token_response_structure():
    token = TokenResponse(access_token="a", refresh_token="b")
    assert token.token_type == "bearer"
    assert token.access_token == "a"


def test_refresh_token_has_correct_type():
    token = create_refresh_token({"sub": "user-123"})
    payload = decode_token(token)
    assert payload["type"] == "refresh"
```

**Step 4: Run tests**

Run: `pytest tests/test_auth_service.py -v`
Expected: PASS

**Step 5: Commit**

```bash
git add app/services/ tests/test_auth_service.py
git commit -m "feat: add Kakao/Naver OAuth auth service"
```

---

### Task 7: Auth API Router

**Files:**
- Create: `app/api/__init__.py`
- Create: `app/api/v1/__init__.py`
- Create: `app/api/v1/auth.py`
- Modify: `app/main.py`

**Step 1: Create app/api/__init__.py and app/api/v1/__init__.py (empty)**

```python
```

**Step 2: Create app/api/v1/auth.py**

```python
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import create_access_token, decode_token
from app.schemas.auth import SocialLoginRequest, TokenRefreshRequest, TokenResponse
from app.services.auth_service import (
    authenticate_social,
    get_kakao_user_info,
    get_naver_user_info,
)

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/kakao", response_model=TokenResponse)
async def kakao_login(
    request: SocialLoginRequest,
    db: AsyncSession = Depends(get_db),
):
    """Kakao social login."""
    try:
        kakao_user = await get_kakao_user_info(request.code)
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to authenticate with Kakao",
        )

    kakao_account = kakao_user.get("kakao_account", {})
    return await authenticate_social(
        db=db,
        provider="kakao",
        social_id=str(kakao_user["id"]),
        email=kakao_account.get("email", ""),
        name=kakao_account.get("profile", {}).get("nickname", ""),
    )


@router.post("/naver", response_model=TokenResponse)
async def naver_login(
    request: SocialLoginRequest,
    db: AsyncSession = Depends(get_db),
):
    """Naver social login."""
    try:
        naver_data = await get_naver_user_info(request.code)
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to authenticate with Naver",
        )

    naver_user = naver_data.get("response", {})
    return await authenticate_social(
        db=db,
        provider="naver",
        social_id=naver_user.get("id", ""),
        email=naver_user.get("email", ""),
        name=naver_user.get("name", ""),
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(request: TokenRefreshRequest):
    """Refresh JWT access token."""
    payload = decode_token(request.refresh_token)
    if payload is None or payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token",
        )

    token_data = {"sub": payload["sub"]}
    return TokenResponse(
        access_token=create_access_token(token_data),
        refresh_token=request.refresh_token,
    )
```

**Step 3: Update app/main.py to include router**

```python
from fastapi import FastAPI

from app.api.v1.auth import router as auth_router

app = FastAPI(
    title="Wash Now API",
    description="Gig economy smart laundry service",
    version="0.1.0",
)

app.include_router(auth_router, prefix="/api/v1")


@app.get("/health")
async def health_check():
    return {"status": "ok"}
```

**Step 4: Write router test**

Create `tests/test_auth_router.py`:

```python
import pytest
from httpx import ASGITransport, AsyncClient

from app.core.security import create_refresh_token
from app.main import app


@pytest.mark.asyncio
async def test_refresh_token_endpoint():
    refresh = create_refresh_token({"sub": "test-user-id"})
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        response = await client.post(
            "/api/v1/auth/refresh",
            json={"refresh_token": refresh},
        )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_refresh_token_invalid():
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        response = await client.post(
            "/api/v1/auth/refresh",
            json={"refresh_token": "invalid-token"},
        )
    assert response.status_code == 401
```

**Step 5: Run tests**

Run: `pytest tests/test_auth_router.py -v`
Expected: PASS

**Step 6: Commit**

```bash
git add app/api/ app/main.py tests/test_auth_router.py
git commit -m "feat: add auth API router with social login and token refresh"
```

---

### Task 8: Users API Router

**Files:**
- Create: `app/api/v1/users.py`
- Modify: `app/main.py`

**Step 1: Create app/api/v1/users.py**

```python
from fastapi import APIRouter, Depends, HTTPException, status
from geoalchemy2.functions import ST_MakePoint
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User, UserRole
from app.schemas.user import (
    UserLocationUpdate,
    UserResponse,
    UserStatusUpdate,
    UserUpdate,
)

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserResponse)
async def get_my_profile(current_user: User = Depends(get_current_user)):
    """Get current user's profile."""
    return current_user


@router.patch("/me", response_model=UserResponse)
async def update_my_profile(
    update: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update current user's profile."""
    if update.name is not None:
        current_user.name = update.name
    if update.phone is not None:
        current_user.phone = update.phone
    await db.flush()
    return current_user


@router.patch("/me/location", response_model=UserResponse)
async def update_my_location(
    update: UserLocationUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update crew's current GPS location."""
    if current_user.role != UserRole.CREW:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only crew members can update location",
        )
    current_user.location = ST_MakePoint(update.longitude, update.latitude)
    await db.flush()
    return current_user


@router.patch("/me/status", response_model=UserResponse)
async def update_my_status(
    update: UserStatusUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update crew's activity status (active/idle/offline)."""
    if current_user.role != UserRole.CREW:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only crew members can update status",
        )
    current_user.status = update.status
    await db.flush()
    return current_user
```

**Step 2: Update app/main.py**

```python
from fastapi import FastAPI

from app.api.v1.auth import router as auth_router
from app.api.v1.users import router as users_router

app = FastAPI(
    title="Wash Now API",
    description="Gig economy smart laundry service",
    version="0.1.0",
)

app.include_router(auth_router, prefix="/api/v1")
app.include_router(users_router, prefix="/api/v1")


@app.get("/health")
async def health_check():
    return {"status": "ok"}
```

**Step 3: Commit**

```bash
git add app/api/v1/users.py app/main.py
git commit -m "feat: add users API router with profile, location, status endpoints"
```

---

### Task 9: Order Service & API Router

**Files:**
- Create: `app/services/order_service.py`
- Create: `app/api/v1/orders.py`
- Modify: `app/main.py`

**Step 1: Create app/services/order_service.py**

```python
import uuid

from geoalchemy2.functions import ST_MakePoint
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.log import OrderLog
from app.models.order import Order, OrderStatus

# Valid status transitions
VALID_TRANSITIONS: dict[OrderStatus, list[OrderStatus]] = {
    OrderStatus.ORDERED: [OrderStatus.MATCHING, OrderStatus.CANCELED],
    OrderStatus.MATCHING: [OrderStatus.PICKED_UP, OrderStatus.CANCELED],
    OrderStatus.PICKED_UP: [OrderStatus.WASHING, OrderStatus.CANCELED],
    OrderStatus.WASHING: [OrderStatus.DELIVERING],
    OrderStatus.DELIVERING: [OrderStatus.DELIVERED],
    OrderStatus.DELIVERED: [],
    OrderStatus.CANCELED: [],
}


async def create_order(
    db: AsyncSession,
    customer_id: uuid.UUID,
    pickup_address: str,
    pickup_lat: float,
    pickup_lng: float,
    delivery_address: str,
    delivery_lat: float,
    delivery_lng: float,
    memo: str | None = None,
) -> Order:
    order = Order(
        customer_id=customer_id,
        status=OrderStatus.ORDERED,
        pickup_address=pickup_address,
        pickup_location=ST_MakePoint(pickup_lng, pickup_lat),
        delivery_address=delivery_address,
        delivery_location=ST_MakePoint(delivery_lng, delivery_lat),
        memo=memo,
    )
    db.add(order)
    await db.flush()
    return order


async def get_user_orders(
    db: AsyncSession, user_id: uuid.UUID, role: str
) -> list[Order]:
    if role == "customer":
        stmt = select(Order).where(Order.customer_id == user_id)
    else:
        stmt = select(Order).where(Order.crew_id == user_id)
    stmt = stmt.order_by(Order.created_at.desc())
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def get_order_by_id(db: AsyncSession, order_id: uuid.UUID) -> Order | None:
    stmt = (
        select(Order)
        .where(Order.id == order_id)
        .options(selectinload(Order.logs))
    )
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def update_order_status(
    db: AsyncSession,
    order: Order,
    new_status: OrderStatus,
) -> Order:
    allowed = VALID_TRANSITIONS.get(order.status, [])
    if new_status not in allowed:
        raise ValueError(
            f"Cannot transition from {order.status.value} to {new_status.value}"
        )

    order.status = new_status

    log = OrderLog(order_id=order.id, status=new_status.value)
    db.add(log)

    await db.flush()
    return order


async def add_order_log(
    db: AsyncSession,
    order_id: uuid.UUID,
    status: str,
    photo_url: str | None = None,
    note: str | None = None,
) -> OrderLog:
    log = OrderLog(
        order_id=order_id,
        status=status,
        photo_url=photo_url,
        note=note,
    )
    db.add(log)
    await db.flush()
    return log
```

**Step 2: Create app/api/v1/orders.py**

```python
import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.order import OrderStatus
from app.models.user import User
from app.schemas.order import (
    OrderCreate,
    OrderLogCreate,
    OrderLogResponse,
    OrderResponse,
    OrderStatusUpdate,
)
from app.services.order_service import (
    add_order_log,
    create_order,
    get_order_by_id,
    get_user_orders,
    update_order_status,
)

router = APIRouter(prefix="/orders", tags=["orders"])


@router.post("/", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
async def create_new_order(
    order_in: OrderCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new laundry order (customer only)."""
    order = await create_order(
        db=db,
        customer_id=current_user.id,
        pickup_address=order_in.pickup_address,
        pickup_lat=order_in.pickup_latitude,
        pickup_lng=order_in.pickup_longitude,
        delivery_address=order_in.delivery_address,
        delivery_lat=order_in.delivery_latitude,
        delivery_lng=order_in.delivery_longitude,
        memo=order_in.memo,
    )
    return order


@router.get("/", response_model=list[OrderResponse])
async def list_my_orders(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List orders for the current user (filtered by role)."""
    return await get_user_orders(db, current_user.id, current_user.role.value)


@router.get("/{order_id}", response_model=OrderResponse)
async def get_order(
    order_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get order details."""
    order = await get_order_by_id(db, order_id)
    if order is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Order not found"
        )
    if order.customer_id != current_user.id and order.crew_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this order",
        )
    return order


@router.patch("/{order_id}/status", response_model=OrderResponse)
async def change_order_status(
    order_id: uuid.UUID,
    status_update: OrderStatusUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update order status (crew or customer for cancellation)."""
    order = await get_order_by_id(db, order_id)
    if order is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Order not found"
        )

    try:
        order = await update_order_status(db, order, status_update.status)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    return order


@router.post("/{order_id}/logs", response_model=OrderLogResponse)
async def create_order_log(
    order_id: uuid.UUID,
    log_in: OrderLogCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Add a log entry (photo/note) to an order (crew only)."""
    order = await get_order_by_id(db, order_id)
    if order is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Order not found"
        )
    if order.crew_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only assigned crew can add logs",
        )

    log = await add_order_log(
        db=db,
        order_id=order_id,
        status=order.status.value,
        photo_url=log_in.photo_url,
        note=log_in.note,
    )
    return log


@router.delete("/{order_id}", status_code=status.HTTP_204_NO_CONTENT)
async def cancel_order(
    order_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Cancel an order (customer only, before washing)."""
    order = await get_order_by_id(db, order_id)
    if order is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Order not found"
        )
    if order.customer_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the customer can cancel this order",
        )

    try:
        await update_order_status(db, order, OrderStatus.CANCELED)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
```

**Step 3: Update app/main.py**

```python
from fastapi import FastAPI

from app.api.v1.auth import router as auth_router
from app.api.v1.orders import router as orders_router
from app.api.v1.users import router as users_router

app = FastAPI(
    title="Wash Now API",
    description="Gig economy smart laundry service",
    version="0.1.0",
)

app.include_router(auth_router, prefix="/api/v1")
app.include_router(users_router, prefix="/api/v1")
app.include_router(orders_router, prefix="/api/v1")


@app.get("/health")
async def health_check():
    return {"status": "ok"}
```

**Step 4: Write order service tests**

Create `tests/test_order_service.py`:

```python
from app.models.order import OrderStatus
from app.services.order_service import VALID_TRANSITIONS


def test_valid_transitions_from_ordered():
    assert OrderStatus.MATCHING in VALID_TRANSITIONS[OrderStatus.ORDERED]
    assert OrderStatus.CANCELED in VALID_TRANSITIONS[OrderStatus.ORDERED]


def test_cannot_transition_from_delivered():
    assert VALID_TRANSITIONS[OrderStatus.DELIVERED] == []


def test_cannot_transition_from_canceled():
    assert VALID_TRANSITIONS[OrderStatus.CANCELED] == []


def test_washing_cannot_be_canceled():
    assert OrderStatus.CANCELED not in VALID_TRANSITIONS[OrderStatus.WASHING]
```

**Step 5: Run tests**

Run: `pytest tests/test_order_service.py -v`
Expected: PASS

**Step 6: Commit**

```bash
git add app/services/order_service.py app/api/v1/orders.py app/main.py tests/test_order_service.py
git commit -m "feat: add order service with status transitions and orders API router"
```

---

### Task 10: Matching Service & API Router

**Files:**
- Create: `app/services/matching_service.py`
- Create: `app/api/v1/matching.py`
- Modify: `app/main.py`

**Step 1: Create app/services/matching_service.py**

```python
import uuid

from geoalchemy2.functions import ST_DWithin, ST_Distance, ST_MakePoint
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.order import Order, OrderStatus
from app.models.user import User, UserRole, UserStatus


async def find_nearby_crews(
    db: AsyncSession,
    pickup_lat: float,
    pickup_lng: float,
    radius_meters: int = 2000,
) -> list[User]:
    """Find active crew members within radius of pickup location."""
    pickup_point = ST_MakePoint(pickup_lng, pickup_lat)

    stmt = (
        select(User)
        .where(
            User.role == UserRole.CREW,
            User.status == UserStatus.ACTIVE,
            User.location.isnot(None),
            ST_DWithin(User.location, pickup_point, radius_meters),
        )
        .order_by(ST_Distance(User.location, pickup_point))
    )

    result = await db.execute(stmt)
    return list(result.scalars().all())


async def accept_order(
    db: AsyncSession,
    order_id: uuid.UUID,
    crew_id: uuid.UUID,
) -> Order:
    """Crew accepts a matching request."""
    stmt = select(Order).where(
        Order.id == order_id,
        Order.status == OrderStatus.MATCHING,
    )
    result = await db.execute(stmt)
    order = result.scalar_one_or_none()

    if order is None:
        raise ValueError("Order not found or not in matching status")

    order.crew_id = crew_id
    order.status = OrderStatus.PICKED_UP
    await db.flush()
    return order


async def reject_order(
    db: AsyncSession,
    order_id: uuid.UUID,
    crew_id: uuid.UUID,
) -> None:
    """Crew rejects a matching request. (placeholder for tracking rejections)"""
    pass
```

**Step 2: Create app/api/v1/matching.py**

```python
import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.order import OrderStatus
from app.models.user import User, UserRole
from app.schemas.order import OrderResponse
from app.services.matching_service import accept_order, find_nearby_crews
from app.services.order_service import get_order_by_id, update_order_status

router = APIRouter(prefix="/matching", tags=["matching"])


@router.post("/request", response_model=OrderResponse)
async def request_matching(
    order_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Initiate crew matching for an order."""
    order = await get_order_by_id(db, order_id)
    if order is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Order not found"
        )
    if order.customer_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the order owner can request matching",
        )

    try:
        order = await update_order_status(db, order, OrderStatus.MATCHING)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    # TODO: Background task to notify nearby crews
    return order


@router.post("/accept/{order_id}", response_model=OrderResponse)
async def accept_matching(
    order_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Crew accepts a matching request."""
    if current_user.role != UserRole.CREW:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only crew members can accept orders",
        )

    try:
        order = await accept_order(db, order_id, current_user.id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    return order


@router.post("/reject/{order_id}", status_code=status.HTTP_204_NO_CONTENT)
async def reject_matching(
    order_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Crew rejects a matching request."""
    if current_user.role != UserRole.CREW:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only crew members can reject orders",
        )
    # Record rejection (for future analytics)
```

**Step 3: Update app/main.py**

```python
from fastapi import FastAPI

from app.api.v1.auth import router as auth_router
from app.api.v1.matching import router as matching_router
from app.api.v1.orders import router as orders_router
from app.api.v1.users import router as users_router

app = FastAPI(
    title="Wash Now API",
    description="Gig economy smart laundry service",
    version="0.1.0",
)

app.include_router(auth_router, prefix="/api/v1")
app.include_router(users_router, prefix="/api/v1")
app.include_router(orders_router, prefix="/api/v1")
app.include_router(matching_router, prefix="/api/v1")


@app.get("/health")
async def health_check():
    return {"status": "ok"}
```

**Step 4: Commit**

```bash
git add app/services/matching_service.py app/api/v1/matching.py app/main.py
git commit -m "feat: add crew matching service with PostGIS proximity search"
```

---

### Task 11: Laundromat Service (Google Places API)

**Files:**
- Create: `app/services/laundromat_service.py`
- Create: `app/api/v1/laundromats.py`
- Modify: `app/main.py`

**Step 1: Create app/services/laundromat_service.py**

```python
import httpx

from app.core.config import settings
from app.schemas.laundromat import LaundromatResponse

GOOGLE_PLACES_NEARBY_URL = "https://maps.googleapis.com/maps/api/place/nearbysearch/json"
GOOGLE_PLACE_DETAILS_URL = "https://maps.googleapis.com/maps/api/place/details/json"


async def search_nearby_laundromats(
    latitude: float,
    longitude: float,
    radius: int = 2000,
) -> list[LaundromatResponse]:
    """Search nearby coin laundromats using Google Places API."""
    async with httpx.AsyncClient() as client:
        response = await client.get(
            GOOGLE_PLACES_NEARBY_URL,
            params={
                "location": f"{latitude},{longitude}",
                "radius": radius,
                "type": "laundry",
                "keyword": "코인 빨래방",
                "key": settings.GOOGLE_MAPS_API_KEY,
                "language": "ko",
            },
        )
        data = response.json()

    results = []
    for place in data.get("results", []):
        loc = place.get("geometry", {}).get("location", {})
        opening = place.get("opening_hours", {})
        results.append(
            LaundromatResponse(
                place_id=place["place_id"],
                name=place["name"],
                address=place.get("vicinity", ""),
                latitude=loc.get("lat", 0),
                longitude=loc.get("lng", 0),
                is_open_now=opening.get("open_now"),
                rating=place.get("rating"),
            )
        )

    return results


async def get_laundromat_details(place_id: str) -> LaundromatResponse | None:
    """Get detailed info for a specific laundromat."""
    async with httpx.AsyncClient() as client:
        response = await client.get(
            GOOGLE_PLACE_DETAILS_URL,
            params={
                "place_id": place_id,
                "fields": "name,formatted_address,geometry,opening_hours,rating,place_id",
                "key": settings.GOOGLE_MAPS_API_KEY,
                "language": "ko",
            },
        )
        data = response.json()

    result = data.get("result")
    if result is None:
        return None

    loc = result.get("geometry", {}).get("location", {})
    hours = result.get("opening_hours", {})

    return LaundromatResponse(
        place_id=result["place_id"],
        name=result["name"],
        address=result.get("formatted_address", ""),
        latitude=loc.get("lat", 0),
        longitude=loc.get("lng", 0),
        is_open_now=hours.get("open_now"),
        rating=result.get("rating"),
        opening_hours=hours.get("weekday_text"),
    )
```

**Step 2: Create app/api/v1/laundromats.py**

```python
from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.laundromat import LaundromatResponse
from app.services.laundromat_service import (
    get_laundromat_details,
    search_nearby_laundromats,
)

router = APIRouter(prefix="/laundromats", tags=["laundromats"])


@router.get("/nearby", response_model=list[LaundromatResponse])
async def get_nearby_laundromats(
    lat: float = Query(..., description="Latitude"),
    lng: float = Query(..., description="Longitude"),
    radius: int = Query(2000, description="Search radius in meters"),
    current_user: User = Depends(get_current_user),
):
    """Search nearby coin laundromats via Google Places API."""
    return await search_nearby_laundromats(lat, lng, radius)


@router.get("/{place_id}", response_model=LaundromatResponse)
async def get_laundromat_detail(
    place_id: str,
    current_user: User = Depends(get_current_user),
):
    """Get detailed info for a specific laundromat."""
    result = await get_laundromat_details(place_id)
    if result is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Laundromat not found",
        )
    return result
```

**Step 3: Update app/main.py**

```python
from fastapi import FastAPI

from app.api.v1.auth import router as auth_router
from app.api.v1.laundromats import router as laundromats_router
from app.api.v1.matching import router as matching_router
from app.api.v1.orders import router as orders_router
from app.api.v1.users import router as users_router

app = FastAPI(
    title="Wash Now API",
    description="Gig economy smart laundry service",
    version="0.1.0",
)

app.include_router(auth_router, prefix="/api/v1")
app.include_router(users_router, prefix="/api/v1")
app.include_router(orders_router, prefix="/api/v1")
app.include_router(matching_router, prefix="/api/v1")
app.include_router(laundromats_router, prefix="/api/v1")


@app.get("/health")
async def health_check():
    return {"status": "ok"}
```

**Step 4: Write laundromat schema test**

Create `tests/test_laundromat.py`:

```python
from app.schemas.laundromat import LaundromatResponse


def test_laundromat_response():
    laundromat = LaundromatResponse(
        place_id="ChIJ123",
        name="세탁왕 코인 빨래방",
        address="서울시 강남구 역삼동 123",
        latitude=37.4979,
        longitude=127.0276,
        is_open_now=True,
        rating=4.2,
    )
    assert laundromat.is_open_now is True
    assert laundromat.distance_meters is None
```

**Step 5: Run tests**

Run: `pytest tests/test_laundromat.py -v`
Expected: PASS

**Step 6: Commit**

```bash
git add app/services/laundromat_service.py app/api/v1/laundromats.py app/main.py tests/test_laundromat.py
git commit -m "feat: add laundromat service with Google Places API integration"
```

---

### Task 12: Alembic Migration Setup

**Files:**
- Create: `alembic.ini`
- Create: `alembic/env.py`
- Create: `alembic/versions/.gitkeep`

**Step 1: Initialize Alembic**

Run:
```bash
cd /Users/herald/Projects/apps/wash-now
pip install alembic
alembic init alembic
```

**Step 2: Update alembic/env.py**

Replace the generated `alembic/env.py` with:

```python
import asyncio
from logging.config import fileConfig

from alembic import context
from sqlalchemy import pool
from sqlalchemy.ext.asyncio import async_engine_from_config

from app.core.config import settings
from app.core.database import Base
from app.models import Order, OrderLog, User  # noqa: F401

config = context.config
config.set_main_option("sqlalchemy.url", settings.DATABASE_URL)

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection):
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)
    await connectable.dispose()


def run_migrations_online() -> None:
    asyncio.run(run_async_migrations())


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
```

**Step 3: Update alembic.ini**

Ensure `sqlalchemy.url` line exists (will be overridden by env.py):
```ini
sqlalchemy.url = postgresql+asyncpg://washnow:washnow@localhost:5432/washnow
```

**Step 4: Commit**

```bash
git add alembic/ alembic.ini
git commit -m "feat: configure Alembic for async PostgreSQL migrations"
```

---

### Task 13: Docker Compose & Nginx Setup

**Files:**
- Create: `Dockerfile`
- Create: `docker-compose.yml`
- Create: `nginx/nginx.conf`

**Step 1: Create Dockerfile**

```dockerfile
FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc libpq-dev && \
    rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**Step 2: Create docker-compose.yml**

```yaml
services:
  app:
    build: .
    ports:
      - "8000:8000"
    env_file:
      - .env
    depends_on:
      db:
        condition: service_healthy
      redis:
        condition: service_healthy
    volumes:
      - .:/app
    command: uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

  db:
    image: postgis/postgis:16-3.4
    environment:
      POSTGRES_USER: washnow
      POSTGRES_PASSWORD: washnow
      POSTGRES_DB: washnow
    ports:
      - "5432:5432"
    volumes:
      - pgdata:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U washnow"]
      interval: 5s
      timeout: 5s
      retries: 5

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 5s
      timeout: 5s
      retries: 5

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
    volumes:
      - ./nginx/nginx.conf:/etc/nginx/conf.d/default.conf
    depends_on:
      - app

volumes:
  pgdata:
```

**Step 3: Create nginx/nginx.conf**

```nginx
upstream washnow_api {
    server app:8000;
}

server {
    listen 80;
    server_name localhost;

    client_max_body_size 10M;

    location / {
        proxy_pass http://washnow_api;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /ws {
        proxy_pass http://washnow_api;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
    }
}
```

**Step 4: Commit**

```bash
git add Dockerfile docker-compose.yml nginx/
git commit -m "feat: add Docker Compose with PostGIS, Redis, Nginx setup"
```

---

### Task 14: Notification Service (Placeholder)

**Files:**
- Create: `app/services/notification_service.py`

**Step 1: Create app/services/notification_service.py**

```python
import uuid


async def notify_crew_new_order(crew_id: uuid.UUID, order_id: uuid.UUID) -> None:
    """Send push notification to crew about new matching request.

    TODO (Phase 2): Integrate FCM push notifications.
    Currently logs the notification for development.
    """
    print(f"[NOTIFY] Crew {crew_id}: New order {order_id} available for matching")


async def notify_customer_status(
    customer_id: uuid.UUID, order_id: uuid.UUID, status: str
) -> None:
    """Send push notification to customer about order status change.

    TODO (Phase 2): Integrate FCM push notifications.
    """
    print(f"[NOTIFY] Customer {customer_id}: Order {order_id} status → {status}")
```

**Step 2: Commit**

```bash
git add app/services/notification_service.py
git commit -m "feat: add placeholder notification service for Phase 2 FCM integration"
```

---

### Task 15: Integration Test Setup with Test Database

**Files:**
- Create: `tests/conftest.py`
- Modify: `tests/test_health.py`

**Step 1: Create tests/conftest.py**

```python
import asyncio
from collections.abc import AsyncGenerator

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.database import Base, get_db
from app.main import app

# Use SQLite for tests (no PostGIS, but sufficient for logic tests)
TEST_DATABASE_URL = "sqlite+aiosqlite:///./test.db"

engine = create_async_engine(TEST_DATABASE_URL, echo=False)
TestSessionLocal = async_sessionmaker(engine, expire_on_commit=False)


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(autouse=True)
async def setup_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


async def override_get_db() -> AsyncGenerator[AsyncSession, None]:
    async with TestSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture
async def client() -> AsyncGenerator[AsyncClient, None]:
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as c:
        yield c


@pytest.fixture
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    async with TestSessionLocal() as session:
        yield session
```

**Step 2: Update tests/test_health.py to use fixture**

```python
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_health_check(client: AsyncClient):
    response = await client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
```

**Step 3: Run all tests**

Run: `pytest tests/ -v`
Expected: All PASS

**Step 4: Commit**

```bash
git add tests/
git commit -m "feat: add integration test setup with SQLite test database"
```

---

### Task 16: CI/CD with GitHub Actions

**Files:**
- Create: `.github/workflows/ci.yml`

**Step 1: Create .github/workflows/ci.yml**

```yaml
name: CI

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest

    services:
      postgres:
        image: postgis/postgis:16-3.4
        env:
          POSTGRES_USER: washnow
          POSTGRES_PASSWORD: washnow
          POSTGRES_DB: washnow_test
        ports:
          - 5432:5432
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5

      redis:
        image: redis:7-alpine
        ports:
          - 6379:6379
        options: >-
          --health-cmd "redis-cli ping"
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5

    steps:
      - uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.11"

      - name: Install dependencies
        run: |
          pip install -r requirements.txt -r requirements-dev.txt

      - name: Run tests
        env:
          DATABASE_URL: postgresql+asyncpg://washnow:washnow@localhost:5432/washnow_test
          REDIS_URL: redis://localhost:6379/0
          SECRET_KEY: test-secret-key
        run: |
          pytest tests/ -v --tb=short

      - name: Lint
        run: |
          pip install ruff
          ruff check app/ tests/
```

**Step 2: Commit**

```bash
git add .github/
git commit -m "feat: add GitHub Actions CI with PostgreSQL and Redis services"
```

---

## Summary: Task Dependency Order

```
Task 1:  Project Scaffolding
  └─ Task 2:  Core Config & Database
       └─ Task 3:  Database Models
            ├─ Task 4:  Pydantic Schemas
            └─ Task 5:  JWT Security
                 └─ Task 6:  Auth Service
                      └─ Task 7:  Auth API Router
                           └─ Task 8:  Users API Router
                                └─ Task 9:  Order Service & API
                                     └─ Task 10: Matching Service & API
                                          └─ Task 11: Laundromat Service
Task 12: Alembic (after Task 3)
Task 13: Docker Compose (independent)
Task 14: Notification Service (independent)
Task 15: Integration Tests (after Task 11)
Task 16: GitHub Actions CI (after Task 15)
```

**Parallelizable tasks:**
- Tasks 12, 13, 14 can run in parallel with Tasks 8-11
- Tasks 4 and 5 can run in parallel after Task 3
