import subprocess
from pathlib import Path
import time


# Folders
PDF_FOLDER = Path("../data/reduced_pdfs_missing_abstract")
MARKDOWN_FOLDER = Path("../data/markdown")

MARKDOWN_FOLDER.mkdir(exist_ok=True)

# Get all reduced PDFs
pdf_files = sorted(PDF_FOLDER.glob("*.pdf"))

print(f"Found {len(pdf_files)} reduced PDFs")


# Counters
converted = 0
skipped = 0
failed = 0
# Main loop
for i, pdf in enumerate(pdf_files, start=1):

    # Marker creates a folder with the same name as the PDF
    output_folder = MARKDOWN_FOLDER / pdf.stem

    # Skip already converted PDFs
    if output_folder.exists():
        print(f"[{i}/{len(pdf_files)}] Skipping {pdf.name}")
        skipped += 1
        continue

    print(f"\n[{i}/{len(pdf_files)}] Converting {pdf.name}")

    start_time = time.time()

    try:
        subprocess.run(
        [
            "marker_single",
            str(pdf),
            "--output_dir",
            str(MARKDOWN_FOLDER),

            "--MarkdownRenderer_extract_images",
            "False"
        ],
        check=True,
        timeout=900 #15 minutes maximum per paper
        )

        elapsed = (time.time() - start_time) / 60

        print(f"Finished in {elapsed:.2f} minutes")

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

    # Small pause between conversions
    time.sleep(2)

# Final summary
print("\n===================================")
print("Conversion finished")
print(f"Converted: {converted}")
print(f"Skipped:   {skipped}")
print(f"Failed:    {failed}")
print("===================================")