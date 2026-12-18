import unittest
from pathlib import Path
from streamlit.testing.v1 import AppTest


class TestUI(unittest.TestCase):
    def test_switch(self):
        app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=25).run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.metric),4)
        app.selectbox[0].select("SOL").run()
        self.assertFalse(app.exception)
        self.assertIn("SOL",app.metric[0].label)
        self.assertIn("Synthetic",app.warning[0].value)
