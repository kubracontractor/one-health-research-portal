from sickle import Sickle
import pandas as pd

sickle = Sickle("https://knowledge.lancashire.ac.uk/cgi/oai2")

records = sickle.ListRecords(metadataPrefix='oai_dc')

data = []

count = 0

for record in records:

    if record.deleted:
        print(f"Skipping deleted record: {record.header.identifier}")
        continue

    md = record.metadata

    data.append({
    "oai_id": record.header.identifier,
    "title": "; ".join([str(x) for x in md.get("title", []) if x]),
    "authors": " | ".join([str(x) for x in md.get("creator", []) if x]),
    "abstract": " ".join([str(x) for x in md.get("description", []) if x]),
    "date": "; ".join([str(x) for x in md.get("date", []) if x]),
    "publisher": "; ".join([str(x) for x in md.get("publisher", []) if x]),
    "identifier": " | ".join([str(x) for x in md.get("identifier", []) if x]),
    "relation": " | ".join([str(x) for x in md.get("relation", []) if x]),
    "type": " | ".join([str(x) for x in md.get("type", []) if x])
    })

    count += 1

    if count % 1000 == 0:
        print(f"{count} records harvested")

df = pd.DataFrame(data)

df.to_csv("all_clok_metadata.csv", index=False)

print("\nDone.")
print("Total records:", len(df))