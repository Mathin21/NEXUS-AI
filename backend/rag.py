import os
import pickle

META_PATH = "vector_store/meta.pkl"

os.makedirs(
    "vector_store",
    exist_ok=True
)


def create_chunks(text):

    chunk_size = 800
    overlap = 100

    chunks = []

    start = 0

    while start < len(text):

        chunks.append(
            text[start:start + chunk_size]
        )

        start += chunk_size - overlap

    return chunks


def add_document(text, source):

    chunks = create_chunks(text)

    metadata = []

    if os.path.exists(META_PATH):

        with open(META_PATH, "rb") as f:
            old_meta = pickle.load(f)

    else:
        old_meta = []

    for chunk in chunks:

        metadata.append(
            {
                "source": source,
                "text": chunk
            }
        )

    old_meta.extend(metadata)

    with open(META_PATH, "wb") as f:
        pickle.dump(old_meta, f)

    return len(chunks)


def search(query):

    with open(META_PATH, "rb") as f:
        metadata = pickle.load(f)

    query_words = set(query.lower().split())

    scored = []

    for item in metadata:

        text_words = set(item["text"].lower().split())

        score = len(
            query_words.intersection(text_words)
        )

        if score > 0:
            scored.append((score, item))

    scored.sort(
        reverse=True,
        key=lambda x: x[0]
    )

    return [
        item
        for score, item in scored[:3]
    ]