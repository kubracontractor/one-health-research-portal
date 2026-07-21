import fitz  # PyMuPDF
from pathlib import Path

# Source folder (missing abstract PDFs)
PDF_FOLDER = Path("../data/pdfs_missing_abstracts")

# reduced PDFs folder
REDUCED_FOLDER = Path("../data/reduced_pdfs_missing_abstract")

REDUCED_FOLDER.mkdir(exist_ok=True)

pdf_files = sorted(PDF_FOLDER.glob("*.pdf"))

print(f"Found {len(pdf_files)} PDFs")

reduced = 0
skipped = 0
failed = 0

for i, pdf_path in enumerate(pdf_files, start=1):

    output_path = REDUCED_FOLDER / pdf_path.name

    # Skip if already reduced
    if output_path.exists():
        print(f"[{i}/{len(pdf_files)}] Skipping {pdf_path.name}")
        skipped += 1
        continue

    try:
        print(f"[{i}/{len(pdf_files)}] Reducing {pdf_path.name}")

        original = fitz.open(pdf_path)
        reduced_pdf = fitz.open()

        pages_to_copy = min(3, len(original))

        for page_num in range(pages_to_copy):
            reduced_pdf.insert_pdf(
                original,
                from_page=page_num,
                to_page=page_num
            )

        reduced_pdf.save(output_path)

        reduced_pdf.close()
        original.close()

        reduced += 1

    except Exception as e:
        print(f"Failed: {pdf_path.name}")
        print(e)
        failed += 1

    if (reduced + skipped + failed) % 20 == 0:
        print(
            f"Processed: {reduced + skipped + failed}/{len(pdf_files)} | "
            f"Reduced: {reduced} | "
            f"Skipped: {skipped} | "
            f"Failed: {failed}"
        )

print("\nReduction complete")
print(f"Reduced: {reduced}")
print(f"Skipped: {skipped}")
print(f"Failed: {failed}")