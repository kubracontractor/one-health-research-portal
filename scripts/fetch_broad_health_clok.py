import requests
import json
import pandas as pd
import time
import os
 
# New keywords only - ones not in the original fetch_clok.py
NEW_KEYWORDS = [

    # Public and Human Health
    "public health",
    "health inequalities",
    "health promotion",
    "health behaviour",
    "wellbeing",
    "well-being",
    "healthcare",
    "primary care",
    "community health",

    # Clinical and Healthcare
    "clinical",
    "patient care",
    "rehabilitation",
    "therapy",
    "nursing",
    "midwifery",
    "maternal health",
    "child health",
    "neonatal",
    "breastfeeding",

    # Disease and Epidemiology
    "infectious disease",
    "epidemiology",
    "infection control",
    "pandemic",
    "COVID-19",
    "microbiology",
    "pathogen",

    # Major Diseases
    "cancer",
    "diabetes",
    "stroke",
    "cardiovascular disease",
    "respiratory disease",

    # Mental Health
    "depression",
    "anxiety",
    "psychiatry",
    "psychology",
    "mental wellbeing",

    # Environment and Sustainability
    "pollution",
    "air pollution",
    "water pollution",
    "sustainability",
    "conservation",
    "climate change",
    "ecosystem",

    # Food and Agriculture
    "food security",
    "farming",
    "agriculture",

    # Animal Health
    "animal health",
    "veterinary medicine",

    # Microbiology and Infection
    "bacteria",
    "virus",
    "microbiome"
]
 
BASE_URL = "https://knowledge.lancashire.ac.uk/cgi/search/archive/simple/export_uclan_JSON.js"
 
EXCEL_PATH = "../data/one_health_papers.xlsx"
 
def fetch_papers(keyword):
    url = f"{BASE_URL}?screen=Search&dataset=archive&_action_export=1&output=JSON&exp=0|1||archive|-|q%3A%3AALL%3AIN%3A{keyword.replace(' ', '+')}|-|&n=200&cache="
 
    print(f"Fetching: {keyword}")
 
    try:
        response = requests.get(url, timeout=30)
        print(f"Status: {response.status_code}, Size: {len(response.text)} chars")
 
        if response.status_code == 200:
            filename = keyword.replace(" ", "_") + ".json"
            os.makedirs("../data/json_exports", exist_ok=True)
            filepath = f"../data/json_exports/{filename}"
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(response.text)
            print(f"Saved to: {filepath}")
 
            try:
                data = json.loads(response.text)
                print(f"Parsed {len(data)} papers")
                return data
            except json.JSONDecodeError as e:
                print(f"JSON parse error for {keyword}: {e}")
                print(f"First 200 chars: {response.text[:200]}")
                return []
        else:
            print(f"Bad status for {keyword}: {response.status_code}")
            return []
 
    except requests.exceptions.Timeout:
        print(f"Timeout for keyword: {keyword} - skipping")
        return []
    except Exception as e:
        print(f"Error for {keyword}: {e}")
        return []
 
def parse_paper(paper, keyword):
    creators = paper.get('creators', [])
    authors = ', '.join([
        f"{c['name']['family']}, {c['name']['given']}"
        for c in creators if c.get('name')
    ])
 
    emails = ', '.join([
        c.get('id', '')
        for c in creators
        if c.get('id') and '@' in str(c.get('id', ''))
    ])
 
    pdf_url = ''
    for doc in paper.get('documents', []):
        if doc.get('security') == 'public' and doc.get('mime_type') == 'application/pdf':
            files = doc.get('files', [])
            if files:
                pdf_url = files[0].get('uri', '')
                break
 
    date = paper.get('date', '')
    year = str(date)[:4] if date else ''
 
    return {
        'eprintid': paper.get('eprintid'),
        'title': paper.get('title', ''),
        'authors': authors,
        'author_emails': emails,
        'abstract': paper.get('abstract', ''),
        'keywords': paper.get('keywords', ''),
        'subjects': ', '.join(paper.get('subjects', [])),
        'year': year,
        'doi': paper.get('id_number', ''),
        'publication': paper.get('publication', ''),
        'clok_url': paper.get('uri', ''),
        'pdf_url': pdf_url,
        'search_keyword': keyword,
        'one_health_category': ''
    }
 
# Step 1: Load existing Excel and collect known eprintids

print("Loading existing Excel file...")
 
if os.path.exists(EXCEL_PATH):
    existing_df = pd.read_excel(EXCEL_PATH)
    # Support both with and without eprintid column
    if 'eprintid' in existing_df.columns:
        seen_ids = set(existing_df['eprintid'].dropna().astype(int).tolist())
    else:
        seen_ids = set()
        print("Warning: existing Excel has no eprintid column - deduplication will be limited")
    print(f"Loaded {len(existing_df)} existing papers. Known IDs: {len(seen_ids)}")
else:
    existing_df = pd.DataFrame()
    seen_ids = set()
    print("No existing Excel found - will create a new one")
 
# Step 2: Fetch new keywords and collect only new papers
new_papers = []
 
print(f"\nStarting fetch for {len(NEW_KEYWORDS)} new keywords...")
print("-" * 50)
 
for keyword in NEW_KEYWORDS:
    papers = fetch_papers(keyword)
 
    new_count = 0
    for paper in papers:
        paper_id = paper.get('eprintid')
        if paper_id and paper_id not in seen_ids:
            seen_ids.add(paper_id)
            new_papers.append(parse_paper(paper, keyword))
            new_count += 1
 
    print(f"New unique papers added: {new_count}")
    print(f"Total new papers so far: {len(new_papers)}")
    print("-" * 50)
    time.sleep(2)
 
# Step 3: Append new papers to existing Excel
if new_papers:
    new_df = pd.DataFrame(new_papers)
 
    # Remove eprintid column before saving if it wasn't in original
    # to keep column structure consistent
    if 'eprintid' not in existing_df.columns:
        new_df = new_df.drop(columns=['eprintid'])
 
    combined_df = pd.concat([existing_df, new_df], ignore_index=True)
    combined_df.to_excel(EXCEL_PATH, index=False)
 
    print(f"\nDone!")
    print(f"New papers added:     {len(new_papers)}")
    print(f"Existing papers:      {len(existing_df)}")
    print(f"Total papers now:     {len(combined_df)}")
    print(f"Saved to:             {EXCEL_PATH}")
else:
    print("\nNo new unique papers found from the new keywords.")
    print("All papers from these keywords already exist in your Excel.")
 