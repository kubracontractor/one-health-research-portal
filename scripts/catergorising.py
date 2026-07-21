import pandas as pd
import re

EXCEL_PATH = "../data/one_health_papers.xlsx"

# Category keyword mapping
# Each category has a list of keywords to match against
# title, abstract, keywords, subjects and search_keyword

CATEGORY_KEYWORDS = {
    "Human Health": [
        "human health", "public health", "mental health", "epidemiology",
        "clinical", "medicine", "medical", "patient", "hospital", "disease prevention",
        "nutrition", "obesity", "diet", "wellbeing", "well-being", "occupational health",
        "occupational", "urban health", "built environment", "community health",
        "health promotion", "healthcare", "mortality", "morbidity", "pandemic",
        "covid", "coronavirus", "vaccine", "vaccination", "therapy", "treatment",
        "drug", "pharmaceutical", "pharmacy", "nursing", "midwifery", "dentistry",
        "physiotherapy", "psychology", "psychiatry", "mental illness", "depression",
        "anxiety", "dementia", "cancer", "diabetes", "hypertension", "cardiovascular"
    ],

    "Animal Health": [
        "animal health", "veterinary", "wildlife", "livestock", "animal welfare",
        "tick borne", "tick-borne", "zoonotic", "zoonoses", "zoonosis",
        "animal disease", "companion animal", "pet", "cattle", "sheep", "pig",
        "poultry", "horse", "equine", "bovine", "ovine", "porcine", "feline",
        "canine", "avian", "fish", "aquaculture", "marine animal", "wild animal",
        "primate", "rodent", "bat", "bird", "insect vector", "parasite",
        "helminth", "protozoa", "vector borne", "vector-borne", "fauna",
        "animal behaviour", "animal behavior", "animal nutrition", "herd health"
    ],

    "Plant Health": [
        "plant health", "plant disease", "plant pathology", "crop disease",
        "medicinal plant", "herbal medicine", "botanical", "horticulture",
        "agroecology", "phytochemical", "phytochemicals", "plant pathogen",
        "plant infection", "crop protection", "crop health", "crop yield",
        "vegetation", "flora", "fungal disease", "plant fungus", "plant virus",
        "plant bacteria", "weed", "pest management", "plant pest",
        "tree disease", "forest health", "plant immunity", "plant resistance",
        "seed", "germination", "photosynthesis", "chlorophyll", "plant growth",
        "herbicide", "plant ecology", "plant biology", "ethnobotany"
    ],

    "Environment": [
        "environment", "ecosystem", "biodiversity", "water quality", "air quality",
        "soil health", "microplastics", "pollution", "contamination", "habitat",
        "conservation", "ecology", "ecological", "marine", "freshwater",
        "river", "lake", "ocean", "sea", "wetland", "forest", "woodland",
        "soil contamination", "heavy metal", "arsenic", "lead", "mercury",
        "environmental health", "environmental impact", "land use",
        "land degradation", "erosion", "groundwater", "surface water",
        "air pollution", "noise pollution", "plastic", "waste", "toxic",
        "chemical exposure", "environmental monitoring", "nature"
    ],

    "Food Systems & Agriculture": [
        "food safety", "food systems", "food security", "agriculture",
        "farming", "pesticide", "pesticides", "agroecology", "food production",
        "food chain", "food supply", "food contamination", "foodborne",
        "food borne", "food quality", "food policy", "dietary", "nutrition",
        "crop", "harvest", "irrigation", "fertiliser", "fertilizer",
        "organic farming", "sustainable agriculture", "food waste",
        "food processing", "food labelling", "food labeling", "livestock farming",
        "dairy", "meat production", "fish farming", "aquaculture",
        "food sovereignty", "smallholder", "food system"
    ],

    "Microbiology & Infectious Disease": [
        "antimicrobial resistance", "antimicrobial", "antibiotic resistance",
        "antibiotic", "antifungal resistance", "antifungal", "drug resistance",
        "microbiology", "microbiome", "gut microbiome", "microorganism",
        "bacteria", "bacterial", "virus", "viral", "fungal", "fungus",
        "pathogen", "infectious disease", "emerging infectious", "infection",
        "zoonotic", "zoonoses", "neglected tropical", "tropical disease",
        "malaria", "tuberculosis", "hiv", "ebola", "influenza", "salmonella",
        "escherichia", "campylobacter", "listeria", "clostridium",
        "vector borne", "vector-borne", "parasite", "parasitic",
        "probiotic", "microbiota", "resistome", "plasmid", "gene transfer"
    ],

    "Sustainability & Climate": [
        "sustainability", "sustainable", "climate health", "climate change",
        "climate migration", "deforestation", "planetary health",
        "global warming", "greenhouse gas", "carbon", "emissions",
        "renewable energy", "net zero", "carbon footprint", "climate crisis",
        "climate adaptation", "climate resilience", "biodiversity loss",
        "species extinction", "habitat destruction", "environmental degradation",
        "sustainable development", "un sdg", "sdg", "sustainability goals",
        "circular economy", "green infrastructure", "rewilding",
        "carbon sequestration", "ecosystem services", "natural capital"
    ]
}

# Keyword to category mapping for search_keyword column

SEARCH_KEYWORD_MAP = {
    "zoonotic": ["Animal Health", "Microbiology & Infectious Disease"],
    "zoonoses": ["Animal Health", "Microbiology & Infectious Disease"],
    "One Health": ["Human Health", "Animal Health", "Environment"],
    "antimicrobial resistance": ["Microbiology & Infectious Disease"],
    "food safety": ["Food Systems & Agriculture"],
    "ecosystem health": ["Environment"],
    "planetary health": ["Sustainability & Climate"],
    "veterinary": ["Animal Health"],
    "wildlife disease": ["Animal Health", "Microbiology & Infectious Disease"],
    "water quality": ["Environment"],
    "biodiversity": ["Environment", "Sustainability & Climate"],
    "climate health": ["Sustainability & Climate"],
    "deforestation": ["Sustainability & Climate", "Environment"],
    "food systems": ["Food Systems & Agriculture"],
    "livestock disease": ["Animal Health", "Food Systems & Agriculture"],
    "environmental health": ["Environment", "Human Health"],
    "vector borne": ["Animal Health", "Microbiology & Infectious Disease"],
    "emerging infectious": ["Microbiology & Infectious Disease"],
    "animal welfare": ["Animal Health"],
    "soil health": ["Environment"],
    "mental health": ["Human Health"],
    "air quality": ["Environment", "Human Health"],
    "nutrition": ["Human Health", "Food Systems & Agriculture"],
    "obesity": ["Human Health"],
    "urban health": ["Human Health", "Environment"],
    "pesticides": ["Food Systems & Agriculture", "Environment"],
    "microplastics": ["Environment"],
    "gut microbiome": ["Microbiology & Infectious Disease", "Human Health"],
    "neglected tropical diseases": ["Microbiology & Infectious Disease"],
    "occupational health": ["Human Health"],
    "antifungal resistance": ["Microbiology & Infectious Disease"],
    "tick borne": ["Animal Health", "Microbiology & Infectious Disease"],
    "climate migration": ["Sustainability & Climate", "Human Health"],
    "built environment": ["Human Health", "Environment"],
    "drug resistance": ["Microbiology & Infectious Disease"],
    "plant health": ["Plant Health"],
    "plant disease": ["Plant Health"],
    "medicinal plants": ["Plant Health", "Human Health"],
    "crop disease": ["Plant Health", "Food Systems & Agriculture"],
    "phytochemicals": ["Plant Health", "Human Health"],
    "herbal medicine": ["Plant Health", "Human Health"],
    "botanical": ["Plant Health"],
    "agroecology": ["Food Systems & Agriculture", "Plant Health"],
    "plant pathology": ["Plant Health"],
    "horticulture": ["Plant Health"]
}

# Helper: clean and lowercase text for matching

def clean_text(text):
    if pd.isna(text) or text is None:
        return ""
    return str(text).lower().strip()

# Core: assign categories to a single paper
# Returns a list of matched categories
def assign_categories(row):
    # Combine all text fields into one searchable string
    combined = " ".join([
        clean_text(row.get('title', '')),
        clean_text(row.get('abstract', '')),
        clean_text(row.get('keywords', '')),
        clean_text(row.get('subjects', '')),
        clean_text(row.get('search_keyword', ''))
    ])

    matched_categories = set()

    # Step 1: Match against category keyword lists
    for category, keywords in CATEGORY_KEYWORDS.items():
        for kw in keywords:
            if kw.lower() in combined:
                matched_categories.add(category)
                break  # No need to check more keywords for this category

    # Step 2: Also use search_keyword direct mapping as a safety net
    search_kw = clean_text(row.get('search_keyword', ''))
    if search_kw in SEARCH_KEYWORD_MAP:
        for cat in SEARCH_KEYWORD_MAP[search_kw]:
            matched_categories.add(cat)

    return sorted(list(matched_categories))

# Main process
print("Loading Excel file...")
df = pd.read_excel(EXCEL_PATH)
print(f"Total papers: {len(df)}")

print("Assigning One Health categories...")

uncategorised_count = 0
newly_categorised = 0

for idx, row in df.iterrows():

    if idx % 1000 == 0:
        print(f"Processed {idx} papers...")

    # Skip papers that already have a category
    existing_category = row.get('one_health_category')

    if pd.notna(existing_category) and str(existing_category).strip() != "":
        continue

    # Only categorise empty rows
    cats = assign_categories(row)

    if cats:
        df.at[idx, 'one_health_category'] = " | ".join(cats)
        newly_categorised += 1
    else:
        df.at[idx, 'one_health_category'] = "Uncategorised"
        uncategorised_count += 1

#df['one_health_category'] = categories_assigned

# Summary
print(f"\nCategorisation complete!")
print(f"Total papers:        {len(df)}")
print(f"Successfully tagged: {len(df) - uncategorised_count}")
print(f"Newly categorised: {newly_categorised}")
print(f"Still uncategorised: {uncategorised_count}")

print(f"\nCategory breakdown:")
all_cats = []
for cats in df['one_health_category']:
    for cat in cats.split(" | "):
        all_cats.append(cat.strip())

cat_series = pd.Series(all_cats)
print(cat_series.value_counts().to_string())

# Saving
df.to_excel(EXCEL_PATH, index=False)
print(f"\nSaved to: {EXCEL_PATH}")

