import sqlite3
import os
import joblib
import numpy as np

from sentence_transformers import SentenceTransformer

DB_PATH = "../app/one_health.db"
MARKDOWN_FOLDER = "../data/markdown"

print("Loading SBERT model...")

model = SentenceTransformer("all-MiniLM-L6-v2")

print("Loading papers...")

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

cursor.execute("""
SELECT
    id,
    title,
    authors,
    abstract,
    keywords,
    one_health_category
FROM papers
""")

papers = cursor.fetchall()

print(f"Loaded {len(papers)} papers")

documents = []
paper_ids = []

for paper in papers:

    paper_id, title, authors, abstract, keywords, category = paper

    full_text = ""

    md_path = os.path.join(
        MARKDOWN_FOLDER,
        str(paper_id),
        f"{paper_id}.md"
    )

    if os.path.exists(md_path):

        try:
            with open(md_path, "r", encoding="utf-8") as f:
                full_text = f.read()
        except:
            pass

    text = " ".join([

        str(title or ""),

        str(authors or ""),

        str(abstract or ""),

        str(keywords or ""),

        str(category or ""),

        full_text

    ])

    documents.append(text)
    paper_ids.append(paper_id)

conn.close()

print("Generating embeddings...")

embeddings = model.encode(
    documents,
    show_progress_bar=True,
    convert_to_numpy=True
)

os.makedirs("../models", exist_ok=True)

joblib.dump(
    embeddings,
    "../models/sbert_embeddings.pkl"
)

joblib.dump(
    paper_ids,
    "../models/sbert_paper_ids.pkl"
)

print("SBERT index saved.")
print("Embeddings shape:", embeddings.shape)