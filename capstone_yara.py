"""
ISM2411 Capstone - Accounts Payable Ledger Analysis
Author: Yara Hasan
Date: December 4, 2026

Business Questions:
1. Which vendors and terms get paid late most often?
2. Which departments spend the most, and on what?
3. Does spending jump at the start or end of the year?

AI Disclosure:
i used ai to help me with the errors that i had and 
didnt know to solve them
"""
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

df = pd.read_csv("data/capstone_accounting.csv")
print(df.shape)
print(df.head())
df.info()
print(df.isnull().sum())
print(df.describe())

print(df.columns.tolist())
print(df.duplicated().sum())

print(df["Expense Category"].value_counts())
print(df["Department"].value_counts())
print(df["Payment Terms"].value_counts())

#clean

# Standardize column names
df.columns = df.columns.str.lower().str.replace(" ", "_")
# Convert invoice dates to datetime format
df["invoice_date"] = pd.to_datetime(
    df["invoice_date"], format="mixed", errors="coerce"
)

# Check missing and invalid dates
print(df["invoice_date"].isna().sum())
# Remove dollar signs and commas to convert amounts to numbers
df["amount"] = df["amount"].str.replace("$", "", regex=False)
df["amount"] = df["amount"].str.replace(",", "", regex=False).astype(float)

# Negative amounts represent credit memos
print(df[df["amount"] < 0])

# Clean capitalization and extra spaces
df["expense_category"] = df["expense_category"].str.strip().str.title()

print(df["expense_category"].value_counts())

# Fix category misspellings
df["expense_category"] = df["expense_category"].replace(
    {"Office Suplies": "Office Supplies", "Sofware": "Software"}
)

# Remove duplicates to avoid counting invoices twice
df = df.drop_duplicates()

print(df["days_to_pay"].describe())
print(df.isnull().sum())

# Remove invalid dates because they cannot be used in monthly analysis
df = df.dropna(subset=["invoice_date"])
# Keep invoices with missing department information
df["department"] = df["department"].fillna("Unknown")
# Replace impossible payment days with missing values
df["days_to_pay"] = df["days_to_pay"].replace(9999, float("nan"))
print("Clean shape:", df.shape)
print(df.isnull().sum())
print(df["expense_category"].value_counts())
print(df["days_to_pay"].describe())


#DERIVED COLUMNS

# Extract month and quarter from invoice dates
df["month"] = df["invoice_date"].dt.month
df["quarter"] = df["invoice_date"].dt.quarter
# Extract the allowed payment days
df["allowed_days"] = df["payment_terms"].str.replace("Net ", "").astype(int)

#DESCRIPTIVE SUMMARY

print("\nDescriptive stats (clean):")
print(df.describe())

print("\nSpending by department:")
print(df.groupby("department")["amount"].sum().sort_values(ascending=False))


#BUSINESS QUESTION 1
# Which vendors and terms get paid late most often?
payment_data = df.dropna(subset=["days_to_pay"]).copy()

payment_data["late"] = payment_data["days_to_pay"] > payment_data["allowed_days"]

late_by_vendor = payment_data.groupby("vendor")["late"].mean() * 100

late_by_terms = payment_data.groupby("payment_terms")["late"].mean() * 100

print(late_by_vendor.sort_values(ascending=False))
print(late_by_terms.sort_values(ascending=False))

plt.figure(figsize=(10, 6))
late_by_vendor.sort_values().plot(kind="barh")
plt.title("Late Payment Rate by Vendor")
plt.xlabel("Late Payments (%)")
plt.ylabel("Vendor")
plt.tight_layout()
plt.savefig("charts/chart1.png", dpi=150, bbox_inches="tight")
plt.close()

plt.figure(figsize=(10, 6))
late_by_terms.plot(kind="bar")
plt.title("Late Payment Rate by Payment Terms")
plt.xlabel("Payment Terms")
plt.ylabel("Late Payments (%)")
plt.tight_layout()
plt.savefig("charts/payment_terms.png", dpi=150, bbox_inches="tight")
plt.close()

# Finding: Suncoast Travel Group had the highest late payment rate at 65.91%,
#  while Net 15 had the highest rate among payment terms at 50.66%.


#BUSINESS QUESTION 2
# Which departments spend the most, and on what?
spending = df.groupby(["department", "expense_category"])["amount"].sum().unstack()
print(spending.to_string())

spending.plot(kind="bar", stacked=True, figsize=(12, 6))
plt.title("Spending by Department and Expense Category")
plt.xlabel("Department")
plt.ylabel("Amount ($)")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig("charts/chart2.png", dpi=150, bbox_inches="tight")
plt.close()

# Finding: The Information Technology department spent the most, with a total of $4,887,065.74,
#  including $3,175,505.98 on software, its largest expense category.

#BUSINESS QUESTION 3
# Does spending jump at the start or end of the year?
monthly_spending = df.groupby("month")["amount"].sum()
print(monthly_spending)

monthly_spending.plot(kind="line", marker="o", figsize=(10, 6))
plt.title("Monthly Spending")
plt.xlabel("Month")
plt.ylabel("Amount ($)")
plt.xticks(range(1, 13))
plt.tight_layout()
plt.savefig("charts/chart3.png", dpi=150, bbox_inches="tight")
plt.close()

# Finding: Spending was higher at the beginning and end of the year,
#  reaching $2,827,956.19 in January and $2,413,923.74 in December.

#SAVE CLEAN DATA

df.to_csv("data/clean_data.csv", index=False)
print("\nCapstone complete. Clean data saved to data/clean_data.csv")