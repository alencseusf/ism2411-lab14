# ISM2411 Lab 14 — Clean a Messy Sales CSV
# Andrew Lencse

# Self-Assessment Questions
#
# 1. Filling missing values feels the most ambiguous because
# replacing missing values with averages can affect accuracy.
# I would want to know why the values are missing and whether
# historical records could provide the actual values.
#
# 2. Yes, my comments explain why each cleaning decision
# was made, including why missing identifiers are removed,
# missing numeric values are filled, and returns are retained.
#
# 3. The most surprising issue was the quantity of 9,999.
# A single incorrect quantity can significantly distort
# revenue totals, averages, and business decisions.

import pandas as pd

# Exercise 1: Inspect
print("\nExercise 1")

df = pd.read_csv("data/messy_sales.csv")

df.info()
print(df.isnull().sum())

# Print missing-value percentages.
print(df.isnull().mean() * 100)

# Data Quality Issues:
# 1. Unit Price contains currency symbols and commas,
# so it is stored as text instead of a numeric value.
# 2. Order Date contains inconsistent date formats and
# invalid entries such as TBD.
# 3. Missing essential identifiers make some orders
# impossible to identify or track accurately.


# Exercise 2: Standardize column names
print("\nExercise 2")

df.columns = df.columns.str.lower().str.replace(" ", "_")

print(df.columns.tolist())


# Exercise 3: Handle missing values
print("\nExercise 3")

print("Shape before cleaning:", df.shape)

# Drop missing essential identifiers because these orders
# cannot be reliably identified or assigned a date.
df = df.dropna(subset=["order_id", "order_date"]).copy()

# Remove currency symbols and commas before calculating
# the mean because unit prices must be numeric.
df["unit_price"] = (
    df["unit_price"].astype("string")
    .str.replace("$", "", regex=False)
    .str.replace(",", "", regex=False)
)

df["unit_price"] = pd.to_numeric(
    df["unit_price"], errors="coerce"
)

df["quantity_sold"] = pd.to_numeric(
    df["quantity_sold"], errors="coerce"
)

# Fill missing numeric values with the mean to preserve
# usable orders rather than deleting entire records.
df["unit_price"] = df["unit_price"].fillna(
    df["unit_price"].mean()
)

# Round the mean quantity because quantities are whole units.
df["quantity_sold"] = df["quantity_sold"].fillna(
    round(df["quantity_sold"].mean())
)

print("Shape after cleaning:", df.shape)
print(df.isnull().sum())


# Exercise 4: Fix types
print("\nExercise 4")

df["order_date"] = pd.to_datetime(
    df["order_date"], errors="coerce"
)

print("Dates converted to NaT:", df["order_date"].isna().sum())

df["unit_price"] = df["unit_price"].astype(float)
df["quantity_sold"] = df["quantity_sold"].astype(int)

df["revenue"] = (
    df["unit_price"] * df["quantity_sold"]
).round(2)

print(df.dtypes)


# Exercise 5: Check duplicates
print("\nExercise 5")

print("Duplicate rows:", df.duplicated().sum())

# Remove duplicate records to prevent double-counting sales.
df = df.drop_duplicates()

print("Shape after removing duplicates:", df.shape)


# Exercise 6: Describe
print("\nExercise 6")

print(df.describe())

# Suspicious statistic 1:
# Negative revenue may represent customer returns or refunds.
# These are legitimate transactions and should be retained.

# Suspicious statistic 2:
# A maximum quantity of 9,999 is unusually high and represents
# a placeholder or data-entry error rather than a real order.

# Remove placeholder quantities because they artificially
# inflate revenue and distort business analysis.
df = df[df["quantity_sold"] != 9999].copy()

print("Shape after removing placeholders:", df.shape)
print(df.describe())


# Exercise 7: Save
print("\nExercise 7")

df.to_csv("data/clean_sales.csv", index=False)

# Reload normally to demonstrate that CSV files do not
# preserve the datetime data type.
reloaded = pd.read_csv("data/clean_sales.csv")
reloaded.info()

# Reload with parse_dates to restore the datetime type.
reloaded = pd.read_csv(
    "data/clean_sales.csv",
    parse_dates=["order_date"]
)

reloaded.info()

print("Final shape:", reloaded.shape)
print("Clean sales file saved successfully.")