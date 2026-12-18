import unittest
from pathlib import Path
from unittest.mock import patch
from streamlit.testing.v1 import AppTest
from market import scenario

APP = str(Path(__file__).resolve().parents[1] / "app.py")


class TestUI(unittest.TestCase):
    def test_default_kraken_and_switch(self):
        data, now = scenario("BTC")
        def fixture(asset, feed, requested, provider):
            self.assertEqual(provider, "kraken")
            return data[feed], "Mocked"
        with patch("source.load", side_effect=fixture):
            app = AppTest.from_file(APP, default_timeout=25).run()
            self.assertFalse(app.exception)
            self.assertEqual(app.radio[0].value, "Kraken public API")
            self.assertEqual(len(app.metric), 4)
            self.assertIn("USD", app.metric[0].label)
            app.radio[0].set_value("Scenario").run()
        self.assertFalse(app.exception)
        app.selectbox[0].select("SOL").run()
        self.assertFalse(app.exception)
        self.assertIn("SOL",app.metric[0].label)
        self.assertIn("Synthetic",app.warning[0].value)

    def test_unavailable_provider(self):
        with patch("source.load", return_value=(None, "HTTP 403")):
            app = AppTest.from_file(APP, default_timeout=25).run()
            self.assertFalse(app.exception)
            self.assertEqual(len(app.warning), 1)
            self.assertIn("Kraken market data", app.warning[0].value)
            app.radio[0].set_value("Bybit public API (restricted)").run()
            self.assertFalse(app.exception)
            self.assertEqual(len(app.warning), 1)
            self.assertIn("Select Kraken public API", app.warning[0].value)
            self.assertEqual(len(app.metric), 0)
