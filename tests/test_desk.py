import json
from threading import Thread
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import urlopen

import desk
from serve import DeskHandler, ThreadingHTTPServer


class Retrieval(unittest.TestCase):
    def test_expired_record_reproduces_the_incident(self):
        q = "How long can I keep a camera?"
        self.assertEqual(desk.ask(q, baseline=True)["source"], "CAM-1")
        live = desk.ask(q)
        self.assertEqual(live["source"], "CAM-2")
        self.assertIn("3 days", live["answer"])
        self.assertNotIn("CAM-1", [r["id"] for r in live["top"]])

    def test_unrelated_question(self):
        self.assertIsNone(desk.ask("Parking?", cutoff=0)["source"])

    def test_invalid_inputs(self):
        for text in ("", " ", "x" * 501, None):
            with self.assertRaises(ValueError):
                desk.ask(text)
        with self.assertRaises(ValueError):
            desk.ask("open", cutoff=1.1)

    def test_validation(self):
        rows = desk.handbook()
        for bad in [[], [rows[0], rows[0]], [dict(rows[0], current="false")],
                    [dict(rows[0], text=" ")]]:
            with patch("desk.read", return_value=bad), self.assertRaises(ValueError):
                desk.handbook()

    def test_regression_budget(self):
        stats, _ = desk.evaluate(desk.read("questions.json"))
        self.assertGreaterEqual(stats["correct"], 11)
        self.assertGreaterEqual(stats["declined"], 5)
        self.assertLessEqual(stats["unsupported"], 1)
        self.assertEqual(stats["wrong"] + stats["error"], 0)

    def test_exact_quote(self):
        sources = {r["id"]: r["text"] for r in desk.handbook() if r["current"]}
        for case in desk.read("questions.json"):
            answer = desk.ask(case["question"])
            if answer["source"]:
                self.assertEqual(answer["answer"], sources[answer["source"]])


class LocalModel(unittest.TestCase):
    @patch("desk.urlopen")
    def test_constrained_pick(self, request):
        response = request.return_value.__enter__.return_value
        for source, reason in [("CAM-2", "quote"), ("PASS", "model_pass"),
                               ("CAM-1", "model_error"), ("NOPE", "model_error")]:
            payload = {"message": {"content": json.dumps({"source": source})}}
            response.read.return_value = json.dumps(payload).encode()
            answer = desk.ask("Camera loan duration", model="test")
            self.assertEqual(answer["reason"], reason)
            self.assertEqual(answer["source"], "CAM-2" if reason == "quote" else None)

    @patch("desk.urlopen", side_effect=TimeoutError)
    def test_timeout_is_an_error_even_when_expected_is_null(self, _):
        cases = [{"case": "A", "question": "Camera duration", "expected": None}]
        stats, _ = desk.evaluate(cases, model="test")
        self.assertEqual(stats["error"], 1)
        self.assertEqual(stats["declined"], 0)

    @patch("desk.urlopen")
    def test_bad_json(self, request):
        request.return_value.__enter__.return_value.read.return_value = b"bad"
        self.assertEqual(desk.ask("laptop", model="test")["reason"], "model_error")


class LocalAPI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), DeskHandler)
        cls.worker = Thread(target=cls.server.serve_forever, daemon=True)
        cls.worker.start()
        cls.base = "http://127.0.0.1:" + str(cls.server.server_port)

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.worker.join()
        cls.server.server_close()

    def test_lookup(self):
        with urlopen(self.base + "/ask?q=camera+loan+duration", timeout=5) as res:
            self.assertEqual(json.load(res)["source"], "CAM-2")

    def test_bad_requests(self):
        for path, code in [("/ask?q=", 400), ("/ask?q=a&q=b", 400), ("/other", 404)]:
            with self.assertRaises(HTTPError) as err:
                urlopen(self.base + path, timeout=5)
            err.exception.close()
            self.assertEqual(err.exception.code, code)

    @patch("serve.ask", side_effect=OSError)
    def test_unavailable_handbook(self, _):
        with self.assertRaises(HTTPError) as err:
            urlopen(self.base + "/ask?q=hello", timeout=5)
        err.exception.close()
        self.assertEqual(err.exception.code, 503)
