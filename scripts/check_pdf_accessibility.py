import pandas as pd
import requests
import time

EXCEL_PATH = "../data/one_health_papers.xlsx"

print("Loading dataset...")
df = pd.read_excel(EXCEL_PATH)

# Keep only rows with a PDF URL
pdf_df = df[
    df['pdf_url'].notna() &
    (df['pdf_url'].astype(str).str.strip() != '')
]

# For now, only test the first 100 PDFs
sample = pdf_df.head(100)

accessible = 0
forbidden = 0
errors = 0

for idx, row in sample.iterrows():

    url = row['pdf_url']

    try:
        response = requests.head(
            url,
            allow_redirects=True,
            timeout=15
        )

        if response.status_code == 200:
            accessible += 1

        elif response.status_code in [401, 403]:
            forbidden += 1

        else:
            errors += 1

    except Exception:
        errors += 1

    print(
        f"Checked {accessible + forbidden + errors}/100",
        end="\r"
    )

    time.sleep(0.5)

print("\n\nResults")
print("-" * 30)
print(f"Accessible PDFs: {accessible}")
print(f"Forbidden PDFs:  {forbidden}")
print(f"Other errors:    {errors}")