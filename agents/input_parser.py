import re


EVENT_KEYWORDS = {
    "wedding": ["wedding", "marriage", "sangeet", "mehendi", "reception"],
    "corporate": ["corporate", "conference", "seminar", "product launch", "offsite", "retreat"],
    "birthday": ["birthday", "bday", "party"],
    "anniversary": ["anniversary"],
}

KNOWN_CITIES = ["Bangalore", "Mumbai", "Delhi", "Hyderabad", "Chennai", "Pune"]


def parse_event_description(description: str | None) -> dict:
    text = (description or "").strip()
    return {
        "event_type": infer_event_type(text),
        "city": infer_city(text),
        "budget": infer_budget(text),
    }


def infer_event_type(text: str) -> str | None:
    normalized = text.lower()
    for event_type, keywords in EVENT_KEYWORDS.items():
        if any(keyword in normalized for keyword in keywords):
            return event_type.title()
    return None


def infer_city(text: str) -> str | None:
    normalized = text.lower()
    for city in KNOWN_CITIES:
        if city.lower() in normalized:
            return city
    return None


def infer_budget(text: str) -> float | None:
    normalized = text.lower().replace(",", "")
    pattern = re.compile(r"(?:rs\.?|inr|\u20b9)?\s*([0-9]+(?:\.[0-9]+)?)\s*(crore|cr|lakh|lac|l|k)?")
    matches = pattern.findall(normalized)
    candidates: list[float] = []

    for number, suffix in matches:
        value = float(number)
        if suffix in {"crore", "cr"}:
            candidates.append(value * 10000000)
        elif suffix in {"lakh", "lac", "l"}:
            candidates.append(value * 100000)
        elif suffix == "k":
            candidates.append(value * 1000)
        elif value >= 1000:
            candidates.append(value)

    return max(candidates) if candidates else None
