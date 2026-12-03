"""Boundary and HTTP regression tests for lab four."""
import unittest
from http.client import HTTPConnection
from campus_trade import accounts
from campus_trade.core import ApiError, integer, text
import test_http


class InputBoundaryTests(unittest.TestCase):
    def test_integer_minimum(self): self.assertEqual(integer(1, "id"), 1)
    def test_integer_maximum(self): self.assertEqual(integer(2147483647, "id"), 2147483647)
    def test_integer_string(self): self.assertEqual(integer("42", "id"), 42)
    def test_integer_zero(self):
        with self.assertRaises(ApiError): integer(0, "id")
    def test_integer_overflow(self):
        with self.assertRaises(ApiError): integer(2147483648, "id")
    def test_integer_boolean(self):
        with self.assertRaises(ApiError): integer(True, "id")
    def test_integer_fraction(self):
        with self.assertRaises(ApiError): integer(1.5, "id")
    def test_integer_unicode_digits(self):
        with self.assertRaises(ApiError): integer("１２", "id")
    def test_text_trim(self): self.assertEqual(text("  hello  ", "text"), "hello")
    def test_text_limit(self): self.assertEqual(text("a" * 500, "text"), "a" * 500)
    def test_text_over_limit(self):
        with self.assertRaises(ApiError): text("a" * 501, "text")
    def test_text_null(self):
        with self.assertRaises(ApiError): text("a\x00b", "text")
    def test_text_surrogate(self):
        with self.assertRaises(ApiError): text("\ud800", "text")
    def test_text_optional(self): self.assertEqual(text(None, "text", required=False), "")
    def test_password_surrogate(self):
        with self.assertRaises(ApiError): accounts._password("abcdefgh\ud800", new=True)
    def test_password_emoji(self): self.assertEqual(accounts._password("abcdefgh😀", new=True), "abcdefgh😀")


class Lab4HttpTests(test_http.HttpApplicationTests):
    def test_invalid_url_is_client_error(self):
        connection = HTTPConnection("127.0.0.1", self.server.server_port, timeout=8)
        self.addCleanup(connection.close)
        connection.putrequest("GET", "http://[invalid/", skip_host=True)
        connection.putheader("Host", f"127.0.0.1:{self.server.server_port}")
        connection.endheaders()
        response = connection.getresponse()
        self.assertEqual(response.status, 400, response.read())

    def test_surrogate_login_is_client_error(self):
        status, body = self.guest.request("/api/auth/login", {"phone": "13800000000", "password": "abcdefgh\ud800"})
        self.assertEqual(status, 400, body)

    def test_surrogate_product_rolls_back(self):
        seller = self.create_member(1, "seller")
        status, body = seller.request("/api/products", {"title": "\ud800"})
        self.assertEqual(status, 400, body)
        self.assertEqual(seller.request("/api/products?scope=mine")[1]["total"], 0)
