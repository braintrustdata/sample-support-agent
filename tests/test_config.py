import os
import unittest
from unittest.mock import patch

from support_agent.config import create_client


class ConfigTests(unittest.TestCase):
    @patch.dict(os.environ, {"OPENAI_API_KEY": "test-openai"}, clear=True)
    def test_uses_openai_key(self):
        with create_client() as client:
            self.assertEqual(client.api_key, "test-openai")

    @patch.dict(os.environ, {}, clear=True)
    def test_missing_key_fails(self):
        with self.assertRaisesRegex(ValueError, "OPENAI_API_KEY"):
            create_client()


if __name__ == "__main__":
    unittest.main()
