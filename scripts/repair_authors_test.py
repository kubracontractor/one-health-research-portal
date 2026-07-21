import json
import os
import pandas as pd

EXCEL_FILE = "../data/one_health_papers.xlsx"
JSON_FOLDER = "../data/json_exports"

# Load Excel
df = pd.read_excel(EXCEL_FILE)

updated = 0
not_found = []

# Find all JSON files
json_files = sorted(
    [f for f in os.listdir(JSON_FOLDER) if f.endswith(".json")]
)

print(f"Found {len(json_files)} JSON files.\n")

for json_file in json_files:

    print(f"Processing {json_file}...")

    with open(os.path.join(JSON_FOLDER, json_file), "r", encoding="utf-8") as f:
        papers = json.load(f)

    for paper in papers:

        uri = str(paper.get("uri", "")).strip()

        authors = "; ".join(
            f"{c['name']['family']}, {c['name']['given']}"
            for c in paper.get("creators", [])
            if c.get("name")
        )

        mask = df["clok_url"].fillna("").astype(str).str.strip() == uri

        if mask.any():
            df.loc[mask, "authors"] = authors
            updated += 1
        else:
            not_found.append({
                "title": paper.get("title", ""),
                "uri": uri,
                "source": json_file
            })

# Save repaired Excel
df.to_excel(EXCEL_FILE, index=False)

print("\n" + "=" * 70)
print("AUTHOR REPAIR COMPLETE")
print("=" * 70)
print(f"JSON files processed : {len(json_files)}")
print(f"Author updates made  : {updated}")
print(f"Papers not found     : {len(not_found)}")

if not_found:
    print("\nFirst 20 papers not found:\n")

    for paper in not_found[:20]:
        print(f"[{paper['source']}]")
        print(paper["title"])
        print(paper["uri"])
        print()

print("=" * 70)
print("Finished.")