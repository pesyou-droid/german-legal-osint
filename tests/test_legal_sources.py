import importlib.util
import json
from pathlib import Path
import unittest
from unittest.mock import patch

SOURCE = Path(__file__).resolve().parents[1] / "skills/legal-intelligence/scripts/legal_sources.py"
spec = importlib.util.spec_from_file_location("legal_sources", SOURCE)
client = importlib.util.module_from_spec(spec)
spec.loader.exec_module(client)


class LegalSourcesTests(unittest.TestCase):
    def test_list_payload(self):
        with patch.object(client, "get_json", return_value={"result": {}}) as get:
            self.assertEqual(client.call_oldp("tools/list"), {"result": {}})
            request = get.call_args.args[0]
            self.assertEqual(request.full_url, client.OLDP)
            self.assertEqual(json.loads(request.data)["method"], "tools/list")

    def test_read_only_tool(self):
        with patch.object(client, "get_json", return_value={"result": {"content": []}}):
            client.call_oldp("tools/call", {"name": "search_cases", "arguments": {"query": "BGB"}})

    def test_reject_write(self):
        with patch.object(client, "get_json") as get:
            with self.assertRaises(ValueError):
                client.call_oldp("tools/call", {"name": "submit_feedback"})
            get.assert_not_called()

    def test_reject_invalid_method(self):
        with self.assertRaises(ValueError):
            client.call_oldp("resources/write")

    def test_reject_federated_or_update_sparql(self):
        for query in ["DELETE WHERE { ?s ?p ?o }", "SELECT * WHERE { SERVICE <https://example.org> { ?s ?p ?o } }"]:
            with self.subTest(query=query), self.assertRaises(ValueError):
                client.call_cellar(query)

    def test_limit_cellar(self):
        with patch.object(client, "get_json", return_value={}) as get:
            client.call_cellar("SELECT * WHERE { ?s ?p ?o }")
            self.assertIn("LIMIT+100", get.call_args.args[0].full_url)
        with self.assertRaises(ValueError):
            client.call_cellar("SELECT * WHERE { ?s ?p ?o } LIMIT 101")


if __name__ == "__main__":
    unittest.main()
