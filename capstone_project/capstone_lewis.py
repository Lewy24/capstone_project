#ISM2411 Capstone — [IT Helpdesk] Analysis
#Author: Lewis Williams
#Date: [Submission Date]

# Business Questions:
#   1. [Your question 1]
#   2. [Your question 2]
#   3. [Your question 3]


#AI Disclosure: I used AI to assist me in understanding and interpreting the data.

import pandas as pd
import matplotlib.pyplot as plt 
import seaborn as sns
\
#---Load-----
DATA_FILE = "data/capstone_it_helpdesk.csv" 
df = pd.read_csv(DATA_FILE)   # your dataset's file name
print("Raw shape:", df.shape)
print(df.head())
df.info()
print(df.isnull().sum())

#---Clean-----

# Standardize column names
df.columns = df.columns.str.lower().str.replace(" ", "_")

# ── 2. CLEAN ──────────────────────────────────────────────────

# Standardize column names
df.columns = df.columns.str.lower().str.replace(" ", "_")

# Remove exact duplicate records
# Duplicate tickets should not be counted twice
df = df.drop_duplicates()

# Clean and standardize dates
# Invalid entries such as TBD and unknown become missing dates
df["opened_date"] = df["opened_date"].replace(
    ["TBD", "pending", "unknown", "00/00/0000"], pd.NA
)

df["opened_date"] = pd.to_datetime(
    df["opened_date"], format="mixed", errors="coerce"
)

# Fill missing support channels with Unknown
# This preserves tickets with missing channel information
df["channel"] = df["channel"].fillna("Unknown")

# Convert billed amounts into numeric values
# Negative amounts are retained because they represent SLA credits
df["billed_amount"] = (
    df["billed_amount"]
    .str.replace("$", "", regex=False)
    .str.replace(",", "", regex=False)
)

df["billed_amount"] = pd.to_numeric(
    df["billed_amount"], errors="coerce"
)

# Standardize category names
df["category"] = df["category"].str.strip().str.title()

# Correct misspelled categories
df["category"] = df["category"].replace({
    "Netwrok": "Network",
    "Hard Ware": "Hardware"
})

# Remove the obvious 9999-hour placeholder
# It is not a realistic resolution time
df.loc[
    df["resolution_hours"] == 9999,
    "resolution_hours"
] = float("nan")

#Print the shape of the cleaned dataset
print("Cleaned shape:", df.shape)



# Leave missing satisfaction ratings blank
# A blank rating means the client skipped the survey

# ── 3. DERIVED COLUMNS ────────────────────────────────────────

# Create SLA deadline based on ticket priority
df["sla_deadline"] = 0

df.loc[df["priority"] == "High", "sla_deadline"] = 8
df.loc[df["priority"] == "Critical", "sla_deadline"] = 4

# Check whether the ticket exceeded its SLA deadline
df["sla_breached"] = "Not Applicable"

df.loc[
    (df["priority"] == "High") &
    (df["resolution_hours"] > 8),
    "sla_breached"
] = "Yes"

df.loc[
    (df["priority"] == "Critical") &
    (df["resolution_hours"] > 4),
    "sla_breached"
] = "Yes"

df.loc[
    (df["priority"] == "High") &
    (df["resolution_hours"] <= 8),
    "sla_breached"
] = "No"

df.loc[
    (df["priority"] == "Critical") &
    (df["resolution_hours"] <= 4),
    "sla_breached"
] = "No"

#--- Descriptive Summary -----

print("\nDescriptive stats (clean):")
print(df.describe())


print("\nTickets by priority:")
print(df.groupby("priority")["ticket_id"].count())

print("\nTickets by category:")
print(df.groupby("category")["ticket_id"].count())

print("\nAverage resolution hours by priority:")
print(df.groupby("priority")["resolution_hours"].mean())


# ── 5. BUSINESS QUESTION 1 ────────────────────────────────────
# 
# [Your analysis code here]
# [Your chart code here — with title, axis labels, savefig, show]
# [Write a one-sentence finding in a comment]

# ── 6. BUSINESS QUESTION 2 ────────────────────────────────────
# [State your question]
# [Analysis + chart]

# ── 7. BUSINESS QUESTION 3 ────────────────────────────────────
# [State your question]
# [Analysis + chart]


