import pandas as pd
from sentence_transformers import SentenceTransformer, util

print("Loading SBERT model...")
model = SentenceTransformer('all-MiniLM-L6-v2')

print("Loading dataset...")
df = pd.read_csv("all_clok_metadata.csv")

# Handle missing values
df["title"] = df["title"].fillna("")
df["abstract"] = df["abstract"].fillna("")

# Create combined text
df["text"] = df["title"] + ". " + df["abstract"]

# One Health definition
one_health_definition = """
One Health is an integrated approach that recognises the connection between
human health, animal health, plant health and environmental health.
It includes public health, infectious disease, antimicrobial resistance,
food safety, ecosystem health, biodiversity, sustainability and zoonotic diseases.
"""

print("Encoding One Health definition...")
definition_embedding = model.encode(
    one_health_definition,
    convert_to_tensor=True
)

scores = []

print("Calculating similarities...")

for i, text in enumerate(df["text"]):

    paper_embedding = model.encode(
        text,
        convert_to_tensor=True
    )

    similarity = util.cos_sim(
        definition_embedding,
        paper_embedding
    ).item()

    scores.append(similarity)

    if (i + 1) % 1000 == 0:
        print(f"{i + 1} papers processed")

df["similarity_score"] = scores

# Keep papers with similarity >= 0.4
filtered_df = df[df["similarity_score"] >= 0.4]

filtered_df = filtered_df.sort_values(
    by="similarity_score",
    ascending=False
)

filtered_df.to_csv(
    "sbert_one_health_candidates.csv",
    index=False
)

print("\nDone.")
print("Candidate papers:", len(filtered_df))