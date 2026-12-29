import json
from pathlib import Path
import hashlib

source = Path(__file__).resolve().parents[2] / "data" / "raw" / "quran-hafs-rasm_uthmani.json"
from collections import Counter
with open(source, "r", encoding="utf-8" ) as file:
    data = json.load(file)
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
    # pass


# Identify duplicate Surah-Ayah combinations
identifiers = [
    (ayah["surah"], ayah["ayah"])
    for ayah in data["ayahs"]
]

duplicates = [
    identifier
    for identifier, count in Counter(identifiers).items()
    if count > 1
]

print("Duplicate records:", duplicates)

# Check whether Ayah numbering is continuous
for surah_number in range(1, 115):
    numbers = sorted(
        ayah["ayah"]
        for ayah in data["ayahs"]
        if ayah["surah"] == surah_number
    )

    expected = list(range(1, len(numbers) + 1))

    if numbers != expected:
        # print(f"Numbering issue in Surah {surah_number}")
        pass

# print(data["meta"])       
import hashlib
import json

# Confirm record count
print("Metadata records:", data["meta"]["records"])
print("Actual records:", len(data["ayahs"]))
print("Expected records:", data["meta"]["edition"]["ayah_count"])

# Validate required fields and data types
invalid_records = []

for index, ayah in enumerate(data["ayahs"]):
    if not (
        isinstance(ayah["surah"], int)
        and isinstance(ayah["ayah"], int)
        and isinstance(ayah["text"], str)
        and ayah["text"].strip()
    ):
        invalid_records.append(index)

print("Invalid records:", len(invalid_records))

# Calculate checksum of my downloaded JSON
# with open(source, "r", encoding="utf-8" ) as file:
file_hash = hashlib.sha256(data.read()).hexdigest()

print("Local JSON SHA-256:", file_hash) 