import sqlite3
import os
import joblib

from sklearn.feature_extraction.text import TfidfVectorizer

DB_PATH = "../app/one_health.db"
MARKDOWN_FOLDER = "../data/markdown"

print("Loading papers from database...")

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

corpus = []
paper_ids = []

for paper in papers:

    paper_id, title, authors, abstract, keywords, category = paper

    # ==========================================================
    # Read markdown if available
    # ==========================================================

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

    # ==========================================================
    # Prepare author names for better searching
    #
    # Database:
    # Smith, John; Contractor, Kubra
    #
    # Search index becomes:
    # Smith, John
    # John Smith
    # Contractor, Kubra
    # Kubra Contractor
    # ==========================================================

    authors_search = str(authors or "")

    extra_author_names = []

    for author in authors_search.split(";"):

        author = author.strip()

        if "," in author:

            surname, firstname = author.split(",", 1)

            surname = surname.strip()
            firstname = firstname.strip()

            extra_author_names.append(
                f"{firstname} {surname}"
            )

    authors_search += " " + " ".join(extra_author_names)

    # ==========================================================
    # Build searchable text
    # ==========================================================

    search_text = " ".join([

        # Highest priority
        str(title or ""),
        str(title or ""),
        str(title or ""),

        # Authors (high priority)
        authors_search,
        authors_search,
        authors_search,

        # Abstract
        str(abstract or ""),

        # Keywords
        str(keywords or ""),
        str(keywords or ""),

        # Category
        str(category or ""),

        # Markdown (lowest priority)
        full_text

    ])

    corpus.append(search_text)
    paper_ids.append(paper_id)

conn.close()

print("Building TF-IDF index...")

vectorizer = TfidfVectorizer(
    stop_words="english",
    max_features=20000
)

tfidf_matrix = vectorizer.fit_transform(corpus)

os.makedirs("../models", exist_ok=True)

joblib.dump(
    vectorizer,
    "../models/tfidf_vectorizer.pkl"
)

joblib.dump(
    tfidf_matrix,
    "../models/tfidf_matrix.pkl"
)

joblib.dump(
    paper_ids,
    "../models/paper_ids.pkl"
)

print("Index built successfully")
print(f"Matrix shape: {tfidf_matrix.shape}")