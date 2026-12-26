"""Lecture 1: Empirical analysis of Insertion Sort compared to Merge Sort."""
import random
import time
import csv
from pathlib import Path

# Set the current directory path to save output files here
HERE = Path(__file__).parent


def insertion_sort(data):
    """Return (sorted copy, number of comparisons, number of shifts)."""
    a = list(data)  # Copy the list to avoid modifying the original
    comparisons = shifts = 0
    for i in range(1, len(a)):
        key = a[i]  # Current element to be placed in its correct position
        j = i - 1
        while j >= 0:
            comparisons += 1  # Increment comparison counter
            if a[j] <= key:
                break
            a[j + 1] = a[j]  # Shift the larger element one position to the right
            shifts += 1  # Increment shift counter
            j -= 1
        a[j + 1] = key  # Place the element in its correct position
    return a, comparisons, shifts


def merge_sort(data):
    """Merge Sort algorithm."""
    # Base case: a list with 0 or 1 element is already sorted
    if len(data) <= 1:
        return list(data)
    
    # Split the list into two halves and sort each recursively
    mid = len(data) // 2
    left, right = merge_sort(data[:mid]), merge_sort(data[mid:])
    
    # Merge the two sorted halves into a single sorted list
    merged, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    
    # Append any remaining elements from the left or right half
    return merged + left[i:] + right[j:]


def make_input(kind, n):
    """Generate input data of size n based on the specified type."""
    if kind == "sorted":
        return list(range(n))  # Ascending sorted data (best case)
    if kind == "reversed":
        return list(range(n, 0, -1))  # Descending sorted data (worst case)
    return random.sample(range(n * 10), n)  # Random unique data


def timed(func, data):
    """Measure the execution time of a function in milliseconds (ms)."""
    start = time.perf_counter()
    result = func(data)
    return result, (time.perf_counter() - start) * 1000


def run_experiment(sizes=(100, 500, 1000, 2000, 3000, 4000, 5000)):
    """Run the experiment on different input sizes and types."""
    random.seed(42)  # Fix random seed for reproducible results
    rows = []
    for kind in ("sorted", "reversed", "random"):
        for n in sizes:
            data = make_input(kind, n)
            # Measure Insertion Sort performance
            (_, comps, shifts), t_ins = timed(insertion_sort, data)
            # Measure Merge Sort performance
            _, t_merge = timed(merge_sort, data)
            # Save the results for this round
            rows.append((kind, n, comps, shifts, t_ins, t_merge))
    return rows


def save_csv(header, rows):
    """Save experiment results to a CSV file."""
    with open(HERE / "lecture1_results.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)


def save_plot(xs, series, xlabel, ylabel, title, log=False):
    """Plot execution time comparison and save as a PNG image."""
    import matplotlib
    matplotlib.use("Agg")  # Use non-interactive backend to save directly without opening a window
    import matplotlib.pyplot as plt

    plt.figure(figsize=(8, 5))
    for label, ys in series.items():
        plt.plot(xs, ys, "o-", label=label)
    
    # Enable logarithmic scale if requested
    if log:
        plt.xscale("log")
        plt.yscale("log")
        
    plt.title(title)
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(HERE / "lecture1_running_time_analysis.png", dpi=120)
    plt.close()


def main():
    """Main function to run the experiment and save the CSV table and plot."""
    rows = run_experiment()
    
    # Save results to a CSV file
    save_csv(["input", "n", "comparisons", "shifts", "insertion_ms", "merge_ms"], rows)
    
    # Prepare data for plotting (worst case and other Insertion Sort cases)
    worst = [r for r in rows if r[0] == "reversed"]
    ns = [r[1] for r in worst]
    series = {f"insertion ({kind})": [r[4] for r in rows if r[0] == kind]
              for kind in ("sorted", "random", "reversed")}
    series["merge (reversed)"] = [r[5] for r in worst]
    
    # Create and save the plot
    save_plot(ns, series, "n", "time (ms)", "Insertion Sort vs Merge Sort")
    print("Saved lecture1_results.csv and lecture1_running_time_analysis.png")


if __name__ == "__main__":
    main()
