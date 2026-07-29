import pytest

from builder_method import ApiRequestDirector, HttpRequestBuilder


def test_builds_a_request_directly() -> None:
    request = (
        HttpRequestBuilder()
        .method("post")
        .path("/v1/orders")
        .query_param("dry_run", "true")
        .header("Accept", "application/json")
        .header("X-Trace-Id", "abc123")
        .body('{"item":"book","quantity":2}')
        .build()
    )

    assert request.method == "POST"
    assert request.path == "/v1/orders"
    assert request.params == {"dry_run": "true"}
    assert request.header == {
        "Accept": "application/json",
        "X-Trace-Id": "abc123",
    }
    assert request.body == '{"item":"book","quantity":2}'


def test_director_builds_a_json_get_request() -> None:
    request = ApiRequestDirector().make_json_get(
        HttpRequestBuilder(),
        "/v1/books",
    )

    assert request.method == "GET"
    assert request.path == "/v1/books"
    assert request.params == {}
    assert request.header == {"Accept": "application/json"}
    assert request.body == ""


def test_director_builds_a_json_post_request() -> None:
    request = ApiRequestDirector().make_json_post(
        HttpRequestBuilder(),
        "/v1/books",
        '{"title":"Builder"}',
    )

    assert request.method == "POST"
    assert request.path == "/v1/books"
    assert request.params == {}
    assert request.header == {
        "Accept": "application/json",
        "Content-Type": "application/json",
    }
    assert request.body == '{"title":"Builder"}'


def test_duplicate_header_and_query_parameter_replace_previous_values() -> None:
    request = (
        HttpRequestBuilder()
        .method("GET")
        .path("/v1/books")
        .header("Accept", "text/plain")
        .header("Accept", "application/json")
        .query_param("limit", "10")
        .query_param("limit", "20")
        .build()
    )

    assert request.header == {"Accept": "application/json"}
    assert request.params == {"limit": "20"}


def test_built_request_is_independent_of_later_builder_changes() -> None:
    builder = (
        HttpRequestBuilder()
        .method("POST")
        .path("/v1/books")
        .header("Accept", "application/json")
        .query_param("draft", "true")
    )
    first_request = builder.build()

    builder.header("Accept", "text/plain").query_param("draft", "false")
    second_request = builder.build()

    assert first_request.header == {"Accept": "application/json"}
    assert first_request.params == {"draft": "true"}
    assert second_request.header == {"Accept": "text/plain"}
    assert second_request.params == {"draft": "false"}


def test_reset_returns_builder_and_removes_accumulated_state() -> None:
    builder = (
        HttpRequestBuilder()
        .method("POST")
        .path("/old")
        .header("X-Old", "value")
        .query_param("old", "value")
        .body("old body")
    )

    returned_builder = builder.reset()
    request = returned_builder.method("GET").path("/new").build()

    assert returned_builder is builder
    assert request.method == "GET"
    assert request.path == "/new"
    assert request.header == {}
    assert request.params == {}
    assert request.body == ""


@pytest.mark.parametrize(
    "builder",
    [
        pytest.param(HttpRequestBuilder().path("/v1/books"), id="missing method"),
        pytest.param(HttpRequestBuilder().method("GET"), id="missing path"),
        pytest.param(
            HttpRequestBuilder().method("GET").path("v1/books"),
            id="malformed path",
        ),
        pytest.param(
            HttpRequestBuilder().method("GET").path("/v1/books").body("content"),
            id="GET request with body",
        ),
    ],
)
def test_build_rejects_invalid_requests(builder: HttpRequestBuilder) -> None:
    with pytest.raises(ValueError):
        builder.build()


def test_rejects_an_empty_header_name_immediately() -> None:
    with pytest.raises(ValueError):
        HttpRequestBuilder().header("", "application/json")


def test_rejects_an_empty_query_parameter_name_immediately() -> None:
    with pytest.raises(ValueError):
        HttpRequestBuilder().query_param("", "value")
