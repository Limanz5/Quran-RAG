from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient
from qdrant_client.models import Filter, FieldCondition, MatchValue

class QueryProcessor:
    def __init__(self, model):
        self.model = model

    def embed_query(self, query: str):

            if not query or not query.strip():
                raise ValueError("Query cannot be empty")

            vector = self.model.encode(
                query,
                normalize_embeddings=True
            )

            return vector.tolist()

class QuranRetrieval:
    def __init__(self,client, collection_name, query_processor):
        self.client = client
        self.collection_name = collection_name
        self.query_processor = query_processor

    def retrieve(self, query, top_k=5):
        query_vector = self.query_processor.embed_query(query) #convert query to vector then search qdrant
        result = self.client.query_points(collection_name=self.collection_name, query=query_vector, limit=top_k, with_payload=True, with_vectors=False)

        return result.points

class ResultProcessor:

    @staticmethod
    def process(results):

        retrieved_ayahs = []

        for result in results:

            payload = result.payload

            retrieved_ayahs.append({

                "global_id": payload["global_id"],

                "surah_number": payload["surah_number"],

                "ayah_number": payload["ayah_number"],

                "reference": payload["reference"],

                "text": payload["text"],

                "score": result.score

            })

        return retrieved_ayahs

def retrieve(self, query, top_k=5, surah_number=None):

    query_vector = self.query_processor.embed_query(query)

    query_filter = None

    if surah_number is not None:

        query_filter = Filter(
            must=[
                FieldCondition(
                    key="surah_number",
                    match=MatchValue(value=surah_number)
                )
            ]
        )

    results = self.client.query_points(
        collection_name=self.collection_name,
        query=query_vector,
        query_filter=query_filter,
        limit=top_k,
        with_payload=True,
        with_vectors=False
    )

    return results.points

# to test
# results = retriever.retrieve(
#     query="What does the Quran say about patience?",
#     top_k=5,
#     surah_number=2
# )
