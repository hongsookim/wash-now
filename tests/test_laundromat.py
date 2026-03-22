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
