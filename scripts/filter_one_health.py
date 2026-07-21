import pandas as pd

# Combine all keywords
KEYWORDS = [
    "zoonotic",
    "zoonoses",
    "one health",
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
    "soil health",
    "mental health",
    "air quality",
    "nutrition",
    "obesity",
    "urban health",
    "pesticides",
    "microplastics",
    "gut microbiome",
    "neglected tropical diseases",
    "occupational health",
    "antifungal resistance",
    "tick borne",
    "climate migration",
    "built environment",
    "drug resistance",
    "plant health",
    "plant disease",
    "medicinal plants",
    "crop disease",
    "phytochemicals",
    "herbal medicine",
    "botanical",
    "agroecology",
    "plant pathology",
    "horticulture"
]

print("Loading dataset...")

df = pd.read_csv("all_clok_metadata.csv")

print("Records loaded:", len(df))

# Fill missing values
df["title"] = df["title"].fillna("")
df["abstract"] = df["abstract"].fillna("")

# Create searchable text
df["search_text"] = (
    df["title"].str.lower() + " " +
    df["abstract"].str.lower()
)

# Count keyword matches
def count_matches(text):
    count = 0

    for keyword in KEYWORDS:
        if keyword.lower() in text:
            count += 1

    return count

print("Calculating keyword scores...")

df["keyword_score"] = df["search_text"].apply(count_matches)

# Keep papers with at least one keyword
filtered_df = df[df["keyword_score"] >= 1]

print("Candidate One Health papers:", len(filtered_df))

filtered_df.to_csv(
    "candidate_one_health.csv",
    index=False
)

print("Done.")