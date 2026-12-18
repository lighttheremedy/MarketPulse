import unittest
from unittest.mock import patch
from tempfile import TemporaryDirectory
from pathlib import Path
import pandas as pd
from kraken import transform
from market import normalize, H
import source

NOW = pd.Timestamp("2026-12-18T08:00:00Z")
T = int((NOW-H).timestamp())
class TestKraken(unittest.TestCase):
    def test_price_end(self):
        payload={"candles":[dict(time=T*1000,open="2",high="4",low="1",close="3",volume="1")]}
        frame=normalize("Price",transform("Price",payload,"BTC",NOW),"BTCUSDT",NOW)
        self.assertEqual(frame.index[0],NOW)
        self.assertEqual(frame.Close.iloc[0],3)
    def test_oi_close(self):
        payload={"result":{"timestamp":[T],"data":[["10","12","8","11"]]},"errors":[]}
        frame=normalize("Open interest",transform("Open interest",payload,"BTC",NOW),"BTCUSDT",NOW)
        self.assertEqual(frame.iloc[0,0],11)
        self.assertEqual(frame.index[0],NOW)
    def test_holder_ratio(self):
        payload={"result":{"timestamp":[T],"data":{"longCount":[70],"shortCount":[30],"ratio":[.7]}},"errors":[]}
        frame=normalize("Long / short",transform("Long / short",payload,"BTC",NOW),"BTCUSDT",NOW)
        self.assertAlmostEqual(frame.iloc[0,0],7/3)
    def test_funding(self):
        payload={"result":"success","rates":[dict(timestamp=(NOW-H).isoformat(),relativeFundingRate=.0001)]}
        frame=normalize("Funding",transform("Funding",payload,"BTC",NOW),"BTCUSDT",NOW)
        self.assertAlmostEqual(frame.iloc[0,0],.01)
        self.assertEqual(frame.index[0],NOW)
    def test_separate_cache(self):
        body={"result":{"list":[[T*1000,2,4,1,3,1]]}}
        with TemporaryDirectory() as folder, patch("source.fetch",return_value=body) as bybit, patch("source.fetch_kraken",return_value=body) as kraken:
            path=Path(folder)/"cache.sqlite"
            self.assertIsNotNone(source.load("BTC","Price",NOW,path)[0])
            self.assertIsNotNone(source.load("BTC","Price",NOW,path,provider="kraken")[0])
            bybit.assert_called_once()
            kraken.assert_called_once()
