"""Lecture 2: Best Time to Buy and Sell - Divide and Conquer vs. Linear Scan."""
import random
import time
import csv
from pathlib import Path

# Set the current directory path to save output files here
HERE = Path(__file__).parent


def max_crossing(a, low, mid, high):
    """Find the maximum subarray crossing the midpoint."""
    left_sum, total, left = float("-inf"), 0, mid
    for i in range(mid, low - 1, -1):
        total += a[i]
        if total > left_sum:
            left_sum, left = total, i
    right_sum, total, right = float("-inf"), 0, mid + 1
    for j in range(mid + 1, high + 1):
        total += a[j]
        if total > right_sum:
            right_sum, right = total, j
    return left, right, left_sum + right_sum


def max_subarray(a, low, high):
    """O(n log n): Return (start, end, sum)."""
    if low == high:
        return low, high, a[low]
    mid = (low + high) // 2
    return max(
        max_subarray(a, low, mid),
        max_subarray(a, mid + 1, high),
        max_crossing(a, low, mid, high),
        key=lambda result: result[2],
    )


def best_trade_divide(prices):
    """Return (buy_day, sell_day, profit) or (None, None, 0) if no profit."""
    if len(prices) < 2:
        return None, None, 0
    # Convert daily prices into daily price changes
    changes = [prices[i] - prices[i - 1] for i in range(1, len(prices))]
    start, end, profit = max_subarray(changes, 0, len(changes) - 1)
    if profit <= 0:
        return None, None, 0
    return start, end + 1, profit


def best_trade_linear(prices):
    """O(n): Keep track of the cheapest day seen so far."""
    best = (None, None, 0)
    cheapest = 0
    for day in range(1, len(prices)):
        profit = prices[day] - prices[cheapest]
        if profit > best[2]:
            best = (cheapest, day, profit)
        if prices[day] < prices[cheapest]:
            cheapest = day
    return best


def save_csv(header, rows):
    """Save experiment results to a CSV file."""
    with open(HERE / "lecture2_results.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)


def save_plot(xs, series, xlabel, ylabel, title, log=False):
    """Plot execution time comparison and save as a PNG image."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.figure(figsize=(8, 5))
    for label, ys in series.items():
        plt.plot(xs, ys, "o-", label=label)
    if log:
        plt.xscale("log")
        plt.yscale("log")
    plt.title(title)
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(HERE / "lecture2_running_time_analysis.png", dpi=120)
    plt.close()


def main():
    """Main function to run the benchmark and save results."""
    random.seed(1)
    rows = []
    for n in (1_000, 5_000, 10_000, 50_000, 100_000):
        prices = [random.randint(1, 10_000) for _ in range(n)]
        row = [n]
        for func in (best_trade_divide, best_trade_linear):
            start = time.perf_counter()
            result = func(prices)
            row.append(round((time.perf_counter() - start) * 1000, 3))
        row.append(result[2])
        rows.append(row)
        print(row)
    save_csv(["n", "divide_ms", "linear_ms", "profit"], rows)
    save_plot([r[0] for r in rows],
              {"divide & conquer O(n log n)": [r[1] for r in rows],
               "linear O(n)": [r[2] for r in rows]},
              "n", "time (ms)", "Max Profit Finder")


if __name__ == "__main__":
    main()
