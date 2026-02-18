"""
Debate Memory — The Selective Librarian
Saves every debate as a .txt file and retrieves the most relevant past debates
to inject historical continuity into new debates.
"""

import os
import re
from datetime import datetime


# Debates folder lives next to app.py
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DEBATES_DIR = os.path.join(SCRIPT_DIR, "debates")


def _sanitize(text: str) -> str:
    """Make a string safe for filenames."""
    text = re.sub(r'[^\w\s-]', '', text)
    text = re.sub(r'\s+', '_', text.strip())
    return text[:40]  # cap length


def save_debate(
    char1: str,
    char2: str,
    topic: str,
    rounds: list[dict],
    verdict: dict | None = None,
) -> str:
    """Save a completed debate transcript to debates/ as a .txt file.

    Args:
        char1: Name of debater 1.
        char2: Name of debater 2.
        topic: The debate topic.
        rounds: List of dicts with keys 'speaker', 'label', 'text'.
        verdict: Optional dict with 'human_pick', 'ai_pick', 'ai_reasoning', 'result'.

    Returns:
        The absolute path of the saved file.
    """
    os.makedirs(DEBATES_DIR, exist_ok=True)

    date_str = datetime.now().strftime("%Y-%m-%d")
    filename = f"{date_str}_{_sanitize(char1)}_vs_{_sanitize(char2)}_{_sanitize(topic)}.txt"
    filepath = os.path.join(DEBATES_DIR, filename)

    lines = [
        f"DEBATE TRANSCRIPT",
        f"Date: {date_str}",
        f"Debaters: {char1} vs {char2}",
        f"Topic: {topic}",
        f"Rounds: {len(rounds)}",
        "=" * 60,
        "",
    ]

    for r in rounds:
        lines.append(f"--- {r['label']} ---")
        lines.append(r["text"])
        lines.append("")

    if verdict:
        lines.append("=" * 60)
        lines.append("VERDICT")
        lines.append(f"Human Vote: {verdict.get('human_pick', 'N/A')}")
        lines.append(f"AI Judge: {verdict.get('ai_pick', 'N/A')}")
        lines.append(f"Result: {verdict.get('result', 'N/A')}")
        lines.append("")
        lines.append(f"AI Reasoning: {verdict.get('ai_reasoning', '')}")
        lines.append("")

    with open(filepath, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    return filepath


def _score_relevance(filepath: str, char1: str, char2: str, topic: str) -> float:
    """Score how relevant a past debate file is to the current debate.

    Scoring:
        +5 per matching character name found in filename/content header
        +1 per overlapping keyword between topics (3+ char words)

    Returns:
        A numeric relevance score (higher = more relevant).
    """
    basename = os.path.basename(filepath).lower()

    # Read only the header (first 10 lines) for fast scoring
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            header = "".join(f.readline() for _ in range(10)).lower()
    except Exception:
        return 0.0

    searchable = basename + " " + header
    score = 0.0

    # Character matches — high weight
    for name in (char1, char2):
        name_lower = name.lower()
        # Check full name or parts of it
        if name_lower in searchable:
            score += 5.0
        else:
            for part in name_lower.split():
                if len(part) > 2 and part in searchable:
                    score += 2.0

    # Topic keyword overlap — lower weight
    topic_words = {w.lower() for w in re.findall(r'\w+', topic) if len(w) >= 3}
    header_words = {w.lower() for w in re.findall(r'\w+', searchable)}
    overlap = topic_words & header_words
    score += len(overlap) * 1.0

    return score


def find_relevant_debates(
    char1: str, char2: str, topic: str, top_n: int = 3
) -> list[dict]:
    """Find the most relevant past debates for context injection.

    Args:
        char1: Name of debater 1.
        char2: Name of debater 2.
        topic: Current debate topic.
        top_n: How many past debates to return.

    Returns:
        List of dicts with 'filename' and 'content' keys, sorted by relevance.
    """
    if not os.path.isdir(DEBATES_DIR):
        return []

    scored = []
    for fname in os.listdir(DEBATES_DIR):
        if not fname.endswith(".txt"):
            continue
        fpath = os.path.join(DEBATES_DIR, fname)
        score = _score_relevance(fpath, char1, char2, topic)
        if score > 0:
            scored.append((score, fpath, fname))

    # Sort by score descending, take top N
    scored.sort(key=lambda x: x[0], reverse=True)
    results = []
    for score, fpath, fname in scored[:top_n]:
        try:
            with open(fpath, "r", encoding="utf-8") as f:
                content = f.read()
            results.append({"filename": fname, "content": content, "score": score})
        except Exception:
            continue

    return results


def build_history_context(char1: str, char2: str, topic: str) -> str:
    """Build a prompt-injectable block of historical debate context.

    Returns:
        A formatted string to inject into the system prompt, or empty string
        if no relevant past debates are found.
    """
    relevant = find_relevant_debates(char1, char2, topic)
    if not relevant:
        return ""

    parts = [
        "\n\nHISTORICAL CONTINUITY (relevant past debates for context — "
        "you may reference or counter arguments from these previous encounters):\n"
    ]

    for i, debate in enumerate(relevant, 1):
        # Truncate long transcripts to keep prompt manageable
        content = debate["content"]
        if len(content) > 1500:
            content = content[:1500] + "\n[...transcript truncated...]"
        parts.append(f"\n--- Past Debate #{i}: {debate['filename']} ---")
        parts.append(content)

    parts.append("\n--- End of Historical Context ---\n")
    return "\n".join(parts)
