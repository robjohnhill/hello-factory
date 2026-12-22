"""Step definitions for the HTTP scenarios in
specs/001-hello-world-http-service/acceptance.feature
(REQ-HTTP-001, REQ-HTTP-002, REQ-HTTP-003, REQ-HTTP-004).

Per CLAUDE.md and design.md section 4.3: steps talk HTTP to `context.base_url`
only, never import `hello`. URLs are built by plain string concatenation
(never `urljoin`), and `urllib.error.HTTPError` is caught and read as the
response object so 4xx/5xx scenarios assert instead of erroring.
"""
import urllib.error
import urllib.request

from behave import given, then, when


@given('the service is running')
def step_service_is_running(context):
    """specs/environment.py:before_all already started or located the single
    instance and waited for /health; this step only asserts that happened."""
    assert getattr(context, "base_url", None), (
        "context.base_url is not set; specs/environment.py should have "
        "started or located the service before any scenario runs"
    )


@when('a client sends a GET request to "{target}"')
def step_send_get_request(context, target):
    url = context.base_url + target
    try:
        with urllib.request.urlopen(url) as response:
            context.response_status = response.status
            context.response_headers = response.headers
            context.response_body = response.read()
    except urllib.error.HTTPError as error:
        context.response_status = error.status
        context.response_headers = error.headers
        context.response_body = error.read()


@then('the response status is {code:d}')
def step_response_status_is(context, code):
    assert context.response_status == code, (
        f"expected status {code}, got {context.response_status}"
    )


@then('the response header "{name}" is "{value}"')
def step_response_header_is(context, name, value):
    actual = context.response_headers.get(name)
    assert actual == value, (
        f'expected header "{name}" to be "{value}", got "{actual}"'
    )


@then('the response body is exactly "{text}"')
def step_response_body_is_exactly(context, text):
    expected = text.encode("utf-8")
    assert context.response_body == expected, (
        f"expected body {expected!r}, got {context.response_body!r}"
    )
