import pandas as pd

# Run from the project root so this relative path resolves
df = pd.read_csv("data_sample/tickets.csv")

# 1. Parse dates. errors="coerce" turns unparseable dates into NaT instead of crashing.
df["created_at"] = pd.to_datetime(df["created_at"], errors="coerce")

# 2. Inspect missing values
print("Missing values per column:")
print(df.isna().sum(), "\n")

# Treat blank and whitespace-only messages as missing, then add the flag
df["has_message"] = df["message"].fillna("").str.strip() != ""
df["message"] = df["message"].fillna("[no message provided]")

print("Tickets with a message:", df["has_message"].sum())
print("Tickets without a message:", (~df["has_message"]).sum(), "\n")

# 3. Counts and cross-tabulation
print("Tickets per category:")
print(df["category"].value_counts(), "\n")

print("Tickets per status:")
print(df["status"].value_counts(), "\n")

print("Category by priority:")
print(pd.crosstab(df["category"], df["priority"]), "\n")

# 4. Daily ticket volume. groupby skips NaT dates by default.
print("Daily ticket volume:")
daily = df.groupby("created_at").size()
print(daily, "\n")

# 5. Save the cleaned data
df.to_csv("data_sample/tickets_cleaned.csv", index=False)
print("Saved data_sample/tickets_cleaned.csv")