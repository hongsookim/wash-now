# Wash Now - 서비스 설계 문서

> 작성일: 2026-03-22
> 상태: 승인됨

## 1. 서비스 개요

Wash Now는 '지역 밀착형 크루'와 '동네 코인 빨래방'을 매칭하여 기다림 없는 세탁 서비스를 제공하는 긱 이코노미 기반 스마트 세탁 플랫폼입니다.

### 핵심 가치
- 주변 코인 빨래방 맵 연동으로 크루 업무 효율 극대화
- 실시간 위치 기반 매칭으로 빠른 서비스 제공
- '기다림 없는 세탁'이라는 고객 경험

### MVP 범위 결정사항
- **플랫폼**: API 백엔드만 먼저 (프론트엔드 별도 진행)
- **인증**: JWT + 카카오/네이버 소셜 로그인
- **빨래방 데이터**: Google Places API 실시간 조회
- **결제**: MVP 제외 (Phase 3)
- **아키텍처**: 모놀리식 FastAPI

## 2. 기술 스택

| 구성 요소 | 선택 | 이유 |
|-----------|------|------|
| Framework | FastAPI 0.110+ | 비동기, 자동 API 문서, Pydantic 통합 |
| ORM | SQLAlchemy 2.0 (Async) | 비동기 지원, 성숙한 생태계 |
| DB | PostgreSQL 16 + PostGIS | 위치 기반 쿼리 (ST_DWithin 등) |
| Cache | Redis 7 | 크루 위치 캐싱, 매칭 큐 |
| 인증 | python-jose (JWT) + httpx (OAuth) | 카카오/네이버 소셜 로그인 |
| 마이그레이션 | Alembic | SQLAlchemy 기반 스키마 버전 관리 |
| 배포 | Docker Compose | PostgreSQL, Redis, FastAPI 컨테이너화 |
| 웹서버 | Nginx → Uvicorn | 리버스 프록시 + ASGI 서버 |
| Maps | Google Maps Platform | Places API, Distance Matrix API |

## 3. 프로젝트 구조

```
wash-now/
├── app/
│   ├── __init__.py
│   ├── main.py                    # FastAPI 앱 인스턴스, 미들웨어, 이벤트
│   ├── core/
│   │   ├── config.py              # Pydantic Settings (환경변수)
│   │   ├── database.py            # Async SQLAlchemy 엔진/세션
│   │   ├── security.py            # JWT 생성/검증, OAuth2 스킴
│   │   └── dependencies.py        # 공통 의존성 (get_db, get_current_user)
│   ├── models/
│   │   ├── user.py                # Users 테이블
│   │   ├── order.py               # Orders 테이블
│   │   └── log.py                 # OrderLogs 테이블
│   ├── schemas/
│   │   ├── user.py                # UserCreate, UserResponse 등
│   │   ├── order.py               # OrderCreate, OrderStatusUpdate 등
│   │   ├── laundromat.py          # LaundromatResponse
│   │   └── auth.py                # TokenResponse, SocialLoginRequest
│   ├── api/
│   │   └── v1/
│   │       ├── auth.py            # 소셜 로그인, 토큰 갱신
│   │       ├── users.py           # 프로필 조회/수정
│   │       ├── orders.py          # 주문 CRUD, 상태 전환
│   │       ├── laundromats.py     # 주변 빨래방 검색
│   │       └── matching.py        # 크루 매칭 로직
│   └── services/
│       ├── auth_service.py        # 카카오/네이버 OAuth 처리
│       ├── order_service.py       # 주문 비즈니스 로직
│       ├── matching_service.py    # 크루 매칭 알고리즘
│       ├── laundromat_service.py  # Google Places API 연동
│       └── notification_service.py # 알림 발송
├── alembic/                       # DB 마이그레이션
├── tests/
│   ├── conftest.py
│   ├── test_auth.py
│   ├── test_orders.py
│   └── test_laundromats.py
├── docker-compose.yml
├── Dockerfile
├── nginx/
│   └── nginx.conf
├── .env.example
├── requirements.txt
└── pyproject.toml
```

## 4. 데이터베이스 설계

### Users
| 컬럼 | 타입 | 설명 |
|-------|------|------|
| id | UUID (PK) | |
| email | VARCHAR UNIQUE | |
| name | VARCHAR | |
| phone | VARCHAR | |
| role | ENUM(customer, crew) | 회원 구분 |
| status | ENUM(active, idle, offline) | 활동 상태 |
| social_provider | VARCHAR | kakao / naver |
| social_id | VARCHAR | 소셜 고유 ID |
| location | GEOGRAPHY(Point, 4326) | 크루 현재 위치 (PostGIS) |
| created_at | TIMESTAMP | |
| updated_at | TIMESTAMP | |

### Orders
| 컬럼 | 타입 | 설명 |
|-------|------|------|
| id | UUID (PK) | |
| customer_id | UUID (FK→Users) | |
| crew_id | UUID (FK→Users) | nullable (매칭 전) |
| status | ENUM(ordered, matching, picked_up, washing, delivering, delivered, canceled) | 주문 상태 |
| pickup_address | VARCHAR | 수거지 주소 |
| pickup_location | GEOGRAPHY(Point) | 수거지 좌표 |
| delivery_address | VARCHAR | 배송지 주소 |
| delivery_location | GEOGRAPHY(Point) | 배송지 좌표 |
| memo | TEXT | 고객 메모 |
| estimated_at | TIMESTAMP | 예상 완료 시간 |
| created_at | TIMESTAMP | |
| updated_at | TIMESTAMP | |

### OrderLogs
| 컬럼 | 타입 | 설명 |
|-------|------|------|
| id | UUID (PK) | |
| order_id | UUID (FK→Orders) | |
| status | VARCHAR | 변경된 상태 |
| photo_url | VARCHAR | 크루 인증 사진 URL |
| note | TEXT | |
| created_at | TIMESTAMP | |

### 설계 결정사항
- **Users 테이블 통합**: customer와 crew를 role 컬럼으로 구분 (MVP 단순화)
- **PostGIS Geography**: 크루 위치와 수거/배송지를 GEOGRAPHY(Point, 4326)으로 저장
- **빨래방 테이블 없음**: Google Places API 실시간 조회 방식
- **OrderLogs**: 주문 상태 변경 이력 + 크루 인증 사진 감사 로그

## 5. API 엔드포인트

### 인증 (Auth)
| Method | Endpoint | 설명 |
|--------|----------|------|
| POST | `/api/v1/auth/kakao` | 카카오 소셜 로그인 |
| POST | `/api/v1/auth/naver` | 네이버 소셜 로그인 |
| POST | `/api/v1/auth/refresh` | JWT 토큰 갱신 |

### 사용자 (Users)
| Method | Endpoint | 설명 |
|--------|----------|------|
| GET | `/api/v1/users/me` | 내 프로필 조회 |
| PATCH | `/api/v1/users/me` | 프로필 수정 |
| PATCH | `/api/v1/users/me/location` | 크루 현재 위치 업데이트 |
| PATCH | `/api/v1/users/me/status` | 크루 활동 상태 변경 |

### 주문 (Orders)
| Method | Endpoint | 설명 |
|--------|----------|------|
| POST | `/api/v1/orders` | 세탁 주문 생성 (고객) |
| GET | `/api/v1/orders` | 내 주문 목록 조회 |
| GET | `/api/v1/orders/{id}` | 주문 상세 조회 |
| PATCH | `/api/v1/orders/{id}/status` | 주문 상태 변경 (크루) |
| POST | `/api/v1/orders/{id}/logs` | 인증 사진/로그 추가 (크루) |
| DELETE | `/api/v1/orders/{id}` | 주문 취소 |

### 매칭 (Matching)
| Method | Endpoint | 설명 |
|--------|----------|------|
| POST | `/api/v1/matching/request` | 주변 크루에게 매칭 요청 |
| POST | `/api/v1/matching/accept/{order_id}` | 크루 매칭 수락 |
| POST | `/api/v1/matching/reject/{order_id}` | 크루 매칭 거절 |

### 빨래방 (Laundromats)
| Method | Endpoint | 설명 |
|--------|----------|------|
| GET | `/api/v1/laundromats/nearby` | 주변 빨래방 검색 (lat, lng, radius) |
| GET | `/api/v1/laundromats/{place_id}` | 빨래방 상세 정보 |
| GET | `/api/v1/laundromats/route` | 최적 경로 추천 |

## 6. 핵심 비즈니스 플로우

### 주문 상태 전이
```
ordered → matching → picked_up → washing → delivering → delivered
                                                         ↗
ordered → canceled (어느 단계에서든 취소 가능, 단 washing 이후 제한)
```

### 매칭 알고리즘 (MVP)
1. 주문의 pickup_location 기준 반경 2km 내 status=active인 크루 조회 (PostGIS ST_DWithin)
2. 거리순 정렬하여 가장 가까운 크루부터 순차 매칭 요청
3. 60초 내 수락 없으면 다음 크루에게 전달
4. 모든 크루 거절 시 → 고객에게 "현재 가능한 크루가 없습니다" 알림

### 빨래방 추천 (Phase 2)
1. 크루 현재 위치 기준 반경 2km Google Places API 조회
2. opening_hours 파싱하여 현재 영업 중인 곳 필터링
3. Distance Matrix API로 수거지→빨래방→배송지 ETA 계산
4. 최적 동선 추천

## 7. 개발 Phase 로드맵

### Phase 1 - MVP (핵심 프로세스)
- 프로젝트 초기 설정 (FastAPI, PostgreSQL, Redis, Docker)
- 소셜 로그인 (카카오/네이버) + JWT 인증
- 사용자 CRUD (고객/크루 구분)
- 주문 생성 → 매칭 → 상태 전환 → 완료 (전체 플로우)
- 크루 인증 사진 업로드
- API 문서 (Swagger UI 자동 생성)

### Phase 2 - 최적화
- Google Places API 연동 (주변 빨래방 검색, 운영시간 필터)
- 최적 동선 추천 (Distance Matrix API)
- WebSocket 기반 실시간 크루 위치 추적
- 알림 시스템 (FCM 푸시 알림)

### Phase 3 - 확장
- 결제 연동 (Toss Payments)
- 관리자 대시보드 API
- 리뷰/평점 시스템
- 크루 정산 시스템
