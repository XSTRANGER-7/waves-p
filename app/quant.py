"""Chronological calibration and evaluation for a relative-performance forecast."""
import math
import statistics


def forecast(stock, index, horizon=20):
    s = {row["date"]: row["close"] for row in stock["bars"]}
    b = {row["date"]: row["close"] for row in index["bars"]}
    dates = sorted(s.keys() & b.keys())
    relative = [s[d] / b[d] for d in dates]
    windows = [(relative[i] / relative[i - 20] - 1, int(relative[i + horizon] > relative[i]))
               for i in range(20, len(dates) - horizon, horizon)]
    if len(windows) < 30:
        return None

    midpoint, calibration_end = len(windows) // 2, len(windows) * 3 // 4
    train = windows[:midpoint]
    calibration = windows[midpoint:calibration_end]
    holdout = windows[calibration_end:]

    def estimate(momentum, rows, prior=.5, strength=2):
        outcomes = [y for m, y in rows if (m >= 0) == (momentum >= 0)]
        return (sum(outcomes) + prior * strength) / (len(outcomes) + strength), len(outcomes)

    def calibrated(momentum):
        prior, _ = estimate(momentum, train)
        return estimate(momentum, calibration, prior, 4)

    momentum = relative[-1] / relative[-21] - 1
    probability, sample = calibrated(momentum)
    raw, train_sample = estimate(momentum, train)
    if sample < 3 or train_sample < 5:
        return None

    baseline = (sum(y for _, y in train) + 1) / (len(train) + 2)
    predictions = [(calibrated(m)[0], y) for m, y in holdout]
    reliability = []
    for group in range(5):
        members = [(p, y) for p, y in predictions if min(4, int(p * 5)) == group]
        if members:
            reliability.append({
                "count": len(members),
                "mean_probability": round(statistics.mean(p for p, _ in members), 4),
                "observed_frequency": round(statistics.mean(y for _, y in members), 4),
            })
    returns = [s[dates[i]] / s[dates[i - 1]] - 1 for i in range(len(dates) - 60, len(dates))]
    return {
        "probability": round(probability, 4), "raw_probability": round(raw, 4),
        "direction": "outperform" if probability >= .5 else "underperform",
        "horizon_sessions": horizon, "as_of": dates[-1], "sample_size": sample,
        "train_windows": len(train), "calibration_windows": len(calibration),
        "holdout_windows": len(holdout),
        "holdout_brier": round(statistics.mean((p - y)**2 for p, y in predictions), 4),
        "baseline_brier": round(statistics.mean((baseline - y)**2 for _, y in holdout), 4),
        "reliability": reliability, "relative_momentum_20": round(momentum, 5),
        "volatility_annualized": round(statistics.stdev(returns) * math.sqrt(252), 4),
        "stock_start": s[dates[-1]], "index_start": b[dates[-1]],
        "model_version": "relative-momentum-v2",
        "method": "Separate chronological training, calibration and holdout windows. "
                  "Historical estimates remain uncertain, especially with small samples.",
    }

