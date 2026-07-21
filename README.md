# One Health Research Portal

A searchable web portal for discovering One Health research at the University of Lancashire, developed during a Graduate Internship (June to July 2026).

## About

The portal brings together over 7,000 research publications into a single searchable platform, allowing researchers to find relevant work, explore One Health themes and discover potential collaborators across the University.

## Features

- Hybrid search combining TF-IDF and Sentence-BERT semantic search
- Browse and filter by seven One Health categories
- Filter by publication year
- Individual publication pages with full metadata
- Collaboration Hub for researchers to register interests
- Further Resources page with international One Health links
- Responsive interface built with Bootstrap 5

## Tech Stack

- Python, Flask
- SQLite
- TF-IDF (scikit-learn) and Sentence-BERT (sentence-transformers)
- HTML, CSS, Bootstrap 5, JavaScript
- OAI-PMH metadata harvesting

## How the Search Works

1. Metadata matching on title, author, keywords and category
2. TF-IDF retrieval of top 200 candidate publications
3. Sentence-BERT semantic re-ranking of candidates

## Setup

1. Install dependencies: `pip install -r requirements.txt`
2. Navigate to the app folder: `cd app`
3. Run: `python app.py`
4. Open: `http://127.0.0.1:5000`

## Developed By

Kubra Siraj Contractor  
Graduate Intern, One Health Project  
University of Lancashire, 2026
