# services/faiss_services.py

import os
import tempfile
from pathlib import Path
from typing import Optional

from .faiss_services import load_document, search_policy


def ingest_policy_document(
    filename: str,
    content: bytes,
    document_id: str,
    document_type: str = "policy",
):
    """
    Save uploaded PDF temporarily and ingest it
    using the existing FAISS pipeline.
    """

    if Path(filename).suffix.lower() != ".pdf":
        raise ValueError("Only PDF documents are supported.")

    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            suffix=".pdf",
            delete=False,
        ) as temp_file:
            temp_file.write(content)
            temp_path = temp_file.name

        result = load_document(
            file_path=temp_path,
            document_id=document_id,
            document_type=document_type,
        )

        return result

    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)


def search_policy_documents(
    query: str,
    top_k: int = 5,
):
    """
    Search existing FAISS policy index.
    """

    return search_policy(
        query=query,
        top_k=top_k,
    )