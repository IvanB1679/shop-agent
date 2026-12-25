import re
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

DOCUMENTS = {
    "courses.md": DATA_DIR / "courses.md",
    "rules.md": DATA_DIR / "rules.md",
}

STOP_WORDS = {
    "что", "как", "когда", "где", "кто",
    "и", "а", "но", "или", "в", "во",
    "на", "по", "с", "со", "к", "из",
    "для", "от", "до", "при", "это",
    "перед", "после", "у", "за",
    "нужно", "можно", "ли", "бы",
    "курс", "курсы", "курса"
}

def normalize_word(word: str):

    suffixes = (
        "иями", "ями", "ами", "ого", "ему", "ому",
        "ее", "ие", "ые", "ое", "ей", "ий", "ый",
        "ая", "яя", "ую", "юю", "ам", "ям", "ах",
        "ях", "ов", "ев", "ом", "ем", "ы", "и",
        "а", "я", "у", "ю", "е", "о"
    )

    for suffix in suffixes:
        if len(word) > len(suffix) + 3 and word.endswith(suffix):
            return word[:-len(suffix)]

    return word


def tokenize(text: str):
    words = re.findall(r"[а-яёa-z0-9]+", text.lower())

    return {
        normalize_word(word)
        for word in words
        if word not in STOP_WORDS and len(word) > 1
    }


def load_documents():

    chunks = []

    for filename, path in DOCUMENTS.items():
        if not path.exists():
            continue

        content = path.read_text(encoding="utf-8")

        paragraphs = [
            paragraph.strip()
            for paragraph in content.split("\n\n")
            if paragraph.strip()
        ]

        merged = []

        for paragraph in paragraphs:
            if paragraph.strip() in {
                "# Курсы магазина",
                "# Правила магазина онлайн-курсов"
            }:
                continue
            if "Цены и даты совпадают с базой" in paragraph:
                continue
            if paragraph.startswith("#") and merged:
                merged.append(paragraph)
            elif merged and merged[-1].startswith("#"):
                merged[-1] += "\n" + paragraph
            else:
                merged.append(paragraph)

        for paragraph in merged:
            chunks.append({
                "source": filename,
                "text": paragraph,
                "tokens": tokenize(paragraph)
            })

    return chunks


def search_knowledge(query: str, top_k: int = 10):

    query_tokens = tokenize(query)

    if not query_tokens:
        return []

    chunks = load_documents()
    results = []

    for chunk in chunks:
        common_words = query_tokens & chunk["tokens"]

        if not common_words:
            continue

        score = len(common_words) / len(query_tokens)

        # Совпадения с заголовком имеют дополнительный вес.
        title = chunk["text"].split("\n", 1)[0]
        title_tokens = tokenize(title)
        title_matches = query_tokens & title_tokens

        score += 0.5 * (
            len(title_matches) / len(query_tokens)
        )

        results.append({
            "source": chunk["source"],
            "text": chunk["text"],
            "score": round(score, 3)
        })

    results.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return results[:top_k]