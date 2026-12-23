
import pandas as pd

# STEP 1: Create Stock Price Dataset

print("Creating Stock Price Dataset...")

stock_prices = pd.DataFrame({
    "Symbol": ["AAPL", "GOOGL", "MSFT"],
    "Price": [190, 280, 420]
})

print("\nStock Price Dataset:")
print(stock_prices)


# STEP 2: Create Company Information Dataset

print("\nCreating Company Information Dataset...")

company_info = pd.DataFrame({
    "Symbol": ["AAPL", "GOOGL", "TSLA"],
    "Company": ["Apple", "Alphabet", "Tesla"]
})

print("\nCompany Information Dataset:")
print(company_info)


# STEP 3: Perform Inner Merge

print("\nPerforming Inner Merge...")

inner_merge = pd.merge(
    stock_prices,
    company_info,
    on="Symbol",
    how="inner"
)

print("\nInner Merge Results:")
print(inner_merge)


# STEP 4: Perform Left Merge

print("\nPerforming Left Merge...")

left_merge = pd.merge(
    stock_prices,
    company_info,
    on="Symbol",
    how="left"
)

print("\nLeft Merge Results:")
print(left_merge)


# STEP 5: Perform Right Merge

print("\nPerforming Right Merge...")

right_merge = pd.merge(
    stock_prices,
    company_info,
    on="Symbol",
    how="right"
)

print("\nRight Merge Results:")
print(right_merge)


# STEP 6: Perform Outer Merge

print("\nPerforming Outer Merge...")

outer_merge = pd.merge(
    stock_prices,
    company_info,
    on="Symbol",
    how="outer"
)

print("\nOuter Merge Results:")
print(outer_merge)


# STEP 7: Perform DataFrame Join

print("\nPerforming DataFrame Join...")

stock_indexed = stock_prices.set_index("Symbol")
company_indexed = company_info.set_index("Symbol")

joined_data = stock_indexed.join(
    company_indexed,
    how="outer"
)

print("\nJoined Financial Dataset:")
print(joined_data)


# STEP 8: Export Results

inner_merge.to_csv("INNER_MERGE.csv", index=False)
left_merge.to_csv("LEFT_MERGE.csv", index=False)
right_merge.to_csv("RIGHT_MERGE.csv", index=False)
outer_merge.to_csv("OUTER_MERGE.csv", index=False)
joined_data.to_csv("JOINED_FINANCIAL_DATA.csv")

print("\nAll Financial Datasets Exported Successfully.")

print("\nTask 03 Completed Successfully!")
