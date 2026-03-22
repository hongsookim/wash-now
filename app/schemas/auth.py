from pydantic import BaseModel


class SocialLoginRequest(BaseModel):
    code: str  # OAuth authorization code


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenRefreshRequest(BaseModel):
    refresh_token: str
