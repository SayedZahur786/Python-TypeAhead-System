#!/usr/bin/env python3
"""Generate 100,000+ realistic search queries with Zipf-distributed counts."""

import csv
import itertools
import random
from pathlib import Path

CATEGORIES = {
    "phones": [
        "iphone", "samsung galaxy", "oneplus", "pixel", "xiaomi", "realme",
        "motorola", "nokia", "oppo", "vivo", "redmi", "poco",
    ],
    "laptops": [
        "macbook", "dell laptop", "hp laptop", "lenovo thinkpad", "asus rog",
        "acer aspire", "msi gaming laptop", "surface laptop",
    ],
    "programming": [
        "python tutorial", "javascript course", "react hooks", "java spring boot",
        "c++ programming", "golang tutorial", "rust lang", "typescript guide",
        "node.js express", "django rest framework", "flask api", "fastapi",
    ],
    "tutorials": [
        "how to learn", "step by step guide", "beginner tutorial", "crash course",
        "full course", "project tutorial", "hands on tutorial",
    ],
    "shopping": [
        "best deals", "discount offer", "online shopping", "flipkart sale",
        "amazon prime", "buy online", "price comparison", "coupon code",
    ],
    "travel": [
        "flight booking", "hotel reservation", "travel package", "goa trip",
        "manali vacation", "europe tour", "budget travel", "backpacking guide",
    ],
    "food": [
        "biryani recipe", "pizza near me", "vegan meals", "street food",
        "healthy breakfast", "dinner ideas", "restaurant review", "cooking tips",
    ],
    "movies": [
        "latest movies", "netflix series", "bollywood film", "hollywood blockbuster",
        "movie review", "imdb rating", "streaming platform", "web series",
    ],
    "books": [
        "best seller books", "fiction novel", "self help book", "programming book",
        "kindle ebook", "audiobook", "book review", "reading list",
    ],
    "jobs": [
        "software engineer jobs", "remote work", "internship", "resume tips",
        "interview preparation", "salary negotiation", "career change", "linkedin profile",
    ],
    "ai": [
        "chatgpt prompts", "machine learning", "deep learning", "neural network",
        "llm fine tuning", "ai tools", "generative ai", "computer vision",
    ],
    "technology": [
        "cloud computing", "cybersecurity", "blockchain", "iot devices",
        "5g network", "quantum computing", "devops pipeline", "kubernetes basics",
    ],
}

MODIFIERS = [
    "best", "cheap", "top", "free", "online", "near me", "2024", "2025", "2026",
    "under 50000", "under 30000", "review", "comparison", "vs", "alternative",
    "for beginners", "advanced", "interview questions", "certification",
    "download", "install", "setup", "guide", "tips", "tricks", "examples",
]

SUFFIXES = [
    "pro", "max", "plus", "ultra", "lite", "mini", "air", "se",
    "15", "14", "13", "s24", "s23", "m3", "m2", "gen 2", "gen 3",
    "charger", "case", "cover", "screen protector", "headphones",
]

NUMERIC_SUFFIXES = [str(i) for i in range(1, 200)]


def _all_bases() -> list[str]:
    bases: list[str] = []
    for terms in CATEGORIES.values():
        bases.extend(terms)
    return bases


def generate_queries(target: int = 100_000) -> list[tuple[str, int]]:
    """Generate unique queries with Zipf-distributed popularity counts."""
    queries: set[str] = set()
    bases = _all_bases()
    rng = random.Random(42)

    for base in bases:
        queries.add(base)

    for base in bases:
        for mod in MODIFIERS:
            queries.add(f"{mod} {base}")
            queries.add(f"{base} {mod}")

    for base in bases:
        for suffix in SUFFIXES:
            queries.add(f"{base} {suffix}")

    all_bases = list(bases)
    for b1, b2 in itertools.combinations(all_bases, 2):
        queries.add(f"{b1} {b2}")
        if len(queries) >= target:
            break

    idx = 0
    while len(queries) < target:
        b1 = bases[idx % len(bases)]
        b2 = MODIFIERS[idx % len(MODIFIERS)]
        b3 = SUFFIXES[idx % len(SUFFIXES)]
        num = NUMERIC_SUFFIXES[idx % len(NUMERIC_SUFFIXES)]
        variants = [
            f"{b1} {b2} {b3}",
            f"{b2} {b1} {num}",
            f"{b1} {num} {b2}",
            f"{b3} {b1} {num}",
            f"{b1} vs {bases[(idx + 7) % len(bases)]}",
        ]
        for v in variants:
            queries.add(v)
        idx += 1

    sorted_queries = sorted(queries)[:target]
    n = len(sorted_queries)
    zipf_counts = [int(1_000_000 / (i + 1) ** 0.8) + rng.randint(1, 50) for i in range(n)]

    return list(zip(sorted_queries, zipf_counts))


def write_csv(rows: list[tuple[str, int]], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["query", "count"])
        for query, count in rows:
            writer.writerow([query, count])


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    output = root / "data" / "search_queries.csv"
    target = 100_001

    print(f"Generating {target:,}+ queries...")
    rows = generate_queries(target)
    write_csv(rows, output)
    print(f"Wrote {len(rows):,} queries to {output}")


if __name__ == "__main__":
    main()
