"""Opt-in smoke test. Use an empty disposable database named cwtest only."""
import io
import os
import re
import secrets
import unittest
from unittest.mock import patch
from pathlib import Path

import app
import database

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


@unittest.skipUnless(os.environ.get("CW_RUN_DB_TEST") == "1", "requires disposable cwtest")
class DatabaseWorkflow(unittest.TestCase):
    def test_two_accounts(self):
        cfg = database.DB_CONFIG
        self.assertEqual(cfg["database"], "cwtest")
        self.assertIn(cfg["host"], ("127.0.0.1", "localhost"))
        if os.environ.get("CW_TEST_CA"):
            ca = patch.dict(cfg, ssl_ca=os.environ["CW_TEST_CA"])
            ca.start()
            self.addCleanup(ca.stop)
        with database.get_connection() as conn, conn.cursor() as cursor:
            cursor.execute("SHOW SESSION STATUS LIKE 'Ssl_cipher'")
            self.assertTrue(cursor.fetchone()[1])
            cursor.execute("SELECT COUNT(*) FROM users")
            self.assertEqual(cursor.fetchone()[0], 0, "Use a fresh cwtest database")

        def post(client, page, target, **data):
            html = client.get(page).get_data(as_text=True)
            data["csrf_token"] = re.search(r'name="csrf_token"\s+value="([^"]+)"', html)[1]
            return client.post(target, data=data)

        def account(name):
            client = app.app.test_client()
            login = dict(email=name + "@example.invalid", password=secrets.token_urlsafe())
            registered = post(client, "/register", "/register", username=name, **login)
            self.assertEqual(registered.location, "/login")
            self.assertEqual(post(client, "/login", "/login", **login).location, "/")
            return client

        def compare(client, prefix):
            files = {}
            for i, name in enumerate(["total.py", "positive.py"], 1):
                files[f"file{i}"] = (io.BytesIO((EXAMPLES / name).read_bytes()), prefix + name)
            result = post(client, "/", "/compare", **files)
            self.assertIn(b"81.85%", result.data)
            return re.search(r'/download/(\d+)', result.get_data(as_text=True))[1]

        a, b = account("alpha"), account("beta")
        first = compare(a, "alpha")
        second = compare(b, "beta")
        self.assertNotIn(b"betatotal.py", a.get("/history").data)
        self.assertNotIn(b"alphatotal.py", b.get("/history").data)
        self.assertEqual(a.get("/download/" + second).status_code, 404)
        self.assertEqual(post(a, "/history", "/delete/" + first).location, "/history")
        self.assertEqual(a.get("/download/" + first).status_code, 404)
        compare(a, "alpha")
        self.assertEqual(post(a, "/history", "/clear-history").location, "/history")
        self.assertNotIn(b"alphatotal.py", a.get("/history").data)
        self.assertIn(b"betatotal.py", b.get("/history").data)
        with b.get("/download/" + second) as pdf:
            self.assertTrue(pdf.data.startswith(b"%PDF"))
