from app import app


def test_health_live():
    assert app.test_client().get("/health/live").status_code == 200
