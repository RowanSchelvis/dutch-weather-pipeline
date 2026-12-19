import pytest
from requests.exceptions import RetryError

from src.ingest import create_session


def test_session_has_retry_policy():
    with create_session() as session:
        adapter = session.get_adapter("https://")
        retry_policy = adapter.max_retries

        assert retry_policy.total == 3
        assert retry_policy.backoff_factor == 1
        assert 503 in retry_policy.status_forcelist


def test_session_retries_on_503(httpserver):
    httpserver.expect_ordered_request(
        "/weather"
    ).respond_with_data(
        "Service unavailable",
        status=503,
    )

    httpserver.expect_ordered_request(
        "/weather"
    ).respond_with_json(
        {"temperature": 15},
        status=200,
    )

    with create_session() as session:
        response = session.get(
            httpserver.url_for("/weather"),
            timeout=5,
        )

    assert response.status_code == 200
    assert response.json() == {"temperature": 15}
    assert len(httpserver.log) == 2

    httpserver.check_assertions()


def test_session_does_not_retry_on_400(httpserver):
    httpserver.expect_ordered_request(
        "/weather"
    ).respond_with_data(
        "Bad request",
        status=400,
    )

    with create_session() as session:
        response = session.get(
            httpserver.url_for("/weather"),
            timeout=5,
        )

    assert response.status_code == 400
    assert len(httpserver.log) == 1

    httpserver.check_assertions()


def test_session_stops_after_max_retries(httpserver):
    httpserver.expect_request(
        "/weather"
    ).respond_with_data(
        "Service unavailable",
        status=503,
    )

    with create_session() as session:
        with pytest.raises(RetryError):
            session.get(
                httpserver.url_for("/weather"),
                timeout=5,
            )

    assert len(httpserver.log) == 4

    httpserver.check_assertions()