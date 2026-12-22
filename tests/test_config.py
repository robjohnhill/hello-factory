"""Unit tests for hello.config.resolve_port.

REQ-HTTP-004
"""

import unittest

from hello.config import DEFAULT_PORT, HOST, resolve_port


class TestConstants(unittest.TestCase):
    def test_host_is_all_interfaces(self) -> None:
        # REQ-HTTP-004
        self.assertEqual(HOST, "0.0.0.0")

    def test_default_port_is_8080(self) -> None:
        # REQ-HTTP-004
        self.assertEqual(DEFAULT_PORT, 8080)


class TestResolvePort(unittest.TestCase):
    def test_unset_port_falls_back_to_default(self) -> None:
        # REQ-HTTP-004
        self.assertEqual(resolve_port({}), 8080)

    def test_empty_port_falls_back_to_default(self) -> None:
        # REQ-HTTP-004
        self.assertEqual(resolve_port({"PORT": ""}), 8080)

    def test_numeric_port_is_used(self) -> None:
        # REQ-HTTP-004
        self.assertEqual(resolve_port({"PORT": "9000"}), 9000)

    def test_non_numeric_port_raises(self) -> None:
        # REQ-HTTP-004
        with self.assertRaises(ValueError):
            resolve_port({"PORT": "abc"})

    def test_zero_port_raises(self) -> None:
        # REQ-HTTP-004
        with self.assertRaises(ValueError):
            resolve_port({"PORT": "0"})

    def test_negative_port_raises(self) -> None:
        # REQ-HTTP-004
        with self.assertRaises(ValueError):
            resolve_port({"PORT": "-1"})

    def test_port_above_range_raises(self) -> None:
        # REQ-HTTP-004
        with self.assertRaises(ValueError):
            resolve_port({"PORT": "65536"})

    def test_lower_boundary_accepted(self) -> None:
        # REQ-HTTP-004
        self.assertEqual(resolve_port({"PORT": "1"}), 1)

    def test_upper_boundary_accepted(self) -> None:
        # REQ-HTTP-004
        self.assertEqual(resolve_port({"PORT": "65535"}), 65535)


if __name__ == "__main__":
    unittest.main()
