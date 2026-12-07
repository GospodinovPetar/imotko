"""RAG върху описанията на обявите: търсене по смисъл, а не по точни думи."""

import math
import os

from openai import OpenAI

from imotko import store
from imotko.config import EMBEDDING_MODEL


def embed(texts: list[str]) -> list[list[float]]:
    """Превръща всеки текст във вектор. Близки по смисъл текстове дават близки вектори."""
    client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=os.environ["OPENROUTER_API_KEY"])
    response = client.embeddings.create(model=EMBEDDING_MODEL, input=texts, encoding_format="float")
    return [item.embedding for item in response.data]


def cosine(a: list[float], b: list[float]) -> float:
    """Колко си приличат два вектора: 1 е еднаква посока, 0 е нищо общо."""
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.hypot(*a) * math.hypot(*b))


def search(query: str, city: str, deal: str = "продажба", top: int = 5) -> list[dict]:
    """Обявите, чиито описания са най-близки по смисъл до въпроса."""
    rows = [row for row in store.load_embeddings(EMBEDDING_MODEL, deal) if city.lower() in row["location"].lower()]
    if not rows:
        return []

    query_vector = embed([query])[0]
    for row in rows:
        row["score"] = cosine(query_vector, row.pop("vector"))
    return rank(rows, top)


def rank(rows: list[dict], top: int) -> list[dict]:
    """Избира кои обяви да види моделът. Всяка има "score" от cosine, най-добрите са първи."""
    rows.sort(key=lambda row: row["score"], reverse=True)
    return rows[:top]


def index(listings: list[dict]) -> int:
    """Прави вектори на новите и променените описания и връща колко са записани."""
    known = store.embedded_texts(EMBEDDING_MODEL)
    new = []
    for listing in listings:
        text = listing.get("description")
        if text and known.get(listing["id"]) != text:
            new.append((listing["id"], text))
    if not new:
        return 0

    vectors = embed([text for _, text in new])
    store.save_embeddings(EMBEDDING_MODEL, [(listing_id, text, vector) for (listing_id, text), vector in zip(new, vectors)])
    return len(new)
