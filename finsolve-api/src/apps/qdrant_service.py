from src.apps.config import settings
from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, Distance, Filter, FieldCondition, MatchAny, PointStruct
from sentence_transformers  import SentenceTransformer

COLLECTION_NAME = settings.collection_name
embedder = SentenceTransformer(settings.embedding_model)

client = QdrantClient(host="localhost", port=6333)

def create_collection() -> str:
    """ Creates a collection given a collection name """
    if not client.collection_exists(COLLECTION_NAME):
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(
                size=embedder.get_sentence_embedding_dimension(),
                distance=Distance.COSINE
            )
        )
    return "Created collection {}".format(COLLECTION_NAME)

def create_embedding(chunk_content: list):
    """ Creates embedding given a chunk content """
    chunk_texts = [chunk['chunk_text'] for chunk in chunk_content]
    embedding_chunks = embedder.encode(chunk_texts, show_progress_bar=True)
    print(f"Shape: {embedding_chunks.shape}")
    return embedding_chunks

def get_points(chunk_embedding, chunk_content: list) -> list:
    """ Returns points given a embedding and a chunk values """
    points = [
        PointStruct(
            id=chunk_obj['parent_chunk_id'],
            vector = embedded_chunk.tolist(),
            payload={
                "parent_chunk_id": chunk_obj['parent_chunk_id'],
                "collection": chunk_obj['collection'] if len(chunk_obj['collection']) > 0 else [],
                "access_roles": chunk_obj['access_roles'] if len(chunk_obj['access_roles']) > 0 else [],
                "section_title": chunk_obj['section_title'],
                "page_number": chunk_obj['page_number'],
                "chunk_type": chunk_obj['chunk_type'],
                "content": chunk_obj['chunk_content']
            }
        ) for idx, (chunk_obj, embedded_chunk) in enumerate(zip(chunk_content, chunk_embedding))
    ]
    return points

def insert_points(chunk_content: list) -> str:
    """ Inserts points into collection given a collection name """

    print("Start inserting points")

    # Create collection if not exist
    collection_resp = create_collection()
    print(collection_resp)

    # Get vector embedding
    chunk_embedding = create_embedding(chunk_content)

    # Get insert points
    points = get_points(chunk_embedding, chunk_content)
    print(f"Insertion points: {len(points)}")

    # Get Points
    resp = client.upsert(
        collection_name=COLLECTION_NAME,
        points=points,
        wait=True
    )
    return f"Inserted {len(points)} points into collection {COLLECTION_NAME}, Status : {resp.status}"

def retrieve(query: str, top_k: int = 5) -> list[dict]:
    """ Returns points given a query """
    query_vector = embedder.encode(query).tolist()
    results = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_vector,
        limit=top_k,
        with_payload=True,
    )
    return [{**rs.payload, "score": round(rs.score, 4)} for rs in results.points]

def retrieve_by_condition(query: str, collection_types: list, roles: list, top_k: int = 5) -> list[dict]:
    """ Returns points given a collection name and a query with collection types and roles """
    # Encode query to vector
    query_vector = embedder.encode(query).tolist()

    # Build filter
    query_filter = Filter(must=[
                    FieldCondition(key="access_roles", match=MatchAny(any=roles)),
                    FieldCondition(key="collection", match=MatchAny(any=collection_types))
                    ])

    # Query Qdrant
    results = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_vector,
        query_filter=query_filter,
        limit=top_k,
        with_payload=True,
    )

    # Format response safely
    return [{**rs.payload, "score": round(rs.score, 4)} for rs in results.points]
