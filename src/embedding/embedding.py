from sentence_transformers import SentenceTransformer
from ingestion.ingestion import documents
from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, Distance, PointStruct

model = SentenceTransformer("BAAI/bge-m3")

texts = [doc.page_content for doc in documents]
embeddings = model.encode(texts, batch_size=16, show_progress_bar=True, normalize_embeddings=True)
print(embeddings.shape)

client = QdrantClient(path="./qdrant_data")

client.create_collection(
    collection_name="my_collection",
    vectors_config=VectorParams(size=embeddings.shape[1],
        distance=Distance.COSINE),
)

client.upload_collection(
    collection_name="my_collection",
    vectors=embeddings,
    payload=[{"text": doc.page_content, **doc.metadata} for doc in documents],
    ids=range(len(embeddings)),
    batch_size=256,
    parallel=1
)

print(client.count("my_collection").count)
