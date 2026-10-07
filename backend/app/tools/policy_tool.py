from langchain_core.tools import tool
from ..services.faiss_services import search_policy
from ..models.models import models


llm = models(model_name="stealth/space-bunny-alpha", temperature=0,provider="openrouter")

@tool
def retrieve_policy(
    query: str,
    top_k: int = 5
) -> list[dict]:
    """
    Retrieve relevant underwriting policy sections
    from the FAISS policy vector index.
    """
    print(f"⚙️ 🔨 🧰 🛠️\npolicy RAG tool called with query ",query,end="\n")
    
    # print(f"⚙️ Policy RAG tool called with query: {query}")

    # 1. Retrieve relevant documents
    documents = search_policy(
        query=query,
        top_k=top_k
    )

    if not documents:
        return "No relevant underwriting policy information was found."

    # 2. Build context from retrieved documents
    context_parts = []

    for i, doc in enumerate(documents, start=1):
        content = doc.get("content", doc.get("text", ""))
        metadata = doc.get("metadata", {})

        context_parts.append(
            f"""
    Policy Section {i}
    Metadata: {metadata}

    {content}
    """
            )

        context = "\n\n".join(context_parts)

        # 3. Ask the LLM to answer using only retrieved policy context
        prompt = f"""
    You are an underwriting policy assistant.

    Answer the user's question using ONLY the policy information
    provided in the context below.

    If the answer cannot be determined from the retrieved policy,
    say that the policy information provided is insufficient.

    Do not invent policy rules.

    User question:
    {query}

    Retrieved policy context:
    {context}
    """

        # 4. Generate grounded answer
    response = llm.invoke(prompt)
    print(response.content)
    return response.content
    # return search_policy(
    #     query=query,
    #     top_k=top_k
    # )