from app.core.config import Settings


def test_settings_defaults():
    s = Settings(DATABASE_URL="postgresql+asyncpg://test:test@localhost/test")
    assert s.ALGORITHM == "HS256"
    assert s.ACCESS_TOKEN_EXPIRE_MINUTES == 30
    assert s.REFRESH_TOKEN_EXPIRE_DAYS == 7
