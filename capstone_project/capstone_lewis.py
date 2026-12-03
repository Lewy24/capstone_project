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
# Which ticket types take longest, and which miss their deadline most?

# Average resolution hours by ticket category
by_category = df.groupby("category")["resolution_hours"].mean().reset_index()

by_category = by_category.sort_values("resolution_hours", ascending=False)

print("\nAverage Resolution Hours by Category:")
print(by_category)


# SLA deadline: High = 8 hours, Critical = 4 hours
df["sla_deadline"] = 0

df.loc[df["priority"] == "High", "sla_deadline"] = 8
df.loc[df["priority"] == "Critical", "sla_deadline"] = 4

# Only include High and Critical tickets with recorded resolution times
sla_tickets = df[
    (df["priority"].isin(["High", "Critical"])) &
    (df["resolution_hours"].notna())
].copy()

# Identify tickets that missed their deadline
sla_tickets["sla_breached"] = (
    sla_tickets["resolution_hours"] > sla_tickets["sla_deadline"]
)

# Calculate percentage of missed deadlines by category
by_sla = sla_tickets.groupby("category")["sla_breached"].mean().reset_index()

by_sla["sla_breached"] = by_sla["sla_breached"] * 100

by_sla = by_sla.sort_values("sla_breached", ascending=False)

print("\nSLA Breach Percentage by Category:")
print(by_sla)


# Chart 1: Average Resolution Time
plt.figure(figsize=(10, 6))
plt.bar(by_category["category"], by_category["resolution_hours"])
plt.title("Average Resolution Time by Ticket Category")
plt.xlabel("Ticket Category")
plt.ylabel("Average Resolution Hours")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig("charts/q1_resolution_by_category.png")
plt.show()


# Chart 2: SLA Breach Percentage
plt.figure(figsize=(10, 6))
plt.bar(by_sla["category"], by_sla["sla_breached"])
plt.title("SLA Breach Percentage by Ticket Category")
plt.xlabel("Ticket Category")
plt.ylabel("Percentage of Missed Deadlines")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig("charts/q1_sla_breaches_by_category.png")
plt.show()
# These charts prove that security both takes the longest to resolve and has the highest percent of missed deadlines.

# ── 6. BUSINESS QUESTION 2 ────────────────────────────────────
# Do Critical priority tickets get resolved faster than High priority tickets?
priority_resolution = df.groupby("priority")["resolution_hours"].mean().reset_index()

# Keep only Critical and High priority tickets
priority_resolution = priority_resolution[
    priority_resolution["priority"].isin(["Critical", "High"])
]

# Sort by average resolution time
priority_resolution = priority_resolution.sort_values(
    by="resolution_hours"
)

print(priority_resolution)

# Create bar chart
plt.figure(figsize=(8, 5))

plt.bar(priority_resolution["priority"],
        priority_resolution["resolution_hours"],color=["royalblue", "orange"]
)

plt.title("Average Resolution Time: Critical vs. High Priority")
plt.xlabel("Ticket Priority")
plt.ylabel("Average Resolution Time (Hours)")

plt.tight_layout()

# Save chart
plt.savefig("charts/q1_priority_resolution.png",dpi=150,bbox_inches="tight")

plt.show() 
# My analysis show that critical has on average resolution time is higher than the high ticket priority.

# ── 7. BUSINESS QUESTION 3 ────────────────────────────────────
#Which ticket category generates the highest total billed amount?

# Calculate total billed amount by category
category_revenue = df.groupby("category")["billed_amount"].sum().reset_index()

# Create Seaborn bar chart
plt.figure(figsize=(10, 6))
sns.barplot(data=category_revenue, x="category", y="billed_amount")

plt.title("Total Billed Amount by Ticket Category")
plt.xlabel("Ticket Category")
plt.ylabel("Total Billed Amount ($)")
plt.xticks(rotation=45, ha="right")

plt.tight_layout()
plt.savefig("charts/ticket_category_revenue.png")
plt.show()
# In this chart we can see that hardware generates the highest total billed amount, while security and password reset generate the lowest total billed amount. 


# ── 8. SAVE CLEAN DATA ────────────────────────────────────────
df.to_csv("data/clean_data.csv", index=False)
print("\nCapstone complete. Clean data saved to data/clean_data.csv")


