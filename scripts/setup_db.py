import sqlite3
import pandas as pd
import os

# Paths
DB_PATH = "../app/one_health.db"
EXCEL_PATH = "../data/one_health_papers.xlsx"

def create_database():
    print("Creating database...")
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Create papers table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS papers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            authors TEXT,
            author_emails TEXT,
            abstract TEXT,
            keywords TEXT,
            subjects TEXT,
            year TEXT,
            doi TEXT,
            publication TEXT,
            clok_url TEXT,
            pdf_url TEXT,
            search_keyword TEXT,
            one_health_category TEXT,
            school TEXT,
            orcid_links TEXT
        )
    ''')
    
    # Create activities table (empty for now)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS activities (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            description TEXT,
            lead_researcher TEXT,
            school TEXT,
            email TEXT,
            one_health_category TEXT,
            activity_type TEXT,
            start_date TEXT,
            end_date TEXT,
            links TEXT,
            image_path TEXT,
            caption TEXT
        )
    ''')
    
    # Create collaboration interest table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS collaboration_interest (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            category TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    conn.commit()
    print("Tables created successfully")
    return conn, cursor

def import_papers(conn, cursor):
    print("\nLoading Excel file...")
    df = pd.read_excel(EXCEL_PATH)
    print(f"Loaded {len(df)} papers from Excel")

    # Clear existing papers to avoid duplicates on re-run
    cursor.execute("DELETE FROM papers")
    print("Cleared existing papers table")

    # Import each row
    imported = 0
    skipped = 0

    for idx, row in df.iterrows():
        try:
            cursor.execute('''
                INSERT INTO papers (
                    title, authors, author_emails, abstract,
                    keywords, subjects, year, doi, publication,
                    clok_url, pdf_url, search_keyword,
                    one_health_category, school, orcid_links
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                str(row.get('title', '') or ''),
                str(row.get('authors', '') or ''),
                str(row.get('author_emails', '') or ''),
                str(row.get('abstract', '') or ''),
                str(row.get('keywords', '') or ''),
                str(row.get('subjects', '') or ''),
                str(row.get('year', '') or ''),
                str(row.get('doi', '') or ''),
                str(row.get('publication', '') or ''),
                str(row.get('clok_url', '') or ''),
                str(row.get('pdf_url', '') or ''),
                str(row.get('search_keyword', '') or ''),
                str(row.get('one_health_category', '') or ''),
                str(row.get('school', '') or ''),
                str(row.get('orcid_links', '') or '')
            ))
            imported += 1

        except Exception as e:
            print(f"Skipped row {idx}: {e}")
            skipped += 1

    conn.commit()
    print(f"\nImport complete!")
    print(f"Papers imported:  {imported}")
    print(f"Papers skipped:   {skipped}")

def verify_database(conn):
    cursor = conn.cursor()
    
    print("\nVerifying database...")
    
    # Total papers
    cursor.execute("SELECT COUNT(*) FROM papers")
    total = cursor.fetchone()[0]
    print(f"Total papers in database: {total}")

    # Sample paper
    cursor.execute("SELECT title, year, one_health_category FROM papers LIMIT 1")
    sample = cursor.fetchone()
    print(f"\nSample paper:")
    print(f"  Title:    {sample[0][:60]}...")
    print(f"  Year:     {sample[1]}")
    print(f"  Category: {sample[2]}")

    # Category breakdown
    print(f"\nCategory breakdown:")
    cursor.execute("""
        SELECT one_health_category, COUNT(*) as count 
        FROM papers 
        GROUP BY one_health_category 
        ORDER BY count DESC
        LIMIT 10
    """)
    for row in cursor.fetchall():
        print(f"  {row[0][:50]}: {row[1]}")

    # Activities table
    cursor.execute("SELECT COUNT(*) FROM activities")
    act_count = cursor.fetchone()[0]
    print(f"\nActivities table: {act_count} entries (empty - ready for later)")

# Run everything

if __name__ == "__main__":
    # Remove existing database to start fresh
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
        print(f"Removed existing {DB_PATH}")

    conn, cursor = create_database()
    import_papers(conn, cursor)
    verify_database(conn)
    conn.close()
    
    print(f"\nDatabase ready at: {DB_PATH}")
    #"Next step: run app.py to start the Flask server"