import pandas as pd
from pathlib import Path
from models import JobPosting
from bst import BST
from avl import AVLTree
from indexes import JobIndexes


def build_structures(csv_path=None):
    if csv_path is None:
        base_dir = Path(__file__).resolve().parent.parent
        csv_path = base_dir / "data" / "processed" / "cleaned_jobs.csv"

    df = pd.read_csv(csv_path)

    bst = BST()
    avl = AVLTree()
    indexes = JobIndexes()
    jobs = []

    for _, row in df.iterrows():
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
        indexes.add_job(job)

        if job.avg_salary is not None:
            bst.insert(job.avg_salary, job)
            avl.insert(job.avg_salary, job)

    return jobs, bst, avl, indexes