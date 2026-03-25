import time
import random
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt

from models import JobPosting
from bst import BST
from avl import AVLTree


def load_jobs(csv_path=None):
    # If no path is passed, use the cleaned dataset stored in the project folder.
    if csv_path is None:
        base_dir = Path(__file__).resolve().parent.parent
        csv_path = base_dir / "data" / "processed" / "cleaned_jobs.csv"

    df = pd.read_csv(csv_path)

    jobs = []
    for _, row in df.iterrows():
        # Convert each row into a JobPosting object so the rest of the app
        # can work with consistent structured data.
        job = JobPosting(
            job_id=int(row["job_id"]),
            title=str(row["title"]),
            company=str(row["company"]),
            location=str(row["location"]),
            city=str(row["city"]),
            state=str(row["state"]),
            min_salary=float(row["min_salary"]) if pd.notna(row["min_salary"]) else None,
            max_salary=float(row["max_salary"]) if pd.notna(row["max_salary"]) else None,
            avg_salary=float(row["avg_salary"]) if pd.notna(row["avg_salary"]) else None,
            rating=float(row["rating"]) if pd.notna(row["rating"]) else None,
            description=str(row["description"])
        )
        jobs.append(job)

    return jobs


def get_salary_jobs(jobs):
    # Not every posting has salary information.
    # For tree benchmarking, we only keep jobs with a valid average salary.
    return [job for job in jobs if job.avg_salary is not None]


def benchmark_insertion(jobs):
    # Compare how long it takes to insert the same jobs into a BST and an AVL tree.
    bst = BST()
    avl = AVLTree()

    start = time.perf_counter()
    for job in jobs:
        bst.insert(job.avg_salary, job)
    bst_insert_time = time.perf_counter() - start

    start = time.perf_counter()
    for job in jobs:
        avl.insert(job.avg_salary, job)
    avl_insert_time = time.perf_counter() - start

    return bst, avl, bst_insert_time, avl_insert_time


def benchmark_range_queries(bst, avl, salary_values, trials=100):
    # Run several random salary-range queries and average the results.
    # This gives a fairer comparison than relying on just one query.
    bst_total = 0.0
    avl_total = 0.0

    if len(salary_values) < 2:
        return 0.0, 0.0

    for _ in range(trials):
        a = random.choice(salary_values)
        b = random.choice(salary_values)
        low, high = min(a, b), max(a, b)

        start = time.perf_counter()
        bst.range_query(low, high)
        bst_total += time.perf_counter() - start

        start = time.perf_counter()
        avl.range_query(low, high)
        avl_total += time.perf_counter() - start

    return bst_total / trials, avl_total / trials


def benchmark_sorted_insertion(jobs):
    # This benchmark is especially important because sorted insertion is one of the
    # classic cases where a plain BST can become badly skewed.
    sorted_jobs = sorted(jobs, key=lambda job: job.avg_salary)

    bst = BST()
    avl = AVLTree()

    start = time.perf_counter()
    for job in sorted_jobs:
        bst.insert(job.avg_salary, job)
    bst_time = time.perf_counter() - start

    start = time.perf_counter()
    for job in sorted_jobs:
        avl.insert(job.avg_salary, job)
    avl_time = time.perf_counter() - start

    return bst, avl, bst_time, avl_time


def save_results(results_text):
    # Save the benchmark summary so it can be included in the report later.
    base_dir = Path(__file__).resolve().parent.parent
    results_dir = base_dir / "results"
    results_dir.mkdir(parents=True, exist_ok=True)

    output_file = results_dir / "benchmark_results.txt"
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(results_text)

    return output_file


def save_plots(random_bst_insert, random_avl_insert,
               random_bst_query, random_avl_query,
               random_bst_height, random_avl_height,
               sorted_bst_height, sorted_avl_height):
    # Create a separate folder for plots so the results stay organized.
    base_dir = Path(__file__).resolve().parent.parent
    plots_dir = base_dir / "results" / "plots"
    plots_dir.mkdir(parents=True, exist_ok=True)

    # Plot 1: insertion time for random-order data.
    plt.figure(figsize=(8, 5))
    plt.bar(["BST", "AVL"], [random_bst_insert, random_avl_insert])
    plt.title("Insertion Time Comparison")
    plt.ylabel("Time (seconds)")
    plt.savefig(plots_dir / "insertion_time_comparison.png", bbox_inches="tight")
    plt.close()

    # Plot 2: average range query time.
    plt.figure(figsize=(8, 5))
    plt.bar(["BST", "AVL"], [random_bst_query, random_avl_query])
    plt.title("Average Range Query Time Comparison")
    plt.ylabel("Time (seconds)")
    plt.savefig(plots_dir / "range_query_time_comparison.png", bbox_inches="tight")
    plt.close()

    # Plot 3: tree heights under different insertion conditions.
    # This helps visualize how badly a BST can grow under sorted input.
    plt.figure(figsize=(10, 5))
    labels = ["BST Random", "AVL Random", "BST Sorted", "AVL Sorted"]
    values = [random_bst_height, random_avl_height, sorted_bst_height, sorted_avl_height]
    plt.bar(labels, values)
    plt.title("Tree Height Comparison")
    plt.ylabel("Height")
    plt.savefig(plots_dir / "tree_height_comparison.png", bbox_inches="tight")
    plt.close()


def main():
    # Fixed seed so repeated runs are more consistent and easier to compare.
    random.seed(42)

    jobs = load_jobs()
    salary_jobs = get_salary_jobs(jobs)
    salary_values = [job.avg_salary for job in salary_jobs]

    # Benchmark 1: random insertion order.
    random_bst, random_avl, random_bst_insert, random_avl_insert = benchmark_insertion(salary_jobs)
    random_bst_height = random_bst.height()
    random_avl_height = random_avl.height()
    random_bst_query, random_avl_query = benchmark_range_queries(
        random_bst, random_avl, salary_values, trials=100
    )

    # Benchmark 2: sorted insertion order.
    sorted_bst, sorted_avl, sorted_bst_insert, sorted_avl_insert = benchmark_sorted_insertion(salary_jobs)
    sorted_bst_height = sorted_bst.height()
    sorted_avl_height = sorted_avl.height()
    sorted_bst_query, sorted_avl_query = benchmark_range_queries(
        sorted_bst, sorted_avl, salary_values, trials=100
    )

    # Put everything into one clean text summary for the terminal and report.
    results_text = f"""=== Benchmark Results ===
Total jobs loaded: {len(jobs)}
Jobs with valid salary: {len(salary_jobs)}

--- Random Insertion Benchmark ---
BST Insert Time: {random_bst_insert:.6f} seconds
AVL Insert Time: {random_avl_insert:.6f} seconds
BST Height: {random_bst_height}
AVL Height: {random_avl_height}
BST Average Range Query Time: {random_bst_query:.6f} seconds
AVL Average Range Query Time: {random_avl_query:.6f} seconds

--- Sorted Insertion Benchmark ---
BST Insert Time: {sorted_bst_insert:.6f} seconds
AVL Insert Time: {sorted_avl_insert:.6f} seconds
BST Height: {sorted_bst_height}
AVL Height: {sorted_avl_height}
BST Average Range Query Time: {sorted_bst_query:.6f} seconds
AVL Average Range Query Time: {sorted_avl_query:.6f} seconds
"""

    print(results_text)

    output_file = save_results(results_text)
    save_plots(
        random_bst_insert, random_avl_insert,
        random_bst_query, random_avl_query,
        random_bst_height, random_avl_height,
        sorted_bst_height, sorted_avl_height
    )

    print(f"Benchmark results saved to: {output_file}")
    print("Plots saved in: results/plots/")


if __name__ == "__main__":
    main()