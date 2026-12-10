import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# ===== 1. PARAMETERS (change them to experiment) =====
RISK_FREE_RATE = 0.12            # HYPOTHETICAL annual rate
TRADING_DAYS = 252
SHORT_WINDOW, LONG_WINDOW = 20, 60
CSV_FILE = None                  # e.g. "prices.csv" (date column + one column per asset)


# ===== 2. DATA =====
def validate_prices(prices):
    if prices is None or prices.empty:
        raise ValueError("Prices cannot be empty.")
    if len(prices) < 2:
        raise ValueError("At least two price records are required.")
    if not isinstance(prices.index, pd.DatetimeIndex):
        raise ValueError("The index must contain dates.")
    if prices.index.has_duplicates:
        raise ValueError("The index contains duplicate dates.")

    numeric_prices = prices.apply(pd.to_numeric, errors="coerce")
    if numeric_prices.isna().any().any():
        raise ValueError("Prices must contain only numeric values.")
    if not np.isfinite(numeric_prices.to_numpy()).all():
        raise ValueError("Prices must contain only finite values.")
    if (numeric_prices <= 0).any().any():
        raise ValueError("Prices must be greater than zero.")
    return numeric_prices.sort_index()


def load_data(csv_file=None):
    csv_file = CSV_FILE if csv_file is None else csv_file
    if csv_file:
        path = Path(csv_file)
        if not path.is_file():
            raise FileNotFoundError(f"CSV file not found: {path}")

        try:
            prices = pd.read_csv(path, index_col=0, parse_dates=True)
        except (pd.errors.ParserError, pd.errors.EmptyDataError) as exc:
            raise ValueError(f"Could not read CSV file: {path}") from exc
        return validate_prices(prices)

    rng = np.random.default_rng(42)  # fixed seed: same result on every run
    dates = pd.bdate_range("2023-01-02", periods=3 * TRADING_DAYS)
    assets = {"ASSET_A": (0.14, 0.25), "ASSET_B": (0.10, 0.18), "ASSET_C": (0.18, 0.40)}
    prices = {}
    for name, (annual_return, annual_vol) in assets.items():
        daily = rng.normal(annual_return / TRADING_DAYS,
                           annual_vol / np.sqrt(TRADING_DAYS), len(dates))
        prices[name] = 100 * np.cumprod(1 + daily)
    return validate_prices(pd.DataFrame(prices, index=dates))


# ===== 3. RISK AND RETURN METRICS =====
def compute_metrics(returns):
    if returns is None or returns.empty:
        raise ValueError("Returns cannot be empty.")
    if len(returns) < 2:
        raise ValueError("At least two returns are required.")
    if not np.isfinite(returns.to_numpy()).all():
        raise ValueError("Returns must contain only finite values.")

    cumulative = (1 + returns).cumprod()
    years = len(returns) / TRADING_DAYS
    annual_return = np.power(
        cumulative.iloc[-1].clip(lower=np.finfo(float).eps),
        1 / years,
    ) - 1
    volatility = returns.std() * np.sqrt(TRADING_DAYS)
    daily_risk_free_rate = RISK_FREE_RATE / TRADING_DAYS
    sharpe = pd.Series(0.0, index=returns.columns)
    non_zero_volatility = returns.std().replace(0, np.nan).notna()
    sharpe.loc[non_zero_volatility] = (
        (returns.loc[:, non_zero_volatility] - daily_risk_free_rate).mean()
        / returns.std()[non_zero_volatility]
        * np.sqrt(TRADING_DAYS)
    )
    peak = cumulative.cummax().clip(lower=1)
    return pd.DataFrame({
        "Annual return %": annual_return * 100,
        "Volatility %": volatility * 100,
        "Sharpe": sharpe,
        "Max drawdown %": (cumulative / peak - 1).min() * 100,
        "Daily VaR 95% %": -returns.quantile(0.05) * 100,
    }).round(2)


# ===== 4. STRATEGY: MOVING AVERAGE CROSSOVER =====
def backtest(prices):
    if len(prices) <= LONG_WINDOW:
        raise ValueError(
            f"The strategy requires more than {LONG_WINDOW} price records."
        )

    short_ma = prices.rolling(SHORT_WINDOW).mean()
    long_ma = prices.rolling(LONG_WINDOW).mean()
    # shift(1): today's signal is only used tomorrow (avoids look-ahead bias)
    position = (short_ma > long_ma).astype(int).shift(1).fillna(0)
    return prices.pct_change().fillna(0) * position


# ===== 5. EXECUTION =====
def main():
    prices = load_data()
    returns = prices.pct_change().dropna()

    print("\n--- BUY AND HOLD ---")
    print(compute_metrics(returns).to_string())
    print("\n--- MOVING AVERAGE CROSSOVER (no costs or taxes) ---")
    print(compute_metrics(backtest(prices).iloc[1:].fillna(0)).to_string())
    print("\n--- CORRELATION ---")
    print(returns.corr().round(2).to_string())

    (prices / prices.iloc[0] * 100).plot(
        figsize=(10, 5),
        title="Price evolution (base 100)",
    )
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig("evolution.png", bbox_inches="tight")
    plt.show()
    plt.close()


if __name__ == "__main__":
    main()
