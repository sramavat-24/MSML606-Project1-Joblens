import pandas as pd
import re
from pathlib import Path


def normalize_text(text):
    if pd.isna(text):
        return ""
    text = str(text).strip().lower()
    text = " ".join(text.split())
    return text


def clean_company_name(name):
    """
    Some rows in this dataset have company names like:
    'CompanyName\\n3.8'
    Remove trailing rating attached to company name.
    """
    if pd.isna(name):
        return ""

    name = str(name).strip()

    # Remove trailing rating pattern like '\n3.8' or ' 3.8'
    name = re.sub(r"\n?\s*\d+(\.\d+)?\s*$", "", name)

    return normalize_text(name)


def parse_salary(salary_text):
    """
    Converts salary strings like:
    '$53K-$91K (Glassdoor est.)'
    'Employer Provided Salary:$120K-$140K'
    '$38K-$84K (Glassdoor est.)'
    '-1'
    into min_salary, max_salary, avg_salary

    Returns:
        (min_salary, max_salary, avg_salary) or (None, None, None)
    """
    if pd.isna(salary_text):
        return None, None, None

    text = str(salary_text).strip()

    if text == "" or text == "-1":
        return None, None, None

    text = text.lower()

    # remove common text noise
    text = text.replace("(glassdoor est.)", "")
    text = text.replace("employer provided salary:", "")
    text = text.replace("per hour", "")
    text = text.replace("per year", "")
    text = text.replace(",", "").strip()

    # find salary values like 53K, 91K, 120K
    matches = re.findall(r"(\d+(?:\.\d+)?)\s*k", text)

    if len(matches) >= 2:
        min_salary = float(matches[0]) * 1000
        max_salary = float(matches[1]) * 1000
        avg_salary = (min_salary + max_salary) / 2
        return min_salary, max_salary, avg_salary

    elif len(matches) == 1:
        value = float(matches[0]) * 1000
        return value, value, value

    return None, None, None


def split_location(location_text):
    """
    Split location into city and state when possible.
    Example:
    'Albuquerque, NM' -> ('albuquerque', 'nm')
    'Remote' -> ('remote', '')
    """
    location_text = normalize_text(location_text)

    if not location_text:
        return "", ""

    parts = [p.strip() for p in location_text.split(",")]

    if len(parts) >= 2:
        city = parts[0]
        state = parts[1]
        return city, state

    return location_text, ""


def preprocess_jobs(input_path, output_path):
    input_path = Path(input_path)
    output_path = Path(output_path)

    # Read file based on extension
    if input_path.suffix.lower() == ".csv":
        df = pd.read_csv(input_path)
    elif input_path.suffix.lower() in [".xlsx", ".xls"]:
        df = pd.read_excel(input_path)
    else:
        raise ValueError("Unsupported file type. Use CSV or Excel.")

    # Drop unnamed index columns if present
    unnamed_cols = [col for col in df.columns if str(col).startswith("Unnamed")]
    if unnamed_cols:
        df = df.drop(columns=unnamed_cols)

    # Rename columns to easier Python-friendly names
    rename_map = {
        "Job Title": "title",
        "Salary Estimate": "salary_estimate",
        "Job Description": "description",
        "Rating": "rating",
        "Company Name": "company",
        "Location": "location",
        "Headquarters": "headquarters",
        "Size": "size",
        "Founded": "founded",
        "Type of ownership": "ownership_type",
        "Industry": "industry",
        "Sector": "sector",
        "Revenue": "revenue",
        "Competitors": "competitors",
    }

    df = df.rename(columns=rename_map)

    # Make sure all expected columns exist
    expected_cols = list(rename_map.values())
    for col in expected_cols:
        if col not in df.columns:
            df[col] = ""

    # Clean text columns
    df["title"] = df["title"].apply(normalize_text)
    df["description"] = df["description"].apply(normalize_text)
    df["company"] = df["company"].apply(clean_company_name)
    df["location"] = df["location"].apply(normalize_text)
    df["headquarters"] = df["headquarters"].apply(normalize_text)
    df["size"] = df["size"].apply(normalize_text)
    df["ownership_type"] = df["ownership_type"].apply(normalize_text)
    df["industry"] = df["industry"].apply(normalize_text)
    df["sector"] = df["sector"].apply(normalize_text)
    df["revenue"] = df["revenue"].apply(normalize_text)
    df["competitors"] = df["competitors"].apply(normalize_text)

    # Clean rating
    df["rating"] = pd.to_numeric(df["rating"], errors="coerce")

    # Clean founded year
    df["founded"] = pd.to_numeric(df["founded"], errors="coerce")
    df.loc[df["founded"] < 0, "founded"] = pd.NA

    # Parse salary
    salary_parsed = df["salary_estimate"].apply(parse_salary)
    df["min_salary"] = salary_parsed.apply(lambda x: x[0])
    df["max_salary"] = salary_parsed.apply(lambda x: x[1])
    df["avg_salary"] = salary_parsed.apply(lambda x: x[2])

    # Split city/state from location
    location_split = df["location"].apply(split_location)
    df["city"] = location_split.apply(lambda x: x[0])
    df["state"] = location_split.apply(lambda x: x[1])

    # Add a clean job id
    df = df.reset_index(drop=True)
    df["job_id"] = df.index

    # Keep rows with at least a title
    df = df[df["title"] != ""]

    # Optional: fill remaining missing text fields
    text_cols = [
        "title", "description", "company", "location", "headquarters",
        "size", "ownership_type", "industry", "sector", "revenue",
        "competitors", "city", "state"
    ]
    for col in text_cols:
        df[col] = df[col].fillna("")

    # Reorder columns
    final_columns = [
        "job_id",
        "title",
        "company",
        "location",
        "city",
        "state",
        "min_salary",
        "max_salary",
        "avg_salary",
        "rating",
        "description",
        "headquarters",
        "size",
        "founded",
        "ownership_type",
        "industry",
        "sector",
        "revenue",
        "competitors",
    ]
    df = df[final_columns]

    # Save
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)

    print("Preprocessing complete.")
    print(f"Rows saved: {len(df)}")
    print(f"Output saved to: {output_path}")

    print("\nMissing salary rows:", df["avg_salary"].isna().sum())
    print("Rows with valid salary:", df["avg_salary"].notna().sum())
    print("Unique companies:", df["company"].nunique())
    print("Unique locations:", df["location"].nunique())

    return df


if __name__ == "__main__":
    base_dir = Path(__file__).resolve().parent.parent

    # Change this if your raw file is .csv instead of .xlsx
    input_path = base_dir / "data" / "raw" / "jobs.csv"
    output_path = base_dir / "data" / "processed" / "cleaned_jobs.csv"

    preprocess_jobs(input_path, output_path)