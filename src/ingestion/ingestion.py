from langchain_core.documents import Document
import json

documents = []

with open("data/processed/ayahs/quran_ayahs.jsonl", "r", encoding="utf-8") as f:
    for line in f:
       ayah=json.loads(line)
       doc = Document(page_content=ayah["text_uthami"], metadata={"global_id": ayah["global_id"], "surah_number": ayah["surah_number"], "ayah_number": ayah["ayah_number"], "reference": ayah["reference"]})
       documents.append(doc)

print(f"loaded {len(documents)} documents")
