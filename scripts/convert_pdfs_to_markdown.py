import os
import subprocess
from pathlib import Path
import time

PDF_FOLDER = Path("../data/pdfs")
MARKDOWN_FOLDER = Path("../data/markdown")

MARKDOWN_FOLDER.mkdir(exist_ok=True)

pdf_files = list(PDF_FOLDER.glob("*.pdf"))

print(f"Found {len(pdf_files)} PDFs")

converted = 0
failed = 0
skipped = 0

for i, pdf in enumerate(pdf_files, start=1):

    output_dir = MARKDOWN_FOLDER / pdf.stem

    # Skip already converted PDFs
    if output_dir.exists():
        skipped += 1
        print(f"[{i}/{len(pdf_files)}] Skipping {pdf.name}")
        continue

    try:
        print(f"\n[{i}/{len(pdf_files)}] Converting {pdf.name}")

        subprocess.run(
            [
                "marker_single",
                str(pdf),
                "--output_dir",
                str(MARKDOWN_FOLDER)
            ],
            check=True,
            timeout=900  # 15 minutes
        )

        converted += 1

    except subprocess.TimeoutExpired:
        print(f"Timeout: {pdf.name} exceeded 15 minutes - skipping")
        failed += 1

    except Exception as e:
        print(f"Failed: {pdf.name}")
        print(e)
        failed += 1

    print(
        f"\nProgress -> "
        f"Converted: {converted} | "
        f"Skipped: {skipped} | "
        f"Failed: {failed}"
    )

    # Small pause to reduce stress on the machine
    time.sleep(2)

print("\n===================================")
print("Conversion finished")
print(f"Converted: {converted}")
print(f"Skipped:   {skipped}")
print(f"Failed:    {failed}")