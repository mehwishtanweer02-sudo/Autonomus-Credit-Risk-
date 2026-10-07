import os
import json
from pathlib import Path
from typing import List, Dict, Optional

import faiss
import numpy as np
import  pymupdf

from dotenv import load_dotenv
from openai import OpenAI


load_dotenv()


# ============================================================
# CONFIGURATION
# ============================================================

INDEX_PATH = "data/faiss/policy.index"
METADATA_PATH = "data/faiss/policy_metadata.json"

EMBEDDING_MODEL = (
    "nvidia/llama-nemotron-embed-vl-1b-v2:free"
)


# ============================================================
# OPENROUTER CLIENT
# ============================================================

OPENROUTER_API_KEY = os.getenv(
    "OPENROUTER_API_KEY"
)

if not OPENROUTER_API_KEY:
    raise ValueError(
        "OPENROUTER_API_KEY is not configured "
        "in the environment."
    )


client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=OPENROUTER_API_KEY,
)


# ============================================================
# DIRECTORY SETUP
# ============================================================

Path(INDEX_PATH).parent.mkdir(
    parents=True,
    exist_ok=True
)


# ============================================================
# EMBEDDING
# ============================================================

def create_embeddings(
    texts: List[str],
) -> np.ndarray:

    """
    Generate embeddings using NVIDIA Nemotron
    through OpenRouter.

    Returns:
        numpy array with shape:
        (number_of_texts, embedding_dimension)
    """

    if not texts:
        return np.empty(
            (0, 0),
            dtype="float32"
        )

    response = client.embeddings.create(
        model=EMBEDDING_MODEL,
        input=texts,
    )

    # OpenRouter/OpenAI returns embedding
    # objects with an index.

    embeddings = [
        item.embedding
        for item in response.data
    ]

    embeddings = np.asarray(
        embeddings,
        dtype="float32"
    )

    # Normalize for cosine similarity
    faiss.normalize_L2(
        embeddings
    )

    return embeddings


# ============================================================
# LOAD FAISS INDEX
# ============================================================

def load_index():

    if not os.path.exists(
        INDEX_PATH
    ):
        return None

    return faiss.read_index(
        INDEX_PATH
    )


# ============================================================
# LOAD METADATA
# ============================================================

def load_metadata():

    if not os.path.exists(
        METADATA_PATH
    ):
        return {}

    with open(
        METADATA_PATH,
        "r",
        encoding="utf-8"
    ) as f:

        return json.load(f)


# ============================================================
# SAVE INDEX
# ============================================================

def save_index(index):

    faiss.write_index(
        index,
        INDEX_PATH
    )


# ============================================================
# SAVE METADATA
# ============================================================

def save_metadata(metadata):

    with open(
        METADATA_PATH,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            metadata,
            f,
            indent=2,
            ensure_ascii=False
        )


# ============================================================
# EXTRACT PDF TEXT
# ============================================================

def extract_pdf_text(
    file_path: str
) -> List[Dict]:

    """
    Extract text from every PDF page.

    Returns:

    [
        {
            "page_number": 1,
            "text": "..."
        },
        ...
    ]
    """

    if not os.path.exists(
        file_path
    ):
        raise FileNotFoundError(
            f"File not found: {file_path}"
        )

    document =  pymupdf.open(
        file_path
    )

    pages = []

    for page_number, page in enumerate(
        document
    ):

        text = page.get_text(
            "text"
        ).strip()

        if not text:
            continue

        pages.append(
            {
                "page_number":
                    page_number + 1,

                "text":
                    text
            }
        )

    document.close()

    return pages


# ============================================================
# CHUNK TEXT
# ============================================================

def chunk_text(
    text: str,
    chunk_size: int = 1000,
    overlap: int = 150
) -> List[str]:

    """
    Simple word-based chunking.

    chunk_size:
        Approximate number of words.

    overlap:
        Number of words repeated between chunks.
    """

    if not text:
        return []

    words = text.split()

    chunks = []

    start = 0

    while start < len(words):

        end = start + chunk_size

        chunk = " ".join(
            words[start:end]
        )

        if chunk.strip():

            chunks.append(
                chunk.strip()
            )

        start += (
            chunk_size - overlap
        )

    return chunks


# ============================================================
# LOAD DOCUMENT
# ============================================================

def load_document(
    file_path: str,
    document_id: str,
    document_type: str = "policy",
    application_id: Optional[str] = None,
    chunk_size: int = 1000,
    chunk_overlap: int = 150
):
    """
    Load a document into FAISS.

    Supported currently:
        PDF

    Pipeline:

        PDF
         ↓
        PyMuPDF
         ↓
        Pages
         ↓
        Chunks
         ↓
        Nemotron embeddings
         ↓
        FAISS
         ↓
        metadata.json
    """

    extension = Path(
        file_path
    ).suffix.lower()

    if extension != ".pdf":

        raise ValueError(
            "Currently only PDF documents "
            "are supported."
        )

    # --------------------------------------------------------
    # Extract pages
    # --------------------------------------------------------

    pages = extract_pdf_text(
        file_path
    )

    if not pages:

        raise ValueError(
            "No text could be extracted "
            "from the PDF."
        )

    # --------------------------------------------------------
    # Create chunks
    # --------------------------------------------------------

    chunks = []

    for page in pages:

        page_chunks = chunk_text(
            page["text"],
            chunk_size=chunk_size,
            overlap=chunk_overlap
        )

        for chunk_number, chunk in enumerate(
            page_chunks
        ):

            chunks.append(
                {
                    "document_id":
                        document_id,

                    "document_type":
                        document_type,

                    "application_id":
                        application_id,

                    "file_name":
                        os.path.basename(
                            file_path
                        ),

                    "page_number":
                        page["page_number"],

                    "chunk_number":
                        chunk_number,

                    "text":
                        chunk
                }
            )

    if not chunks:

        raise ValueError(
            "No text chunks were created."
        )

    # --------------------------------------------------------
    # Generate embeddings
    # --------------------------------------------------------

    texts = [
        item["text"]
        for item in chunks
    ]

    embeddings = create_embeddings(
        texts
    )

    # --------------------------------------------------------
    # Load existing index
    # --------------------------------------------------------

    index = load_index()

    metadata = load_metadata()

    # --------------------------------------------------------
    # Create FAISS index if necessary
    # --------------------------------------------------------

    if index is None:

        embedding_dimension = (
            embeddings.shape[1]
        )

        index = faiss.IndexFlatIP(
            embedding_dimension
        )

    # --------------------------------------------------------
    # Existing vector count
    # --------------------------------------------------------

    starting_id = index.ntotal

    # --------------------------------------------------------
    # Add vectors
    # --------------------------------------------------------

    index.add(
        embeddings
    )

    # --------------------------------------------------------
    # Store metadata
    # --------------------------------------------------------

    for i, chunk in enumerate(
        chunks
    ):

        vector_id = starting_id + i

        metadata[str(vector_id)] = {
            **chunk,
            "vector_id": vector_id
        }

    # --------------------------------------------------------
    # Save everything
    # --------------------------------------------------------

    save_index(
        index
    )

    save_metadata(
        metadata
    )

    return {
        "success": True,
        "document_id": document_id,
        "document_type": document_type,
        "application_id": application_id,
        "file_name": os.path.basename(
            file_path
        ),
        "pages_processed": len(
            pages
        ),
        "chunks_created": len(
            chunks
        ),
        "vectors_added": len(
            chunks
        ),
        "total_vectors": index.ntotal
    }


# ============================================================
# SEARCH POLICY
# ============================================================

def search_policy(
    query: str,
    top_k: int = 5
):

    """
    Search the policy FAISS index.

    Query
      ↓
    embedding
      ↓
   similarity search
      ↓
    Metadata
    """

    index = load_index()

    metadata = load_metadata()

    if index is None:

        return []

    # --------------------------------------------------------
    # Create query embedding
    # --------------------------------------------------------

    query_vector = create_embeddings(
        [query]
    )

    # --------------------------------------------------------
    # Search
    # --------------------------------------------------------

    scores, indices = index.search(
        query_vector,
        top_k
    )

    results = []

    for score, index_id in zip(
        scores[0],
        indices[0]
    ):

        if index_id == -1:
            continue

        metadata_item = metadata.get(
            str(index_id)
        )

        if metadata_item:

            results.append(
                {
                    "score":
                        float(score),

                    **metadata_item
                }
            )

    return results