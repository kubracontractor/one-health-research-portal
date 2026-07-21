import fitz  # PyMuPDF
from pathlib import Path

PDF_FOLDER = Path("../data/pdfs")
REDUCED_FOLDER = Path("../data/reduced_pdfs")

REDUCED_FOLDER.mkdir(exist_ok=True)

# Test on first 5 PDFs only
pdf_files = list(PDF_FOLDER.glob("*.pdf"))

print(f"Found {len(pdf_files)} PDFs")

for pdf_path in pdf_files:

    try:
        print(f"Processing {pdf_path.name}")

        original = fitz.open(pdf_path)

        # Create new PDF
        reduced = fitz.open()

        # Copy only first 3 pages
        pages_to_copy = min(3, len(original))

        for page_num in range(pages_to_copy):
            reduced.insert_pdf(
                original,
                from_page=page_num,
                to_page=page_num
            )

        output_path = REDUCED_FOLDER / pdf_path.name

        reduced.save(output_path)

        reduced.close()
        original.close()

        print(f"Saved: {output_path.name}")

    except Exception as e:
        print(f"Failed: {pdf_path.name}")
        print(e)

print("\nFinished.")