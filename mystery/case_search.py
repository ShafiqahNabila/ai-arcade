import re
from pathlib import Path

CASE_FILES = Path(__file__).parent / "data" / "case_files"
TOP_K = 3
MIN_SCORE = 1
WORD = re.compile(r"[a-z0-9']+")
STOP_WORDS = {"the", "and", "was", "were", "what", "who", "when", "where", "why", "how", "did", "does", "for",
              "with", "that", "this", "from", "about", "his", "her", "him", "she", "they", "there", "any",
              "are", "you", "your", "have", "has", "had", "tell", "say", "says", "said", "files", "file"}


def words(text):
    return {word for word in WORD.findall(text.lower()) if len(word) > 2 and word not in STOP_WORDS}


def load_passages():
    passages = []
    for path in sorted(CASE_FILES.glob("*.md")):
        heading, lines = path.stem, []
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.startswith("#"):
                if lines:
                    passages.append({"source": f"{path.name} / {heading}", "text": " ".join(lines)})
                heading, lines = line.lstrip("#").strip(), []
            elif line.strip():
                lines.append(line.strip())
        if lines:
            passages.append({"source": f"{path.name} / {heading}", "text": " ".join(lines)})
    return passages


PASSAGES = load_passages()


def search(question):
    asked = words(question)
    scored = [(len(asked & words(p["source"] + " " + p["text"])), p) for p in PASSAGES]
    scored.sort(key=lambda pair: -pair[0])
    return [p for score, p in scored if score >= MIN_SCORE][:TOP_K]
