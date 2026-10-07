from langchain_core.tools import tool
import pymupdf
import os

@tool
def extract_pdf_text(
    file_path: str
) -> dict:
    """
    Extract text from a PDF document.
    """
    print(f"⚙️ 🔨 🧰 🛠️\nDocument tool called with file path :{file_path}",end="\n")
    if os.path.exists(file_path):
        document = pymupdf.open(file_path)
    else:
        return {
            "page_count": 0,
            "pages":[]
        }

    pages = []

    for page_number, page in enumerate(document):

        text = page.get_text()

        pages.append({
            "page": page_number + 1,
            "text": text
        })
    # print("Pages: ",pages,end="\n")
    return {
        "page_count": len(document),
        "pages": pages
    }