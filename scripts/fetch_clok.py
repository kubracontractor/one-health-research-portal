import requests
import json
import pandas as pd
import time
import os

# Focused One Health keywords - specific enough to avoid timeout
KEYWORDS = [
    "zoonotic",
    "zoonoses",
    "One Health",
    "antimicrobial resistance",
    "food safety",
    "ecosystem health",
    "planetary health",
    "veterinary",
    "wildlife disease",
    "water quality",
    "biodiversity",
    "climate health",
    "deforestation",
    "food systems",
    "livestock disease",
    "environmental health",
    "vector borne",
    "emerging infectious",
    "animal welfare",
    "soil health"
]

BASE_URL = "https://knowledge.lancashire.ac.uk/cgi/search/archive/simple/export_uclan_JSON.js"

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

# Main process
all_papers = []
seen_ids = set()

print("Starting CLOK data collection...")
print(f"Total keywords to process: {len(KEYWORDS)}")
print("-" * 50)

for keyword in KEYWORDS:
    papers = fetch_papers(keyword)

    new_count = 0
    for paper in papers:
        paper_id = paper.get('eprintid')
        if paper_id and paper_id not in seen_ids:
            seen_ids.add(paper_id)
            all_papers.append(parse_paper(paper, keyword))
            new_count += 1

    print(f"New unique papers added: {new_count}")
    print(f"Total unique papers so far: {len(all_papers)}")
    print("-" * 50)
    time.sleep(2)

# Save to Excel
if all_papers:
    df = pd.DataFrame(all_papers)
    df.to_excel('../data/one_health_papers.xlsx', index=False)
    print(f"\nDone. {len(all_papers)} unique papers saved to one_health_papers.xlsx")
else:
    print("\nNo papers collected. Please check errors above.")