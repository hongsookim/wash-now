# Wash Now

긱 이코노미 기반 스마트 세탁 플랫폼 API 서버

'지역 밀착형 크루'와 '동네 코인 빨래방'을 매칭하여 **기다림 없는 세탁 서비스**를 제공합니다.

## 주요 기능

- **소셜 로그인** - 카카오/네이버 OAuth + JWT 인증
- **주문 관리** - 세탁 주문 생성, 상태 전환, 이력 관리
- **크루 매칭** - PostGIS 기반 반경 2km 내 실시간 위치 매칭
- **빨래방 검색** - Google Places API 연동 주변 빨래방 조회
- **인증 사진** - 크루 작업 단계별 사진 업로드 (S3)

## 기술 스택

| 구성 요소 | 기술 |
|-----------|------|
| Framework | FastAPI 0.115 |
| ORM | SQLAlchemy 2.0 (Async) |
| Database | PostgreSQL 16 + PostGIS |
| Cache | Redis 7 |
| Auth | python-jose (JWT) + httpx (OAuth) |
| Migration | Alembic |
| Deploy | Docker Compose + Nginx + Uvicorn |
| Maps | Google Maps Platform (Places, Distance Matrix) |

## 프로젝트 구조

```
wash-now/
├── app/
│   ├── main.py              # FastAPI 앱 인스턴스
│   ├── core/                # 설정, DB, 보안, 의존성
│   ├── models/              # SQLAlchemy 모델 (User, Order, Log)
│   ├── schemas/             # Pydantic 스키마
│   ├── api/v1/              # API 라우터
│   └── services/            # 비즈니스 로직
├── alembic/                 # DB 마이그레이션
├── tests/                   # 테스트
├── docker-compose.yml       # PostgreSQL, Redis, Nginx
├── Dockerfile
└── nginx/
```

## 시작하기

### 사전 요구사항

- Python 3.10+
- PostgreSQL 16 (PostGIS 확장)
- Redis 7
- Docker & Docker Compose (선택)

### Docker로 실행

```bash
cp .env.example .env
# .env 파일에 API 키 및 시크릿 설정

docker compose up -d
```

### 로컬 개발 환경

```bash
# 가상환경 생성 및 활성화
python -m venv .venv
source .venv/bin/activate

# 의존성 설치
pip install -r requirements.txt
pip install -r requirements-dev.txt

# 환경변수 설정
cp .env.example .env

# DB 마이그레이션
alembic upgrade head

# 서버 실행
uvicorn app.main:app --reload
```

### API 문서

서버 실행 후 아래 URL에서 확인:

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API 엔드포인트

### 인증
| Method | Endpoint | 설명 |
|--------|----------|------|
| POST | `/api/v1/auth/kakao` | 카카오 로그인 |
| POST | `/api/v1/auth/naver` | 네이버 로그인 |
| POST | `/api/v1/auth/refresh` | 토큰 갱신 |

### 사용자
| Method | Endpoint | 설명 |
|--------|----------|------|
| GET | `/api/v1/users/me` | 프로필 조회 |
| PATCH | `/api/v1/users/me` | 프로필 수정 |
| PATCH | `/api/v1/users/me/location` | 위치 업데이트 |
| PATCH | `/api/v1/users/me/status` | 상태 변경 |

### 주문
| Method | Endpoint | 설명 |
|--------|----------|------|
| POST | `/api/v1/orders` | 주문 생성 |
| GET | `/api/v1/orders` | 주문 목록 |
| GET | `/api/v1/orders/{id}` | 주문 상세 |
| PATCH | `/api/v1/orders/{id}/status` | 상태 변경 |
| DELETE | `/api/v1/orders/{id}` | 주문 취소 |

### 매칭
| Method | Endpoint | 설명 |
|--------|----------|------|
| POST | `/api/v1/matching/request` | 매칭 요청 |
| POST | `/api/v1/matching/accept/{order_id}` | 매칭 수락 |
| POST | `/api/v1/matching/reject/{order_id}` | 매칭 거절 |

### 빨래방
| Method | Endpoint | 설명 |
|--------|----------|------|
| GET | `/api/v1/laundromats/nearby` | 주변 검색 |
| GET | `/api/v1/laundromats/{place_id}` | 상세 정보 |
| GET | `/api/v1/laundromats/route` | 최적 경로 |

## 주문 플로우

```
ordered → matching → picked_up → washing → delivering → delivered
   ↓
canceled
```

## 환경변수

`.env.example` 참고. 주요 항목:

| 변수 | 설명 |
|------|------|
| `DATABASE_URL` | PostgreSQL 연결 문자열 |
| `REDIS_URL` | Redis 연결 문자열 |
| `SECRET_KEY` | JWT 서명 키 |
| `KAKAO_CLIENT_ID` | 카카오 OAuth 앱 키 |
| `NAVER_CLIENT_ID` | 네이버 OAuth 앱 키 |
| `GOOGLE_MAPS_API_KEY` | Google Maps API 키 |

## 테스트

```bash
pytest
```

## 라이선스

MIT
