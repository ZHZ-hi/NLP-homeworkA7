import re
from typing import Dict, List


BioTag = Dict[str, str]


def tokenize_text(text: str, lang: str = "en") -> List[Dict[str, int | str]]:
    if lang == "zh":
        tokens: List[Dict[str, int | str]] = []
        for index, char in enumerate(text):
            if char.isspace():
                continue
            tokens.append({"token": char, "start": index, "end": index + 1})
        return tokens

    tokens = []
    for match in re.finditer(r"\w+|[^\w\s]", text, flags=re.UNICODE):
        tokens.append({"token": match.group(0), "start": match.start(), "end": match.end()})
    return tokens


def generate_bio_tags(text: str, entities: List[Dict[str, object]], lang: str = "en") -> List[BioTag]:
    tokens = tokenize_text(text, lang=lang)
    entity_spans = [
        {
            "start": int(entity["start"]),
            "end": int(entity["end"]),
            "type": str(entity["type"]),
        }
        for entity in entities
    ]

    tags: List[BioTag] = []
    for token in tokens:
        token_start = int(token["start"])
        token_end = int(token["end"])
        tag = "O"

        for entity in entity_spans:
            if token_start >= entity["start"] and token_end <= entity["end"]:
                prefix = "B" if token_start == entity["start"] else "I"
                entity_type = entity["type"]
                short_type = "PER" if entity_type == "PERSON" else entity_type
                tag = f"{prefix}-{short_type}"
                break

        tags.append({"token": str(token["token"]), "tag": tag})

    return tags
