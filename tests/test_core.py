import unittest
from tempfile import TemporaryDirectory
from unittest.mock import patch, Mock
from pathlib import Path
import pandas as pd
import source
from market import scenario, assess, normalize, H, ASSETS

NOW = pd.Timestamp("2025-01-08", tz="UTC")
T = int(NOW.timestamp()*1000)
BODY = {"result":{"list":[[T-3600000,1,2,1,2,7],[T,1,2,1,2,5]]}}


class TestMarket(unittest.TestCase):
    def setUp(self):
        self.d, self.t = scenario("BTC")

    def test_scenarios(self):
        for asset in ASSETS:
            self.assertTrue(assess(*scenario(asset)))

    def test_exact_alignment(self):
        self.d["Open interest"].drop(self.t-24*H,inplace=True)
        self.assertIsNone(assess(self.d,self.t))

    def test_stale(self):
        self.assertIsNone(assess(self.d,self.t+3*H))

    def test_missing(self):
        self.d.pop("Funding")
        self.assertIsNone(assess(self.d,self.t))

    def test_candle(self):
        frame = normalize("Price",BODY,"BTCUSDT",NOW)
        self.assertEqual(list(frame.index),[NOW])
        self.assertEqual(frame.Volume.iloc[0],7)

    def test_derivatives(self):
        for feed, row, expected in [
            ("Funding",dict(fundingRateTimestamp=T,fundingRate="0.0001"),.01),
            ("Open interest",dict(timestamp=T,openInterest="250"),250),
            ("Long / short",dict(timestamp=T,buyRatio=".6",sellRatio=".4"),1.5)]:
            frame = normalize(feed,{"result":{"list":[row]}},"BTCUSDT",NOW)
            self.assertAlmostEqual(frame.iloc[0,0],expected)

    def test_bad_rows(self):
        for rows in [[],[BODY["result"]["list"][0]]*2,[[T,1,2,1,"nan",3]]]:
            with self.assertRaises(ValueError):
                normalize("Price",{"result":{"list":rows}},"BTCUSDT",NOW)

    def test_cache(self):
        with TemporaryDirectory() as folder, patch("source.fetch",return_value=BODY) as fetch:
            args = ("BTC","Price",NOW,Path(folder)/"test.sqlite")
            source.load(*args)
            self.assertIn("Cached",source.load(*args)[1])
            fetch.assert_called_once()
            fetch.side_effect = ValueError()
            with patch("source.time.time",return_value=source.time.time()+400):
                self.assertIn("Fallback",source.load(*args)[1])

    def test_quota(self):
        with patch("source._resume",0), patch("source.requests.get",return_value=Mock(status_code=429)) as get:
            for _ in range(2):
                with self.assertRaises(ValueError):
                    source.fetch("ETH","Funding")
            get.assert_called_once()

    def test_direction(self):
        self.d["Funding"].iloc[-1,0] = -.01
        self.assertIn("Shorts paid", assess(self.d,self.t)[0])
