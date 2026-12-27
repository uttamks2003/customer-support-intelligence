from pathlib import Path

import pandas as pd

RAW_PATH = Path("data_sample/tickets.csv")


def load_raw(path: Path = RAW_PATH) -> pd.DataFrame:
    """Read the raw CSV exactly as it is, without fixing anything yet."""
    return pd.read_csv(path, dtype={"ticket_id": str})


def clean_tickets(raw: pd.DataFrame) -> pd.DataFrame:
    """Return a cleaned copy. The input DataFrame is not modified."""
    df = raw.copy()

    for col in ["customer_name", "subject", "category", "status", "priority"]:
        df[col] = df[col].str.strip()
    df["category"] = df["category"].str.lower()
    df["status"] = df["status"].str.lower()
    df["priority"] = df["priority"].str.lower()

    # Missing messages become empty strings, plus an explicit flag
    df["message"] = df["message"].fillna("").str.strip()
    df["has_message"] = df["message"] != ""

    # Invalid dates become NaT (Pandas' missing-date marker) instead of crashing
    df["created_at"] = pd.to_datetime(df["created_at"], errors="coerce")

    # Keep the first occurrence of each ticket ID
    df = df.drop_duplicates(subset="ticket_id", keep="first")
    return df.reset_index(drop=True)


def category_counts(df: pd.DataFrame) -> pd.Series:
    return df["category"].value_counts()


def status_by_priority(df: pd.DataFrame) -> pd.DataFrame:
    return pd.crosstab(df["status"], df["priority"])


def daily_volume(df: pd.DataFrame) -> pd.Series:
    """Tickets per calendar day. Days with no tickets appear as 0."""
    dated = df.dropna(subset=["created_at"]).set_index("created_at")
    return dated.resample("D").size()