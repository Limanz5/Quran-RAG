import os 
import json
from pathlib import Path

source = Path(__file__).resolve().parents[2] / "data" / "raw" / "quran-hafs-rasm_uthmani.json"

with open(source, "r", encoding="utf-8" ) as file:
    data = json.load(file)

print(type(data))
print(data.keys())   

ayahs = data["ayahs"]

print(type(ayahs))
print(len(ayahs))
print(ayahs[0])

for ayah in ayahs:
    if ayah["surah"] == 1 and ayah["ayah"] == 7:
        print(ayah["text"])

from collections import Counter

# Count Ayahs in each Surah
surah_counts = Counter(
    ayah["surah"] for ayah in data["ayahs"]
)

# Check the number of Surahs
print("Number of Surahs:", len(surah_counts))

# Check the Surah numbering
print("First Surah:", min(surah_counts))
print("Last Surah:", max(surah_counts))

# Display the number of Ayahs in each Surah
for surah_number in sorted(surah_counts):
    print(f"Surah {surah_number}: {surah_counts[surah_number]} Ayahs")