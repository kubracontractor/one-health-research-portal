import pandas as pd
import requests
from pathlib import Path
import time

EXCEL_PATH = "../data/papers_missing_abstracts.xlsx"
DOWNLOAD_FOLDER = Path("../data/pdfs_missing_abstracts")

DOWNLOAD_FOLDER.mkdir(exist_ok=True)

print("Loading dataset...")
df = pd.read_excel(EXCEL_PATH)

downloaded = 0
failed = 0
skipped = 0

for _, row in df.iterrows():

    pdf_url = str(row.get("pdf_url", "")).strip()

    # Get ORIGINAL paper ID
    paper_id = int(row['paper_id'])

    # Skip rows without PDF URL
    if not pdf_url or pdf_url == 'nan':
        failed += 1
        continue

    pdf_name = f"{paper_id}.pdf"
    pdf_path = DOWNLOAD_FOLDER / pdf_name

    # Skip already downloaded PDFs
    if pdf_path.exists():
        skipped += 1
        continue

    try:
        response = requests.get(pdf_url, timeout=20)

        if response.status_code == 200:
            with open(pdf_path, "wb") as f:
                f.write(response.content)

            downloaded += 1

        else:
            print(f"Failed ({response.status_code}): {paper_id}")
            failed += 1

    except Exception as e:
        print(f"Error downloading paper {paper_id}: {e}")
        failed += 1

    if (downloaded + failed + skipped) % 20 == 0:
        print(
            f"Processed: {downloaded + failed + skipped}/{len(df)} | "
            f"Downloaded: {downloaded} | "
            f"Skipped: {skipped} | "
            f"Failed: {failed}"
        )

    time.sleep(1)

print("\nDownload complete")
print(f"Downloaded: {downloaded}")
print(f"Skipped: {skipped}")
print(f"Failed: {failed}")