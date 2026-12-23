"""Unit tests for hello.app: handle() and split_target().

Covers REQ-HTTP-001, REQ-HTTP-002, REQ-HTTP-003 per design.md section 4.4.
"""

import unittest

from hello.app import GREETING, HEALTH, NOT_FOUND, ROUTES, handle, split_target


class SplitTargetTests(unittest.TestCase):
    def test_no_query_string(self) -> None:
        self.assertEqual(split_target("/"), "/")

    def test_query_string_is_discarded(self) -> None:
        self.assertEqual(split_target("/?x=1"), "/")
        self.assertEqual(split_target("/health?x=1"), "/health")

    def test_empty_target(self) -> None:
        self.assertEqual(split_target(""), "")

    def test_no_normalisation(self) -> None:
        # No trailing-slash stripping, no case folding.
        self.assertEqual(split_target("/health/"), "/health/")
        self.assertEqual(split_target("/Health"), "/Health")
        self.assertEqual(split_target("/HEALTH"), "/HEALTH")


class HandleTests(unittest.TestCase):
    # REQ-HTTP-001
    def test_root_path(self) -> None:
        self.assertEqual(handle("/"), GREETING)
        self.assertEqual(handle("/").status, 200)
        self.assertEqual(handle("/").body, b"Hello from the software factory!")
        self.assertEqual(handle("/").content_type, "text/plain; charset=utf-8")

    # REQ-HTTP-001, REQ-HTTP-003 (query string does not change the match)
    def test_root_path_with_query_string(self) -> None:
        self.assertEqual(handle("/?x=1"), GREETING)

    # REQ-HTTP-002
    def test_health_path(self) -> None:
        self.assertEqual(handle("/health"), HEALTH)
        self.assertEqual(handle("/health").status, 200)
        self.assertEqual(handle("/health").body, b"ok")
        self.assertEqual(handle("/health").content_type, "text/plain; charset=utf-8")

    # REQ-HTTP-002, REQ-HTTP-003 (query string does not change the match)
    def test_health_path_with_query_string(self) -> None:
        self.assertEqual(handle("/health?x=1"), HEALTH)

    # REQ-HTTP-003: trailing slash is a different, unknown path
    def test_health_with_trailing_slash_is_not_found(self) -> None:
        self.assertEqual(handle("/health/"), NOT_FOUND)
        self.assertEqual(handle("/health/").status, 404)

    # REQ-HTTP-003: a different case is a different, unknown path
    def test_health_different_case_is_not_found(self) -> None:
        self.assertEqual(handle("/Health"), NOT_FOUND)
        self.assertEqual(handle("/Health").status, 404)
        self.assertEqual(handle("/HEALTH"), NOT_FOUND)
        self.assertEqual(handle("/HEALTH").status, 404)

    # REQ-HTTP-003: any other unknown path
    def test_unknown_path_is_not_found(self) -> None:
        self.assertEqual(handle("/does-not-exist"), NOT_FOUND)
        self.assertEqual(handle("/does-not-exist").status, 404)

    # REQ-HTTP-003: empty path
    def test_empty_path_is_not_found(self) -> None:
        self.assertEqual(handle(""), NOT_FOUND)
        self.assertEqual(handle("").status, 404)


class ConstantsTests(unittest.TestCase):
    def test_greeting(self) -> None:
        self.assertEqual(GREETING.status, 200)
        self.assertEqual(GREETING.body, b"Hello from the software factory!")
        self.assertEqual(len(GREETING.body), 32)
        self.assertEqual(GREETING.content_type, "text/plain; charset=utf-8")

    def test_health(self) -> None:
        self.assertEqual(HEALTH.status, 200)
        self.assertEqual(HEALTH.body, b"ok")
        self.assertEqual(len(HEALTH.body), 2)
        self.assertEqual(HEALTH.content_type, "text/plain; charset=utf-8")

    def test_not_found(self) -> None:
        self.assertEqual(NOT_FOUND.status, 404)
        self.assertEqual(NOT_FOUND.body, b"Not Found")
        self.assertEqual(NOT_FOUND.content_type, "text/plain; charset=utf-8")

    def test_routes(self) -> None:
        self.assertEqual(ROUTES, {"/": GREETING, "/health": HEALTH})


if __name__ == "__main__":
    unittest.main()
