import pandas as pd

EXCEL_PATH = "../data/one_health_papers.xlsx"
OUTPUT_PATH = "../data/papers_missing_abstracts.xlsx"

print("Loading dataset...")
df = pd.read_excel(EXCEL_PATH)

# Create paper IDs matching SQLite IDs
# SQLite IDs start from 1 and were imported in Excel order
df['paper_id'] = range(1, len(df) + 1)

# Find papers with missing abstracts
missing = df[
    df['abstract'].isna() |
    (df['abstract'].astype(str).str.strip() == '')
].copy()

print(f"Total papers: {len(df)}")
print(f"Papers missing abstracts: {len(missing)}")

# Save while preserving original paper IDs
missing.to_excel(OUTPUT_PATH, index=False)

print(f"Saved to: {OUTPUT_PATH}")