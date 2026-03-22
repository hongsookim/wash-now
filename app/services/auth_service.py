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

        user_response = await client.get(
            "https://kapi.kakao.com/v2/user/me",
            headers={"Authorization": f"Bearer {access_token}"},
        )
        return user_response.json()


async def get_naver_user_info(code: str) -> dict:
    """Exchange Naver auth code for user info."""
    async with httpx.AsyncClient() as client:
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
