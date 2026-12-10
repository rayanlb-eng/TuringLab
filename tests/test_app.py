import unittest

from turinglab.app import create_app


class AppTests(unittest.TestCase):
    def setUp(self):
        self.client = create_app().test_client()

    def test_home_and_machine_catalog(self):
        self.assertEqual(self.client.get("/").status_code, 200)
        catalog = self.client.get("/api/machines").get_json()
        self.assertIn("incrementer", catalog)
        self.assertIn("palindrome", catalog)
        self.assertIn("states", catalog["incrementer"])
        self.assertIn("alphabet", catalog["palindrome"])

    def test_both_machine_examples(self):
        examples = {"0": "1", "1": "10", "101": "110", "111": "1000"}
        for source, expected in examples.items():
            with self.subTest(source=source):
                response = self.client.post("/api/simulate", json={"machine": "incrementer", "input": source})
                result = response.get_json()
                self.assertEqual(result["status"], "accepted")
                symbols = [symbol for _, symbol in sorted((int(index), symbol) for index, symbol in result["tape"].items())]
                self.assertEqual("".join(symbols).strip("_"), expected)
        response = self.client.post("/api/simulate", json={"machine": "palindrome", "input": "1001"})
        self.assertEqual(response.get_json()["status"], "accepted")
        response = self.client.post("/api/simulate", json={"machine": "palindrome", "input": "1000"})
        self.assertEqual(response.get_json()["status"], "rejected")

    def test_invalid_payloads(self):
        for payload in [None, {"machine": "other", "input": "01"}, {"machine": [], "input": "01"},
                        {"machine": "incrementer", "input": "01x"},
                        {"machine": "incrementer", "input": "01 "},
                        {"machine": "incrementer", "input": "01", "max_steps": 0},
                        {"machine": "incrementer", "input": "0" * 513}]:
            response = self.client.post("/api/simulate", json=payload)
            self.assertEqual(response.status_code, 400)

    def test_malformed_json_is_rejected(self):
        response = self.client.post("/api/simulate", data="{bad json", content_type="application/json")
        self.assertEqual(response.status_code, 400)

    def test_oversized_request_gets_json_error(self):
        response = self.client.post("/api/simulate", data="x" * (16 * 1024 + 1),
                                   content_type="application/json")
        self.assertEqual(response.status_code, 413)
        self.assertIn("error", response.get_json())


if __name__ == "__main__":
    unittest.main()
