from flask import Flask, render_template, request, g
import sqlite3
import os
import joblib
from sklearn.metrics.pairwise import cosine_similarity
#load sbert to app.py
from sentence_transformers import SentenceTransformer
import numpy as np

app = Flask(__name__)


DB_PATH = os.path.join(os.path.dirname(__file__), 'one_health.db')

# Loading TF-IDF models (loaded once at startup)
MODELS_PATH = os.path.join(os.path.dirname(__file__), '..', 'models')

vectorizer = joblib.load(
    os.path.join(MODELS_PATH, 'tfidf_vectorizer.pkl')
)

tfidf_matrix = joblib.load(
    os.path.join(MODELS_PATH, 'tfidf_matrix.pkl')
)

paper_ids = joblib.load(
    os.path.join(MODELS_PATH, 'paper_ids.pkl')
)



#sbert loading 
paper_ids = joblib.load(
    os.path.join(MODELS_PATH, 'paper_ids.pkl')
)

# Load SBERT model and embeddings
sbert_model = SentenceTransformer("all-MiniLM-L6-v2")

sbert_embeddings = joblib.load(
    os.path.join(MODELS_PATH, "sbert_embeddings.pkl")
)

sbert_paper_ids = joblib.load(
    os.path.join(MODELS_PATH, "sbert_paper_ids.pkl")
)

print("SBERT loaded successfully.")


print("TF-IDF models loaded successfully.")
# categories with their display colours
CATEGORIES = {
    "Human Health": "#185FA5",
    "Animal Health": "#854F0B",
    "Plant Health": "#3B6D11",
    "Environment": "#0F6E56",
    "Microbiology & Infectious Disease": "#993C1D",
    "Sustainability & Climate": "#534AB7",
    "Food Systems & Agriculture": "#993556"
}
SCHOOL_MAP = {
    "sch_bne": "School of Business and Enterprise",
    "sch_swo": "School of Social Work",
    "sch_pbs": "School of Psychology and Behavioural Sciences",
    "sch_sphs": "School of Sport and Health Sciences",
    "Sch_sp_hs": "School of Sport and Health Sciences"
}
# get database connection
def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db

# close database connection after each request
@app.teardown_appcontext
def close_db(error):
    db = g.pop('db', None)
    if db is not None:
        db.close()

# homepage
@app.route('/')
def index():
    db = get_db()
    total = db.execute("SELECT COUNT(*) FROM papers").fetchone()[0]
    return render_template('index.html', total=total, categories=CATEGORIES)

# search results
'''
@app.route('/search')
def search():
    query = request.args.get('q', '').strip()
    print("SEARCH QUERY:", repr(query))
    category = request.args.get('category', '').strip()
    year_range = request.args.get('year', '').strip()
    
    db = get_db()
    
    # base query
    sql = "SELECT * FROM papers WHERE 1=1"
    params = []
    
    # filter by search term
    if query:
        sql += " AND (title LIKE ? OR abstract LIKE ? OR keywords LIKE ? OR authors LIKE ?)"
      
        params.extend([f'%{query}%', f'%{query}%', f'%{query}%', f'%{query}%'])
    
    # filter by category
    if category:
        sql += " AND one_health_category LIKE ?"
        params.append(f'%{category}%')
    
    # filter by year range
    if year_range == '2020-2025':
        sql += " AND CAST(year AS INTEGER) >= 2020"
    elif year_range == '2015-2019':
        sql += " AND CAST(year AS INTEGER) >= 2015 AND CAST(year AS INTEGER) <= 2019"
    elif year_range == 'before-2015':
        sql += " AND CAST(year AS INTEGER) < 2015"
    
    sql += " ORDER BY year DESC LIMIT 50"
    
    papers = db.execute(sql, params).fetchall()
    
    # get category counts for sidebar
    cat_counts = {}
    for cat in CATEGORIES:
        count = db.execute(
            "SELECT COUNT(*) FROM papers WHERE one_health_category LIKE ?",
            (f'%{cat}%',)
        ).fetchone()[0]
        cat_counts[cat] = count
    
    return render_template('results.html',
        papers=papers,
        query=query,
        category=category,
        year_range=year_range,
        categories=CATEGORIES,
        cat_counts=cat_counts,
        total_results=len(papers)
    )
'''
@app.route('/search')
def search():
    query = request.args.get('q', '').strip()
    category = request.args.get('category', '').strip()
    year_range = request.args.get('year', '').strip()
    page = request.args.get('page', 1, type=int)
    per_page = 10

    db = get_db()

    matched_ids = []

    if query:

        #  Step 1: Metadata search 
        # Exact matches on title, authors, keywords, category.
        # These are highest confidence so they go first.

        metadata_results = db.execute("""
            SELECT id FROM papers
            WHERE title LIKE ?
               OR authors LIKE ?
               OR keywords LIKE ?
               OR one_health_category LIKE ?
        """, (
            f"%{query}%",
            f"%{query}%",
            f"%{query}%",
            f"%{query}%"
        )).fetchall()

        metadata_ids = [row["id"] for row in metadata_results]
        matched_ids.extend(metadata_ids)

        #  Step 2: TF-IDF — retrieve top 200 candidates 
        #  use TF-IDF to get a candidate pool, not the final ranking.
        # SBERT will rerank this pool in Step 3.

        query_vector = vectorizer.transform([query])

        tfidf_scores = cosine_similarity(
            query_vector,
            tfidf_matrix
        ).flatten()

        # Top 200 by TF-IDF score (only those with score > 0)
        top_indices = tfidf_scores.argsort()[::-1][:200]
        candidate_ids = [
            paper_ids[idx]
            for idx in top_indices
            if tfidf_scores[idx] > 0
        ]

        #  Step 3: SBERT reranking of the candidate pool 
        # Only score the candidate papers, not all 7287.
        # Build a lookup from sbert_paper_ids so we can find each
        # candidate's position in the embeddings matrix quickly.

        sbert_id_to_index = {
            pid: i for i, pid in enumerate(sbert_paper_ids)
        }

        # Collect embedding rows for candidates that exist in SBERT index
        candidate_indices = [
            sbert_id_to_index[pid]
            for pid in candidate_ids
            if pid in sbert_id_to_index
        ]

        if candidate_indices:
            query_embedding = sbert_model.encode(
                [query],
                convert_to_numpy=True
            )

            candidate_embeddings = sbert_embeddings[candidate_indices]

            sbert_scores = cosine_similarity(
                query_embedding,
                candidate_embeddings
            ).flatten()

            # Sort candidates by SBERT score descending
            sorted_candidate_positions = sbert_scores.argsort()[::-1]

            reranked_ids = [
                candidate_ids[i]
                for i in sorted_candidate_positions
            ]

        else:
            # Fallback: no SBERT candidates, use TF-IDF order as-is
            reranked_ids = candidate_ids

        # Add reranked TF-IDF/SBERT results after metadata matches
        # (skip any already in matched_ids to avoid duplicates)
        metadata_id_set = set(metadata_ids)

        for pid in reranked_ids:
            if pid not in metadata_id_set:
                matched_ids.append(pid)

    #  Build SQL with matched_ids 

    sql = "SELECT * FROM papers WHERE 1=1"
    count_sql = "SELECT COUNT(*) FROM papers WHERE 1=1"
    params = []

    if query:
        if matched_ids:
            placeholders = ",".join("?" * len(matched_ids))
            sql += f" AND id IN ({placeholders})"
            count_sql += f" AND id IN ({placeholders})"
            params.extend(matched_ids)
        else:
            sql += " AND 1=0"
            count_sql += " AND 1=0"

    #  Category filter 
    if category:
        sql += " AND one_health_category LIKE ?"
        count_sql += " AND one_health_category LIKE ?"
        params.append(f'%{category}%')

    #  Year filter 
    if year_range == '2020-2025':
        sql += " AND CAST(year AS INTEGER) >= 2020"
        count_sql += " AND CAST(year AS INTEGER) >= 2020"
    elif year_range == '2015-2019':
        sql += " AND CAST(year AS INTEGER) >= 2015 AND CAST(year AS INTEGER) <= 2019"
        count_sql += " AND CAST(year AS INTEGER) >= 2015 AND CAST(year AS INTEGER) <= 2019"
    elif year_range == 'before-2015':
        sql += " AND CAST(year AS INTEGER) < 2015"
        count_sql += " AND CAST(year AS INTEGER) < 2015"

    #  Pagination
    total_results = db.execute(count_sql, params).fetchone()[0]
    total_pages = (total_results + per_page - 1) // per_page
    offset = (page - 1) * per_page

    # ORDER BY 
    if query and matched_ids:
        sql += " ORDER BY CASE id"
        for i, pid in enumerate(matched_ids):
            sql += f" WHEN {pid} THEN {i}"
        sql += " END"
    else:
        sql += " ORDER BY year DESC"

    sql += " LIMIT ? OFFSET ?"
    params.extend([per_page, offset])

    papers = db.execute(sql, params).fetchall()

    # Clean NaN values
    cleaned_papers = []
    for p in papers:
        p_dict = dict(p)
        for key, value in p_dict.items():
            if str(value).strip().lower() in ('nan', 'none'):
                p_dict[key] = ''
        cleaned_papers.append(p_dict)

    # Category counts for sidebar 
    cat_counts = {}
    for cat in CATEGORIES:
        count = db.execute(
            "SELECT COUNT(*) FROM papers WHERE one_health_category LIKE ?",
            (f'%{cat}%',)
        ).fetchone()[0]
        cat_counts[cat] = count

    return render_template('results.html',
        papers=cleaned_papers,
        query=query,
        category=category,
        year_range=year_range,
        categories=CATEGORIES,
        cat_counts=cat_counts,
        total_results=total_results,
        page=page,
        total_pages=total_pages,
        per_page=per_page
    )

# individual paper page
@app.route('/paper/<int:paper_id>')
def paper(paper_id):
    db = get_db()
    paper = db.execute("SELECT * FROM papers WHERE id = ?", (paper_id,)).fetchone()
    
    if not paper:
        return "Paper not found", 404
    
    # Convert sqlite row to dictionary
    paper = dict(paper)
    # Remove all nan and None values
    for key, value in paper.items():
        if str(value).strip().lower() in ['nan', 'none']:
            paper[key] = ''
    
    # parse authors and orcid links into a list
    authors_list = []
    authors_raw = paper['authors'].split(', ') if paper['authors'] else []
    
    # build orcid lookup from orcid_links column
    orcid_lookup = {}
    if paper['orcid_links']:
        for entry in paper['orcid_links'].split(' | '):
            if ': ' in entry:
                name, url = entry.split(': ', 1)
                orcid_lookup[name.strip()] = url.strip()
    
    # parse doi into full url
    #doi_url = f"https://doi.org/{paper['doi']}" if paper['doi'] and paper['doi'].strip() else None
    # parse doi into full url
    doi = str(paper['doi']).strip()

    if doi and doi.lower() != 'nan':
        doi_url = f"https://doi.org/{doi}"
    else:
        doi_url = None


    # clean year
    year = str(paper['year']).replace('.0', '') if paper['year'] else ''
    
    print("TITLE:", paper['title'])
    print("DOI:", repr(paper['doi']))
    print("CLOK:", paper['clok_url'])
    print("PDF:", paper['pdf_url'])

    return render_template('paper.html',
        paper=paper,
        authors_list=authors_raw,
        orcid_lookup=orcid_lookup,
        doi_url=doi_url,
        year=year,
        categories=CATEGORIES,
        school_map=SCHOOL_MAP
    )

# activities coming soon page
@app.route('/activities')
def activities():
    return render_template('under_development.html')

@app.route('/collaboration', methods=['GET', 'POST'])
def collaboration():

    db = get_db()

    error = None

    if request.method == 'POST':

        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        categories = request.form.getlist('categories')

        if not (name and email and categories):
            error = "Please complete all fields and select at least one category."

        else:

            for category in categories:

                db.execute(
                    '''
                    INSERT INTO collaboration_interest
                    (name, email, category)
                    VALUES (?, ?, ?)
                    ''',
                    (name, email, category)
                )

            db.commit()

    collaborators = db.execute(
        '''
        SELECT *
        FROM collaboration_interest
        ORDER BY category, name
        '''
    ).fetchall()

    return render_template(
        "collaboration.html",
        collaborators=collaborators,
        categories=CATEGORIES,
        error=error
    )

# about page
@app.route('/about')
def about():
    return render_template('about.html', categories =CATEGORIES)

# further resources page
@app.route('/resources')
def resources():
    return render_template('resources.html')

if __name__ == '__main__':
    app.run(debug=True)