
import os
import json
import hashlib
import threading
from pathlib import Path

import faiss
import numpy as np
import redis

from dotenv import load_dotenv
from openai import OpenAI
from app.models.models import models

load_dotenv()

# --------------------------------------------------
# Configuration
# --------------------------------------------------

CHAT_MODEL = "nvidia/nemotron-3.5-super-vl:free"
EMBEDDING_MODEL = "nvidia/llama-nemotron-embed-vl-1b-v2:free"
PROMPT_VERSION = "v1"

EXACT_TTL_SECONDS = 3600
SEMANTIC_THRESHOLD = 0.85
TOP_K = 10

CACHE_DIR = Path("./semantic_cache")
CACHE_DIR.mkdir(parents=True, exist_ok=True)

INDEX_PATH = CACHE_DIR / "index.faiss"
METADATA_PATH = CACHE_DIR / "metadata.json"

# --------------------------------------------------
# OpenRouter clients
# --------------------------------------------------

api_key = os.getenv("OPENROUTER_API_KEY")

if not api_key:
    raise RuntimeError(
        "OPENROUTER_API_KEY is missing from your .env file."
    )

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=api_key,
    timeout=60.0,
)

# Your custom wrapper must support OpenRouter.
llm = models(
    model_name=CHAT_MODEL,
    temperature=0,
    provider="openrouter",
)

# --------------------------------------------------
# Redis exact-match cache
# --------------------------------------------------

redis_client = redis.Redis.from_url(
    os.getenv("REDIS_URL", "redis://localhost:6379/0"),
    decode_responses=True,
    socket_connect_timeout=2,
    socket_timeout=5,
)

lock = threading.RLock()


def normalize_query(query: str) -> str:
    """Normalize whitespace and case for exact matching."""
    return " ".join(query.strip().lower().split())


def exact_key(query: str, tenant_id: str) -> str:
    """Generate a tenant- and model-specific cache key."""
    raw = json.dumps(
        [
            tenant_id,
            CHAT_MODEL,
            PROMPT_VERSION,
            normalize_query(query),
        ],
        ensure_ascii=False,
    )

    digest = hashlib.sha256(raw.encode("utf-8")).hexdigest()
    return f"llm-cache:{digest}"


# --------------------------------------------------
# OpenRouter embeddings
# --------------------------------------------------

def embed_query(query: str) -> np.ndarray:
    """
    Generate a vector through OpenRouter.

    Returns a normalized float32 vector with shape (1, dimension).
    """
    response = client.embeddings.create(
        model=EMBEDDING_MODEL,
        input=query,
    )

    vector = np.asarray(
        response.data[0].embedding,
        dtype=np.float32,
    ).reshape(1, -1)

    if not np.isfinite(vector).all():
        raise ValueError("Embedding contains invalid numeric values.")

    norm = np.linalg.norm(vector)

    if norm == 0:
        raise ValueError("Embedding model returned a zero vector.")

    faiss.normalize_L2(vector)
    return vector


# --------------------------------------------------
# FAISS index and metadata
# --------------------------------------------------

metadata = []

if INDEX_PATH.exists() and METADATA_PATH.exists():
    semantic_index = faiss.read_index(str(INDEX_PATH))
    metadata = json.loads(
        METADATA_PATH.read_text(encoding="utf-8")
    )

    if semantic_index.ntotal != len(metadata):
        raise RuntimeError(
            "FAISS index and metadata sizes do not match. "
            "Restore a consistent cache backup or rebuild the cache."
        )

    # Prevent accidental use of vectors from another model.
    for item in metadata:
        if item.get("embedding_model") != EMBEDDING_MODEL:
            raise RuntimeError(
                "Existing cache uses a different embedding model. "
                "Back up and rebuild the semantic cache."
            )

    if metadata and semantic_index.d != len(
        metadata[0]["embedding"]
    ):
        raise RuntimeError("Embedding dimension mismatch.")

else:
    # Discover the embedding dimension using one API request.
    initial_vector = embed_query("dimension check")

    semantic_index = faiss.IndexFlatIP(
        initial_vector.shape[1]
    )


def persist_semantic_cache():
    """Persist index and metadata to local disk."""
    faiss.write_index(semantic_index, str(INDEX_PATH))

    METADATA_PATH.write_text(
        json.dumps(metadata, ensure_ascii=False),
        encoding="utf-8",
    )


# --------------------------------------------------
# LLM generation
# --------------------------------------------------

def generate_answer(query: str) -> str:
    """Generate an answer using your OpenRouter chat wrapper."""
    result = llm.invoke(query)
    content = result.content

    if isinstance(content, str):
        return content

    # Handle multimodal or structured content responses.
    return json.dumps(content, ensure_ascii=False, default=str)


# --------------------------------------------------
# Exact + semantic caching
# --------------------------------------------------

def cached_answer(
    query: str,
    tenant_id: str = "public",
    use_semantic: bool = True,
) -> dict:
    """
    Execution order:
      1. Redis exact match
      2. FAISS semantic match
      3. OpenRouter LLM call
      4. Save result to Redis and FAISS
    """
    if not query or not query.strip():
        raise ValueError("Query cannot be empty.")

    key = exact_key(query, tenant_id)

    # 1. Exact-match cache
    try:
        cached = redis_client.get(key)
    except redis.RedisError:
        cached = None

    if cached is not None:
        return {
            "answer": cached,
            "cache": "exact",
        }

    # Generate embedding only after an exact-cache miss.
    vector = embed_query(query)

    # 2. Semantic cache
    if use_semantic:
        with lock:
            total = semantic_index.ntotal

            if total:
                # Search all entries so tenant filtering cannot
                # accidentally miss a relevant lower-ranked entry.
                scores, ids = semantic_index.search(
                    vector, total
                )

                for score, item_id in zip(scores[0], ids[0]):
                    if item_id < 0:
                        continue

                    item = metadata[item_id]

                    if item.get("tenant_id") != tenant_id:
                        continue

                    if item.get("model") != CHAT_MODEL:
                        continue

                    if item.get("prompt_version") != PROMPT_VERSION:
                        continue

                    if (
                        float(score) >= SEMANTIC_THRESHOLD
                        and item.get("answer") is not None
                    ):
                        try:
                                redis_client.set(
                                key,
                                item["answer"],
                                ex=EXACT_TTL_SECONDS,
                                )
                        except redis.RedisError:
                                pass
                        
                        return {
                            "answer": item["answer"],
                            "cache": "semantic",
                            "similarity": float(score),
                        }

    # 3. Cache miss: call the LLM
    answer = generate_answer(query)

    # 4a. Save exact answer. Cache failure should not
    # prevent returning a successful model response.
    try:
        redis_client.set(
            key,
            answer,
            ex=EXACT_TTL_SECONDS,
        )
    except redis.RedisError:
        pass

    # 4b. Save semantic entry.
    with lock:
        # Copy the vector to avoid unintended mutation.
        semantic_index.add(vector.copy())

        metadata.append(
            {
                "query": query,
                "answer": answer,
                "tenant_id": tenant_id,
                "model": CHAT_MODEL,
                "prompt_version": PROMPT_VERSION,
                "embedding_model": EMBEDDING_MODEL,
                "embedding": vector[0].tolist(),
            }
        )

        persist_semantic_cache()

    return {
        "answer": answer,
        "cache": "miss",
    }


# --------------------------------------------------
# Interactive CLI
# --------------------------------------------------

# if __name__ == "__main__":
#     # Test Redis without making the application dependent
#     # on Redis being available.
#     try:
#         print("Redis connected:", redis_client.ping())
#     except redis.RedisError:
#         print("Redis unavailable; exact caching will be skipped.")

#     while True:
#         question = input(
#             "\nAsk a question (or type exit): "
#         ).strip()

#         if question.lower() == "exit":
#             break

#         try:
#             result = cached_answer(question)

#             print(f"\nCache source: {result['cache']}")

#             if "similarity" in result:
#                 print(
#                     f"Similarity: {result['similarity']:.3f}"
#                 )

#             print(f"Answer: {result['answer']}")

#         except Exception as exc:
#             print(f"Request failed: {exc}")
