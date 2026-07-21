import pandas as pd

EXCEL_PATH = "../data/one_health_papers.xlsx"

print("Loading dataset...")
df = pd.read_excel(EXCEL_PATH)

total = len(df)

# Papers with non-empty PDF URLs
has_pdf = (
    df['pdf_url'].notna() &
    (df['pdf_url'].astype(str).str.strip() != '')
)

pdf_count = has_pdf.sum()
no_pdf_count = total - pdf_count

print("\nPDF Availability Report")
print("-" * 30)
print(f"Total papers:           {total}")
print(f"Papers with PDF URLs:   {pdf_count}")
print(f"Papers without PDFs:    {no_pdf_count}")

# Save papers without PDFs for inspection
no_pdf_df = df[~has_pdf]
no_pdf_df.to_excel("../data/papers_without_pdfs.xlsx", index=False)

print("\nSaved papers without PDFs to:")
print("../data/papers_without_pdfs.xlsx")