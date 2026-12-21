# id: 001-hello-world-http-service
# title: Hello world HTTP service: Acceptance scenarios
# status: draft
# owner:
# approved_by:
# supersedes:

# Rules:
# - At least one scenario per functional REQ-ID, tagged @REQ-<AREA>-<NNN>.
# - Tag production-critical, side-effect-safe scenarios @smoke (they run in production, P15).
# - Tag scenarios that cannot be automated @manual (excluded from CI runs).
# - Describe behaviour through the interfaces in design.md, never internal code.

Feature: Hello world HTTP service

  @smoke @REQ-HTTP-001
  Scenario: Greeting the visitor
    Given the service is running
    When a client sends a GET request to "/"
    Then the response status is 200
    And the response body is "Hello, world!"

  @smoke @REQ-HTTP-002
  Scenario: Health check succeeds
    Given the service is running
    When a client sends a GET request to "/health"
    Then the response status is 200
    And the response body is "ok"

  @REQ-HTTP-003
  Scenario: Unknown path is not found
    Given the service is running
    When a client sends a GET request to "/does-not-exist"
    Then the response status is 404
