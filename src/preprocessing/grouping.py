import json
from collections import defaultdict
from extract import data, ayahs

# print(type(data))

surahs = defaultdict(list)

for ayah in ayahs:
    surahs[ayah["surah"]].append(ayah)

for surah_number in surahs:
    surahs[surah_number].sort(key=lambda x: x["ayah"])  

structured_surah = []

for surah_number, verses in surahs.items():
    # print(f"surah {surah_number}, {len(verses)} ayahs")  
    surah_data = {
        "surah_number": surah_number,
        "ayah_count": len(verses),
        "ayahs": [
            {
                    "ayah_number": verse["ayah"],
                    "text_uthami": verse["text"]
            }
            for verse in verses
        ]
    }
    structured_surah.append(surah_data)

with open("data/processed/surahs/surah_001.json", "w", encoding="utf-8") as f:
     json.dump(structured_surah, f, ensure_ascii=False, indent=4)    


    # pass~elzy


