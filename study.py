"""Estimate promotion differences within markets, counting each store once."""
from itertools import combinations
import json

import numpy as np
import pandas as pd

from dataset import load


def collapse(data):
    cols = ["MarketID", "LocationID", "Promotion", "week", "SalesInThousands"]
    if data[cols].isna().any().any() or data.duplicated(["LocationID", "week"]).any():
        raise ValueError("Need a single complete record per store and week")
    groups = data.groupby("LocationID")
    if not groups.week.apply(lambda s: set(s) == {1, 2, 3, 4}).all():
        raise ValueError("Every store must have four weeks")
    if (groups[["MarketID", "Promotion"]].nunique() != 1).any().any():
        raise ValueError("Market or promotion changed during the study")
    return groups.agg(market=("MarketID", "first"), arm=("Promotion", "first"),
                      sales=("SalesInThousands", "mean"))


def compare(stores, a, b, draws=10000, seed=91):
    rng = np.random.default_rng(seed)
    contrasts, weights, markets = [], [], []
    permuted = np.zeros(draws)
    boots = np.zeros(draws)
    for market, group in stores.groupby("market"):
        x, y = (group.sales[group.arm == arm].to_numpy() for arm in (a, b))
        if not len(x) or not len(y):
            continue
        markets.append(int(market))
        n = len(x) + len(y)
        weights.append(n)
        contrasts.append(x.mean() - y.mean())
        # Resample *stores* within each arm and market, preserving market mix.
        xb = rng.choice(x, (draws, len(x))).mean(axis=1)
        yb = rng.choice(y, (draws, len(y))).mean(axis=1)
        boots += n * (xb - yb)
        # Shuffle labels within a market at fixed arm counts under the sharp null.
        combined = np.concatenate((x, y))
        shuffled = rng.permuted(np.tile(combined, (draws, 1)), axis=1)
        permuted += n * (shuffled[:, :len(x)].mean(axis=1) - shuffled[:, len(x):].mean(axis=1))
    if len(weights) < 2:
        raise ValueError("Need at least two markets with both arms")
    observed = np.average(contrasts, weights=weights)
    mass = sum(weights)
    tail = np.count_nonzero(np.abs(permuted / mass) >= abs(observed) - 1e-10)
    leave_out = [(observed * mass - d*w) / (mass-w) for d, w in zip(contrasts, weights)]
    return dict(markets=markets, stores=mass, difference=round(float(observed), 3),
                bootstrap_95=np.quantile(boots / mass, [.025, .975]).round(3).tolist(),
                permutation_p=(tail + 1) / (draws + 1),
                drop_one_range=np.round([min(leave_out), max(leave_out)], 3).tolist())


def holm(values):
    order = np.argsort(values)
    adjusted = np.empty(len(order))
    ranked = np.asarray(values)[order] * np.arange(len(order), 0, -1)
    adjusted[order] = np.minimum(1, np.maximum.accumulate(ranked))
    return adjusted


def analyze(data):
    stores = collapse(data)
    results = {f"{i} minus {j}": compare(stores, i, j)
               for i, j in combinations([1, 2, 3], 2)}
    adjusted = holm([r["permutation_p"] for r in results.values()])
    for result, p in zip(results.values(), adjusted):
        result["holm_p"] = round(float(p), 5)
        result["permutation_p"] = round(result["permutation_p"], 5)
    return dict(rows=len(data), stores=len(stores),
                means=stores.groupby("arm").sales.mean().round(3).to_dict(),
                contrasts=results)


if __name__ == "__main__":
    print(json.dumps(analyze(load()), indent=2))
