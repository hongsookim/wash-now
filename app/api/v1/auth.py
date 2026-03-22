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
