"""Tests for httppilot tools."""

from __future__ import annotations

import httpx
import pytest
import respx

from httppilot.server import http_get, http_post, http_request


@respx.mock
def test_http_get_success() -> None:
    respx.get("https://example.com/api").mock(
        return_value=httpx.Response(200, json={"hello": "world"}, headers={"content-type": "application/json"})
    )
    result = http_get("https://example.com/api")
    assert result["status_code"] == 200
    assert result["json"] == {"hello": "world"}
    assert result["truncated"] is False


@respx.mock
def test_http_get_with_params() -> None:
    respx.get("https://example.com/search", params={"q": "test"}).mock(
        return_value=httpx.Response(200, text="results")
    )
    result = http_get("https://example.com/search", params={"q": "test"})
    assert result["status_code"] == 200


@respx.mock
def test_http_get_non_json_body() -> None:
    respx.get("https://example.com/text").mock(
        return_value=httpx.Response(200, text="plain text", headers={"content-type": "text/plain"})
    )
    result = http_get("https://example.com/text")
    assert result["body"] == "plain text"
    assert "json" not in result


@respx.mock
def test_http_get_error_status_still_returns_result() -> None:
    respx.get("https://example.com/not-found").mock(return_value=httpx.Response(404, text="Not Found"))
    result = http_get("https://example.com/not-found")
    assert result["status_code"] == 404
    assert "error" not in result


def test_http_get_timeout() -> None:
    with respx.mock:
        respx.get("https://example.com/slow").mock(side_effect=httpx.TimeoutException("timeout"))
        result = http_get("https://example.com/slow", timeout=1.0)
    assert result["error"]["code"] == "Timeout"


def test_http_get_request_error() -> None:
    with respx.mock:
        respx.get("https://example.com/fail").mock(side_effect=httpx.ConnectError("refused"))
        result = http_get("https://example.com/fail")
    assert result["error"]["code"] == "RequestError"


@respx.mock
def test_http_post_json_body() -> None:
    respx.post("https://example.com/api").mock(
        return_value=httpx.Response(201, json={"id": 1}, headers={"content-type": "application/json"})
    )
    result = http_post("https://example.com/api", json_body={"name": "test"})
    assert result["status_code"] == 201
    assert result["json"] == {"id": 1}


@respx.mock
def test_http_post_form_data() -> None:
    respx.post("https://example.com/form").mock(return_value=httpx.Response(200, text="ok"))
    result = http_post("https://example.com/form", form_data={"field": "value"})
    assert result["status_code"] == 200


def test_http_post_both_body_types_rejected() -> None:
    result = http_post("https://example.com/api", json_body={"a": 1}, form_data={"b": "2"})
    assert result["error"]["code"] == "InvalidArgument"


@respx.mock
def test_http_request_put() -> None:
    respx.put("https://example.com/resource/1").mock(return_value=httpx.Response(200, json={"updated": True}))
    result = http_request("PUT", "https://example.com/resource/1", json_body={"value": 42})
    assert result["status_code"] == 200


@respx.mock
def test_http_request_delete() -> None:
    respx.delete("https://example.com/resource/1").mock(return_value=httpx.Response(204, text=""))
    result = http_request("DELETE", "https://example.com/resource/1")
    assert result["status_code"] == 204


def test_http_request_both_bodies_rejected() -> None:
    result = http_request("POST", "https://example.com/api", json_body={"a": 1}, body="raw")
    assert result["error"]["code"] == "InvalidArgument"


@respx.mock
def test_truncation() -> None:
    from httppilot.server import _MAX_RESPONSE_BYTES

    large_body = "x" * (_MAX_RESPONSE_BYTES + 100)
    respx.get("https://example.com/large").mock(return_value=httpx.Response(200, text=large_body))
    result = http_get("https://example.com/large")
    assert result["truncated"] is True
    assert len(result["body"].encode("utf-8")) <= _MAX_RESPONSE_BYTES
