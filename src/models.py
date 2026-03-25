from dataclasses import dataclass
from typing import Optional


@dataclass
class JobPosting:
    job_id: int
    title: str
    company: str
    location: str
    city: str
    state: str
    min_salary: Optional[float]
    max_salary: Optional[float]
    avg_salary: Optional[float]
    rating: Optional[float]
    description: str

    def __str__(self):
        salary_text = f"${self.avg_salary:,.0f}" if self.avg_salary is not None else "N/A"

        return (
            f"[{self.job_id}] {self.title} | {self.company} | "
            f"{self.location} | Avg Salary: {salary_text}"
        )