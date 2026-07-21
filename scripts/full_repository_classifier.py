import pandas as pd
from sentence_transformers import SentenceTransformer, util
from anchors import ANCHORS
from exclusions import EXCLUSION_WORDS

print("Loading model...")
model = SentenceTransformer('all-MiniLM-L6-v2')

print("Loading dataset...")
df = pd.read_csv("all_clok_metadata.csv")

# Remove missing values
df["title"] = df["title"].fillna("")
df["abstract"] = df["abstract"].fillna("")

# Take a random sample of 200 papers
sample_df = df.sample(n=200, random_state=42)

print("Encoding anchors...")
anchor_embeddings = model.encode(
    ANCHORS,
    convert_to_tensor=True
)

results = []

print("Classifying papers...")

for index, row in sample_df.iterrows():

    text = f"{row['title']}. {row['abstract']}"

    paper_embedding = model.encode(
        text,
        convert_to_tensor=True
    )

    similarities = util.cos_sim(
        paper_embedding,
        anchor_embeddings
    )[0]

    max_score = float(similarities.max())
    best_anchor = ANCHORS[int(similarities.argmax())]

    title_lower = row["title"].lower()

    excluded = any(
        word in title_lower
        for word in EXCLUSION_WORDS
    )

    included = (max_score >= 0.25) and (not excluded)

    results.append({
        "title": row["title"],
        "score": round(max_score, 3),
        "best_anchor": best_anchor,
        "excluded_by_rule": excluded,
        "included": included
    })

results_df = pd.DataFrame(results)

results_df.to_csv(
    "one_health_candidates_sbert.csv",
    index=False
)

print("\nFinished.")
print("Included papers:",
      results_df["included"].sum())

print("Excluded papers:",
      (~results_df["included"]).sum())