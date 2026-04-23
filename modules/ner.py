import re
from typing import Dict, List, Optional

from modules.utils import detect_language

try:
    import spacy
except ImportError:  # pragma: no cover
    spacy = None


Entity = Dict[str, object]


ENGLISH_ENTITY_PATTERNS = [
    (
        "PERSON",
        [
            "Steve Jobs",
            "Steve Wozniak",
            "Tim Cook",
            "Elon Musk",
            "Sam Altman",
            "Satya Nadella",
            "Bill Gates",
            "Sundar Pichai",
            "Jensen Huang",
        ],
    ),
    (
        "ORG",
        [
            "Apple",
            "Tesla",
            "Microsoft",
            "Google",
            "OpenAI",
            "SpaceX",
            "NVIDIA",
            "University of California, Los Angeles",
        ],
    ),
    (
        "LOC",
        [
            "California",
            "Cupertino",
            "Austin",
            "Los Angeles",
            "Seattle",
            "San Francisco",
            "Hawthorne",
            "China",
        ],
    ),
]

CHINESE_ENTITY_PATTERNS = [
    ("PERSON", ["马云", "雷军", "任正非", "马化腾", "张一鸣", "刘炽平"]),
    ("ORG", ["阿里巴巴集团", "阿里巴巴", "小米公司", "小米", "腾讯", "华为", "字节跳动"]),
    ("LOC", ["深圳", "杭州", "北京", "上海", "武汉"]),
]

SPACY_LABEL_MAP = {
    "PERSON": "PERSON",
    "ORG": "ORG",
    "GPE": "LOC",
    "LOC": "LOC",
    "FAC": "LOC",
    "DATE": "DATE",
    "EVENT": "EVENT",
}

IGNORED_SPACY_ENTITY_TEXTS = {"AI"}

_SPACY_NLP = None


def _get_spacy_model():
    global _SPACY_NLP
    if _SPACY_NLP is not None:
        return _SPACY_NLP
    if spacy is None:
        return None
    try:
        _SPACY_NLP = spacy.load("en_core_web_sm")
    except OSError:
        return None
    return _SPACY_NLP


def _find_pattern_entities(text: str, entity_type: str, phrases: List[str]) -> List[Entity]:
    entities: List[Entity] = []
    for phrase in sorted(phrases, key=len, reverse=True):
        for match in re.finditer(re.escape(phrase), text):
            entities.append(
                {
                    "text": match.group(0),
                    "type": entity_type,
                    "start": match.start(),
                    "end": match.end(),
                }
            )
    return entities


def _find_capitalized_name_entities(text: str) -> List[Entity]:
    entities: List[Entity] = []
    pattern = re.compile(r"\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)\b")
    for match in pattern.finditer(text):
        entities.append(
            {
                "text": match.group(1),
                "type": "PERSON",
                "start": match.start(1),
                "end": match.end(1),
            }
        )
    return entities


def _extract_english_entities_with_spacy(text: str) -> List[Entity]:
    nlp = _get_spacy_model()
    if nlp is None:
        return []

    doc = nlp(text)
    entities: List[Entity] = []
    for ent in doc.ents:
        mapped_type: Optional[str] = SPACY_LABEL_MAP.get(ent.label_)
        if mapped_type is None:
            continue
        if ent.text in IGNORED_SPACY_ENTITY_TEXTS:
            continue
        entities.append(
            {
                "text": ent.text,
                "type": mapped_type,
                "start": ent.start_char,
                "end": ent.end_char,
            }
        )
    return entities


def _apply_phrase_overrides(text: str, entities: List[Entity], patterns: List[tuple[str, List[str]]]) -> List[Entity]:
    overridden = list(entities)
    for entity_type, phrases in patterns:
        for phrase_entity in _find_pattern_entities(text, entity_type, phrases):
            overridden = [
                entity
                for entity in overridden
                if not (
                    int(entity["start"]) == int(phrase_entity["start"])
                    and int(entity["end"]) == int(phrase_entity["end"])
                )
            ]
            overridden.append(phrase_entity)
    return overridden


def _deduplicate_entities(entities: List[Entity]) -> List[Entity]:
    sorted_entities = sorted(
        entities,
        key=lambda item: (int(item["start"]), -(int(item["end"]) - int(item["start"]))),
    )
    filtered: List[Entity] = []
    for entity in sorted_entities:
        if any(
            int(entity["start"]) >= int(existing["start"])
            and int(entity["end"]) <= int(existing["end"])
            for existing in filtered
        ):
            continue
        filtered.append(entity)

    result: List[Entity] = []
    for index, entity in enumerate(filtered, start=1):
        result.append({**entity, "id": f"e{index}"})
    return result


def extract_entities(text: str, mode: str = "rule") -> List[Entity]:
    language = detect_language(text)
    entities: List[Entity] = []

    if language == "en" and mode == "model":
        entities.extend(_extract_english_entities_with_spacy(text))
        entities = _apply_phrase_overrides(text, entities, ENGLISH_ENTITY_PATTERNS)
        if not entities:
            for entity_type, phrases in ENGLISH_ENTITY_PATTERNS:
                entities.extend(_find_pattern_entities(text, entity_type, phrases))
            entities.extend(_find_capitalized_name_entities(text))
    else:
        patterns = CHINESE_ENTITY_PATTERNS if language == "zh" else ENGLISH_ENTITY_PATTERNS
        for entity_type, phrases in patterns:
            entities.extend(_find_pattern_entities(text, entity_type, phrases))

    if language == "en" and mode == "rule":
        entities.extend(_find_capitalized_name_entities(text))

    date_pattern = re.compile(r"\b(?:19|20)\d{2}\b")
    for match in date_pattern.finditer(text):
        entities.append(
            {
                "text": match.group(0),
                "type": "DATE",
                "start": match.start(),
                "end": match.end(),
            }
        )

    return _deduplicate_entities(entities)


def english_model_available() -> bool:
    return _get_spacy_model() is not None
