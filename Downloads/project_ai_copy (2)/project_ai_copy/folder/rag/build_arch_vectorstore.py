import os
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document

# -------- PATHS --------
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KB_DIR = os.path.join(BASE_DIR, "knowledge_base")
OUT_DIR = os.path.join(BASE_DIR, "vectorstore_arch")


def build_arch_vectorstore():
    print("🚀 Starting vectorstore build...")
    docs = []

    # ---------- ARCHITECTURES ----------
    arch_dir = os.path.join(KB_DIR, "architecture")
    if not os.path.exists(arch_dir):
        raise FileNotFoundError(f"Architecture folder not found: {arch_dir}")

    print("📁 Reading architecture files...")
    for file in os.listdir(arch_dir):
        if not file.endswith(".txt"):
            continue

        path = os.path.join(arch_dir, file)
        name = file.replace(".txt", "").replace("_", " ").title()

        loader = TextLoader(path, encoding="utf-8")
        raw_docs = loader.load()

        for d in raw_docs:
            docs.append(
                Document(
                    page_content=d.page_content,
                    metadata={"type": "architecture", "name": name}
                )
            )
        # ---------- TECH STACKS ----------
    tech_dir = os.path.join(KB_DIR, "tech_stack")

    if not os.path.exists(tech_dir):
        raise FileNotFoundError(f"Tech stack folder not found: {tech_dir}")

    print("📁 Reading tech stack files...")
    for file in os.listdir(tech_dir):
        if not file.endswith(".txt"):
            continue

        path = os.path.join(tech_dir, file)
        name = file.replace(".txt", "").replace("_", " ").title()

        loader = TextLoader(path, encoding="utf-8")
        raw_docs = loader.load()

        for d in raw_docs:
            docs.append(
                Document(
                    page_content=d.page_content,
                    metadata={
                        "type": "tech_stack",
                        "name": name
                    }
                )
            )
        # ---------- RESOURCES ----------
    resources_dir = os.path.join(KB_DIR, "resources")
    if not os.path.exists(resources_dir):
        raise FileNotFoundError(f"Resources folder not found: {resources_dir}")

    print("📁 Reading resource files...")
    for file in os.listdir(resources_dir):
        if not file.endswith(".txt"):
            continue

        path = os.path.join(resources_dir, file)
        name = file.replace(".txt", "").replace("_", " ").title()

        loader = TextLoader(path, encoding="utf-8")
        raw_docs = loader.load()

        for d in raw_docs:
            docs.append(
                Document(
                    page_content=d.page_content,
                    metadata={
                        "type": "resources",
                        "name": name
                    }
                )
            )



    # ---------- SDLC MODELS ----------
    sdlc_dir = os.path.join(KB_DIR, "sdlc")
    if not os.path.exists(sdlc_dir):
        raise FileNotFoundError(f"SDLC folder not found: {sdlc_dir}")

    print("📁 Reading SDLC files...")
    for file in os.listdir(sdlc_dir):
        if not file.endswith(".txt"):
            continue

        path = os.path.join(sdlc_dir, file)
        name = file.replace(".txt", "").replace("_", " ").title()

        loader = TextLoader(path, encoding="utf-8")
        raw_docs = loader.load()

        for d in raw_docs:
            docs.append(
                Document(
                    page_content=d.page_content,
                    metadata={"type": "sdlc", "name": name}
                )
            )

    if not docs:
        raise ValueError("No documents loaded from knowledge base")

    # ---------- SPLITTING ----------
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )
    docs = splitter.split_documents(docs)

    # ---------- EMBEDDINGS ----------
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    # ---------- VECTORSTORE ----------
    vectorstore = FAISS.from_documents(docs, embeddings)
    os.makedirs(OUT_DIR, exist_ok=True)
    vectorstore.save_local(OUT_DIR)

    print("✅ Architecture + SDLC vectorstore built successfully!")


if __name__ == "__main__":
    build_arch_vectorstore()
