import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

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
        values = [100.0] * ma.LONG_WINDOW + [110.0, 121.0]
        index = pd.bdate_range("2026-01-01", periods=len(values))
        result = ma.backtest(pd.DataFrame({"ASSET": values}, index=index))["ASSET"]

        self.assertAlmostEqual(result.iloc[-2], ma.daily_risk_free_rate())
        self.assertAlmostEqual(result.iloc[-1], 0.10)

    def test_load_csv_rejects_brazilian_date_format(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "prices.csv"
            path.write_text("date,ASSET\n01/02/2026,10\n02/02/2026,11\n",
                            encoding="utf-8")

            with self.assertRaises(ValueError):
                ma.load_data(path)

    def test_compute_metrics_matches_hand_calculation(self):
        result = ma.compute_metrics(pd.DataFrame({"ASSET": [0.10, -0.10]})).loc["ASSET"]

        self.assertAlmostEqual(result["Annual return %"],
                               round((0.99 ** 126 - 1) * 100, 2))
        self.assertAlmostEqual(result["Volatility %"], 224.50)
        self.assertAlmostEqual(result["Max drawdown %"], -10.0)
        self.assertAlmostEqual(result["Daily VaR 95% %"], 9.0)

    def test_sharpe_matches_hand_calculation(self):
        returns = pd.DataFrame({"ASSET": [0.02, 0.0]})

        with patch.object(ma, "RISK_FREE_RATE", 0.0):
            result = ma.compute_metrics(returns)

        self.assertAlmostEqual(result.loc["ASSET", "Sharpe"], 11.22)

    def test_sharpe_is_zero_without_volatility(self):
        returns = pd.DataFrame({"ASSET": [ma.daily_risk_free_rate()] * 100})

        self.assertEqual(ma.compute_metrics(returns).loc["ASSET", "Sharpe"], 0.0)

if __name__ == "__main__":
    unittest.main()
    