import tempfile
import unittest
from pathlib import Path

import pandas as pd

import market_analysis as ma


class MarketAnalysisTests(unittest.TestCase):
    def test_validate_prices_rejects_duplicate_dates(self):
        index = pd.to_datetime(["2026-01-02", "2026-01-02"])
        prices = pd.DataFrame({"ASSET": [100.0, 101.0]}, index=index)

        with self.assertRaises(ValueError):
            ma.validate_prices(prices)

    def test_validate_prices_rejects_non_positive_values(self):
        index = pd.to_datetime(["2026-01-02", "2026-01-03"])
        prices = pd.DataFrame({"ASSET": [100.0, 0.0]}, index=index)

        with self.assertRaises(ValueError):
            ma.validate_prices(prices)

    def test_load_csv_returns_sorted_numeric_prices(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "prices.csv"
            path.write_text(
                "date,ASSET_A,ASSET_B\n"
                "2026-01-05,102,52\n"
                "2026-01-02,100,50\n",
                encoding="utf-8",
            )

            prices = ma.load_data(path)

            self.assertEqual(prices.index[0].strftime("%Y-%m-%d"), "2026-01-02")
            self.assertEqual(list(prices.columns), ["ASSET_A", "ASSET_B"])

    def test_backtest_requires_long_window_data(self):
        index = pd.bdate_range("2026-01-01", periods=ma.LONG_WINDOW)
        prices = pd.DataFrame({"ASSET": [100.0] * ma.LONG_WINDOW}, index=index)

        with self.assertRaises(ValueError):
            ma.backtest(prices)

    def test_backtest_uses_previous_positions(self):
        index = pd.bdate_range("2026-01-01", periods=ma.LONG_WINDOW + 2)
        prices = pd.DataFrame({"ASSET": [100.0] * len(index)}, index=index)
        strategy_returns = ma.backtest(prices)

        self.assertTrue((strategy_returns == 0).all().all())


if __name__ == "__main__":
    unittest.main()
