"""Exercise the installed DeepL SDK at both app entry points, with network/storage disabled.

Unlike a fake Translator object, this catches removed SDK exports such as
deepl.Translator in SDK 2.0. No real key, network call, GPU, or key file is used.
"""

import json
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import deepl

from st.app import Panel
from st.engines import Translator

FAKE_KEY = "test-only-not-a-real-key:fx"


def response(body, status=200):
    return status, json.dumps(body), body


class DeepLSDKTest(unittest.TestCase):
    def setUp(self):
        guard = patch("requests.sessions.Session.request", side_effect=AssertionError("network forbidden in this test"))
        guard.start()
        self.addCleanup(guard.stop)

    @staticmethod
    def panel():
        return SimpleNamespace(state=SimpleNamespace(setText=Mock()),
                               pipe=SimpleNamespace(tr=SimpleNamespace(reset_key=Mock())),
                               _refresh_key_label=Mock())

    def test_real_sdk_translates_through_production_wrapper(self):
        body = {"translations": [{"text": "안녕하세요", "detected_source_language": "EN", "billed_characters": 5}]}
        with patch("st.secret.load_key", return_value=FAKE_KEY), \
             patch.object(deepl.DeepLClient, "_api_call", return_value=response(body)) as api:
            translator = Translator("KO")
            self.assertEqual(translator.translate("Hello", "en", context="Previous line"), "안녕하세요")
            self.assertIsInstance(translator._client, deepl.DeepLClient)
            self.assertEqual(api.call_args.args[0], "v2/translate")
            payload = api.call_args.kwargs.get("json") or api.call_args.kwargs.get("data")
            self.assertEqual(payload["target_lang"], "KO")
            self.assertEqual(payload["source_lang"], "EN")
            self.assertEqual(payload["context"], "Previous line")

    def test_real_sdk_usage_validation_saves_only_after_success(self):
        panel = self.panel()
        with patch("PyQt6.QtWidgets.QInputDialog.getText", return_value=(FAKE_KEY, True)), \
             patch("st.app.save_key") as save, \
             patch.object(deepl.DeepLClient, "_api_call", return_value=response({"character_count": 1234, "character_limit": 500000})) as api:
            Panel._edit_key(panel)
        self.assertEqual(api.call_args.args[0], "v2/usage")
        save.assert_called_once_with(FAKE_KEY)
        panel.pipe.tr.reset_key.assert_called_once()
        self.assertIn("1,234", panel.state.setText.call_args.args[0])

    def test_rejected_key_is_not_saved_or_activated(self):
        panel = self.panel()
        with patch("PyQt6.QtWidgets.QInputDialog.getText", return_value=(FAKE_KEY, True)), \
             patch("PyQt6.QtWidgets.QMessageBox.warning") as warning, \
             patch("st.app.save_key") as save, \
             patch.object(deepl.DeepLClient, "_api_call", return_value=response({"message": "test authorization failure"}, 403)):
            Panel._edit_key(panel)
        save.assert_not_called()
        panel.pipe.tr.reset_key.assert_not_called()
        warning.assert_called_once()

    def test_no_key_produces_settings_instruction(self):
        with patch("st.secret.load_key", return_value=""), patch.dict("os.environ", {"DEEPL_API_KEY": ""}):
            with self.assertRaisesRegex(RuntimeError, "DeepL 키 설정"):
                Translator().translate("Hello", "en")


if __name__ == "__main__":
    unittest.main()
