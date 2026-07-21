import pandas as pd

EXCEL_PATH = "../data/one_health_papers.xlsx"

print("Loading Excel file...")
df = pd.read_excel(EXCEL_PATH)
print(f"Total rows before deduplication: {len(df)}")


# Step 1: Deduplicate by DOI (most reliable unique identifier)
# Only apply where DOI is not empty

before = len(df)

# Separate rows with and without DOI
has_doi = df[df['doi'].notna() & (df['doi'].str.strip() != '')]
no_doi = df[df['doi'].isna() | (df['doi'].str.strip() == '')]

# Deduplicate rows that have a DOI
has_doi_deduped = has_doi.drop_duplicates(subset=['doi'], keep='first')

duplicates_by_doi = before - len(has_doi_deduped) - len(no_doi)
print(f"Duplicates removed by DOI: {duplicates_by_doi}")

# Recombine
df = pd.concat([has_doi_deduped, no_doi], ignore_index=True)

# Step 2: Deduplicate remaining by title (case insensitive)

df['title_lower'] = df['title'].str.lower().str.strip()
before_title = len(df)
df = df.drop_duplicates(subset=['title_lower'], keep='first')
df = df.drop(columns=['title_lower'])

duplicates_by_title = before_title - len(df)
print(f"Duplicates removed by title: {duplicates_by_title}")

# Step 3: Save cleaned Excel

df.to_excel(EXCEL_PATH, index=False)

total_removed = before - len(df)
print(f"\nDone!")
print(f"Original total:       {before}")
print(f"Total duplicates removed: {total_removed}")
print(f"Clean total now:      {len(df)}")
print(f"Saved to:             {EXCEL_PATH}")