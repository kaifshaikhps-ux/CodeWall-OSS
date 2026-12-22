import io
import re
import secrets
import unittest
from pathlib import Path
from unittest.mock import patch

import app
from similarity import compare_code, tokenize

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


class Scoring(unittest.TestCase):
    def test_names_and_numbers(self):
        self.assertEqual(tokenize("x = 7", "a.py"), tokenize("y = 8 # note", "b.py"))

    def test_input_limits(self):
        with self.assertRaises(ValueError):
            compare_code("# empty", "x", "a.py", "b.py")
        with self.assertRaises(ValueError):
            tokenize("x = 1\n" * 1001, "a.py")

    def test_order(self):
        result = compare_code("x = 1\nreturn x", "return x\nx = 1", "a.py", "b.py")
        self.assertEqual(result["jaccard"], 100)
        self.assertLess(result["lcs"], 100)


class Pages(unittest.TestCase):
    def setUp(self):
        config = patch.dict(app.app.config, TESTING=True, SECRET_KEY=secrets.token_hex(),
                            SESSION_COOKIE_SECURE=False)
        config.start()
        self.addCleanup(config.stop)
        self.client = app.app.test_client()

    def sign_in(self):
        with self.client.session_transaction() as session:
            session.update(user_id=7, username="Demo")

    def test_history_requires_login(self):
        self.assertEqual(self.client.get("/history").location, "/login")

    @patch("app.get_history", return_value=[])
    @patch("app.save_result", return_value=3)
    def test_comparison(self, save, history):
        self.sign_in()
        html = self.client.get("/").get_data(as_text=True)
        form = html.split('action="/compare"')[1]
        data = {"csrf_token": re.search(r'name="csrf_token"\s+value="([^"]+)"', form)[1]}
        for i, name in enumerate(["total.py", "positive.py"], 1):
            data[f"file{i}"] = (io.BytesIO((EXAMPLES / name).read_bytes()), name)
        response = self.client.post("/compare", data=data)
        self.assertIn(b"81.85%", response.data)
        save.assert_called_once_with("total.py", "positive.py", 84.62, 80.0, 81.85, "High", 7)

    @patch("app.delete_result")
    @patch("app.get_history", return_value=[dict(id=3, level="High")])
    def test_delete_form(self, history, delete):
        self.sign_in()
        html = self.client.get("/history").get_data(as_text=True)
        form = html.split('action="/delete/3"')[1].split("</form>")[0]
        token = re.search(r'name="csrf_token"\s+value="([^"]+)"', form)[1]
        self.assertEqual(self.client.post("/delete/3").status_code, 400)
        delete.assert_not_called()
        response = self.client.post("/delete/3", data={"csrf_token": token})
        self.assertEqual(response.location, "/history")
        delete.assert_called_once_with(3, 7)

    @patch("app.get_result")
    def test_report(self, get):
        self.sign_in()
        get.return_value = None
        self.assertEqual(self.client.get("/download/3").status_code, 404)
        get.assert_called_once_with(3, 7)
        get.return_value = dict(id=3, created_at="2026-01-01", file1="a.py", file2="b.py",
                                similarity=100, jaccard=100, lcs=100, level="High")
        response = self.client.get("/download/3")
        self.assertEqual(response.mimetype, "application/pdf")
        self.assertTrue(response.data.startswith(b"%PDF"))
        response.close()

    @patch("app.get_history", return_value=[])
    @patch("app.save_result", return_value=4)
    def test_comparison_tokenizes_each_file_once(self, save, history):
        self.sign_in()
        html = self.client.get("/").get_data(as_text=True)
        token = re.search(r'name="csrf_token"\s+value="([^"]+)"', html)[1]
        data = {
            "csrf_token": token,
            "file1": (io.BytesIO(b"x = 1\ny = 2\n"), "a.py"),
            "file2": (io.BytesIO(b"a = 3\nb = 4\n"), "b.py"),
        }
        with patch("similarity.tokenize", wraps=tokenize) as tokenize_spy:
            response = self.client.post("/compare", data=data)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"100.0%", response.data)
        save.assert_called_once_with("a.py", "b.py", 100, 100, 100, "High", 7)
        self.assertEqual(tokenize_spy.call_count, 2)
