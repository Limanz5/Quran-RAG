import json
from extract import ayahs, data
from grouping import surah_number

for global_id, ayah in enumerate(ayahs, start=1):
    ayah["global_id"] = global_id
    ayah["reference"] = (f"{ayah["surah"]}: {ayah["ayah"]}")   


with open("data/processed/ayahs/quran_ayahs.jsonl", "w", encoding="utf-8") as f:
    for ayah in ayahs:
        record = {
            "global_id": ayah["global_id"],
            "surah_number": ayah["surah"],
            "ayah_number": ayah["ayah"],
            "reference": ayah["reference"],
            "text_uthami": ayah["text"]

        } 
        f.write(json.dumps(record, ensure_ascii=False) + "\n")



 #validate
 # 
assert len(ayahs) == 6236

assert len({
    a["global_id"] for a in ayahs
}) == 6236

assert len({
    (a["surah"], a["ayah"]) for a in ayahs
}) == 6236

assert [a["global_id"] for a in ayahs] == list(
    range(1, 6237)
)

# assert len(data) == 114

print("Dataset validation successful.")        