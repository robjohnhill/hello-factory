# id: 001-hello-world-http-service
# title: Hello world HTTP service: Acceptance scenarios
# status: approved
# owner:
# approved_by: autopilot
# supersedes:
# revised: 2026-12-22 by specs/002-change-greeting-text

# Rules:
# - At least one scenario per functional REQ-ID, tagged @REQ-<AREA>-<NNN>.
# - Tag production-critical, side-effect-safe scenarios @smoke (they run in production, P15).
# - Tag scenarios that cannot be automated @manual (excluded from CI runs).
# - Describe behaviour through the interfaces in design.md, never internal code.

Feature: Hello world HTTP service

  @smoke @REQ-HTTP-001 @REQ-HTTP-004
  Scenario: Greeting the visitor
    Given the service is running
    When a client sends a GET request to "/"
    Then the response status is 200
    And the response header "Content-Type" is "text/plain; charset=utf-8"
    And the response body is exactly "Hello from the software factory!"

  @smoke @REQ-HTTP-002 @REQ-HTTP-004
  Scenario: Health check succeeds
    Given the service is running
    When a client sends a GET request to "/health"
    Then the response status is 200
    And the response header "Content-Type" is "text/plain; charset=utf-8"
    And the response body is exactly "ok"

  @REQ-HTTP-003
  Scenario Outline: Unknown path is not found
    Given the service is running
    When a client sends a GET request to "<path>"
    Then the response status is 404

    Examples:
      | path            |
      | /does-not-exist |
      | /health/        |
      | /Health         |
      | /HEALTH         |

  @REQ-HTTP-003
  Scenario: A query string does not change which path matched
    Given the service is running
    When a client sends a GET request to "/?x=1"
    Then the response status is 200
    And the response body is exactly "Hello from the software factory!"
