import pandas as pd
import json
import os
import glob

EXCEL_PATH = "../data/one_health_papers.xlsx"
JSON_FOLDER = "../data/json_exports/"

# Step 1: Load existing Excel

print("Loading existing Excel file...")
df = pd.read_excel(EXCEL_PATH)
print(f"Loaded {len(df)} papers")


# Step 2: Build a lookup dictionary from all JSON files
# Key: eprintid, Value: { school, orcid_map }
# orcid_map: { "Surname, Firstname": "orcid_url" }

print("\nReading existing JSON files...")

paper_lookup = {}  # eprintid -> { school, orcids }

json_files = glob.glob(os.path.join(JSON_FOLDER, "*.json"))
print(f"Found {len(json_files)} JSON files")

for filepath in json_files:
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)

        for paper in data:
            eprintid = paper.get('eprintid')
            if not eprintid:
                continue

            if eprintid in paper_lookup:
                continue  # Already processed this paper

            # --- Extract school from diss_divisions ---
            divisions = paper.get('diss_divisions', [])
            if isinstance(divisions, list):
                school = ' | '.join(divisions)
            elif isinstance(divisions, str):
                school = divisions
            else:
                school = ''

            # --- Extract ORCID per author ---
            # Build a dict of author_name -> orcid_url
            orcid_map = {}
            creators = paper.get('creators', [])
            for creator in creators:
                name_obj = creator.get('name', {})
                family = name_obj.get('family', '')
                given = name_obj.get('given', '')
                full_name = f"{family}, {given}".strip(', ')

                # ORCID can be in different fields
                orcid = ''
                if creator.get('orcid'):
                    orcid = f"https://orcid.org/{creator.get('orcid')}"
                elif creator.get('id') and 'orcid.org' in str(creator.get('id', '')):
                    orcid = creator.get('id')

                if full_name and orcid:
                    orcid_map[full_name] = orcid

            paper_lookup[eprintid] = {
                'school': school,
                'orcid_map': orcid_map
            }

    except json.JSONDecodeError:
        print(f"Could not parse: {filepath}")
    except Exception as e:
        print(f"Error reading {filepath}: {e}")

print(f"Built lookup for {len(paper_lookup)} unique papers from JSON files")

# Step 3: Match papers in Excel to lookup and add fields

print("\nMatching papers and extracting missing fields...")

# Add new columns if they don't exist
if 'school' not in df.columns:
    df['school'] = ''
if 'orcid_links' not in df.columns:
    df['orcid_links'] = ''

school_filled = 0
orcid_filled = 0
not_matched = 0

for idx, row in df.iterrows():
    # Try to match by clok_url to get eprintid
    clok_url = str(row.get('clok_url', ''))
    eprintid = None

    # Extract eprintid from clok_url
    # URL format: https://knowledge.lancashire.ac.uk/id/eprint/12345/
    if '/eprint/' in clok_url:
        try:
            eprintid = int(clok_url.rstrip('/').split('/eprint/')[-1])
        except:
            pass

    if eprintid and eprintid in paper_lookup:
        entry = paper_lookup[eprintid]

        # Add school
        if entry['school'] and (pd.isna(row.get('school')) or str(row.get('school', '')).strip() == ''):
            df.at[idx, 'school'] = entry['school']
            school_filled += 1

        # Add ORCID links as formatted string
        # Format: "Author Name: orcid_url | Author Name2: orcid_url2"
        if entry['orcid_map']:
            orcid_str = ' | '.join([f"{name}: {url}" for name, url in entry['orcid_map'].items()])
            if pd.isna(row.get('orcid_links')) or str(row.get('orcid_links', '')).strip() == '':
                df.at[idx, 'orcid_links'] = orcid_str
                orcid_filled += 1
    else:
        not_matched += 1


# Step 4: Save updated Excel
df.to_excel(EXCEL_PATH, index=False)

print(f"\nDone!")
print(f"School filled:       {school_filled}")
print(f"ORCID filled:        {orcid_filled}")
print(f"Not matched:         {not_matched}")
print(f"Total papers:        {len(df)}")
print(f"\nNew columns added:   school, orcid_links")
print(f"Saved to:            {EXCEL_PATH}")
print(f"\nNote: Papers not matched means their eprintid was not found")
print(f"in the existing JSON files - this is normal for some papers.")