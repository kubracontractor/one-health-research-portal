import pandas as pd
import requests
import os
import time

EXCEL_PATH = "../data/one_health_papers.xlsx"
PDF_FOLDER = "../data/pdfs"

os.makedirs(PDF_FOLDER, exist_ok=True)

print("Loading dataset...")
df = pd.read_excel(EXCEL_PATH)

pdf_df = df[
    df['pdf_url'].notna() &
    (df['pdf_url'].astype(str).str.strip() != '')
]

# For now download only first 20 PDFs
sample = pdf_df.head(500)

downloaded = 0
failed = 0

for idx, row in sample.iterrows():

    try:
        url = row['pdf_url']
        eprintid = row.get('eprintid', idx)

        filename = f"{eprintid}.pdf"
        filepath = os.path.join(PDF_FOLDER, filename)

        response = requests.get(url, timeout=60)

        if response.status_code == 200:

            with open(filepath, "wb") as f:
                f.write(response.content)

            downloaded += 1

        else:
            failed += 1

    except Exception as e:
        print(f"Failed: {e}")
        failed += 1

    print(f"Downloaded {downloaded + failed}/500", end="\r")

    time.sleep(1)

print("\n")
print("Download complete")
print(f"Downloaded: {downloaded}")
print(f"Failed: {failed}")