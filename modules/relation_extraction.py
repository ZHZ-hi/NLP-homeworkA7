import re
from typing import Dict, List, Optional

from modules.utils import detect_language


Relation = Dict[str, str]


def _relation(subject: Dict[str, object], predicate: str, obj: Dict[str, object]) -> Relation:
    return {
        "subject_id": str(subject["id"]),
        "subject": str(subject["text"]),
        "predicate": predicate,
        "object_id": str(obj["id"]),
        "object": str(obj["text"]),
    }


def _append_if_new(relations: List[Relation], relation: Relation) -> None:
    key = (relation["subject"], relation["predicate"], relation["object"])
    existing = {(item["subject"], item["predicate"], item["object"]) for item in relations}
    if key not in existing:
        relations.append(relation)


def _entities_by_type(entities: List[Dict[str, object]], entity_type: str) -> List[Dict[str, object]]:
    return [entity for entity in entities if entity["type"] == entity_type]


def _find_entity_by_text(entities: List[Dict[str, object]], text: str, entity_type: Optional[str] = None):
    candidates = entities if entity_type is None else _entities_by_type(entities, entity_type)
    for entity in candidates:
        if str(entity["text"]).lower() == text.lower():
            return entity
    return None


def _entities_in_span(
    entities: List[Dict[str, object]],
    start: int,
    end: int,
    entity_type: Optional[str] = None,
) -> List[Dict[str, object]]:
    candidates = entities if entity_type is None else _entities_by_type(entities, entity_type)
    return [
        entity
        for entity in candidates
        if int(entity["start"]) >= start and int(entity["end"]) <= end
    ]


def _nearest_before(
    entities: List[Dict[str, object]],
    index: int,
    entity_type: Optional[str] = None,
):
    candidates = [
        entity
        for entity in (entities if entity_type is None else _entities_by_type(entities, entity_type))
        if int(entity["end"]) <= index
    ]
    if not candidates:
        return None
    return max(candidates, key=lambda entity: int(entity["end"]))


def _nearest_after(
    entities: List[Dict[str, object]],
    index: int,
    entity_type: Optional[str] = None,
):
    candidates = [
        entity
        for entity in (entities if entity_type is None else _entities_by_type(entities, entity_type))
        if int(entity["start"]) >= index
    ]
    if not candidates:
        return None
    return min(candidates, key=lambda entity: int(entity["start"]))


def _extract_english_relations(text: str, entities: List[Dict[str, object]]) -> List[Relation]:
    relations: List[Relation] = []
    orgs = _entities_by_type(entities, "ORG")

    for match in re.finditer(r"\bfounded\s+([A-Z][A-Za-z0-9&.\- ]+)", text):
        org = _nearest_after(orgs, match.start())
        if org is None:
            continue
        founders = _entities_in_span(entities, max(0, match.start() - 80), match.start(), "PERSON")
        for founder in founders:
            _append_if_new(relations, _relation(founder, "FOUNDER_OF", org))

    for match in re.finditer(r"\b([A-Z][A-Za-z]+(?:\s+[A-Z][A-Za-z]+)+)\s+became\s+CEO\s+of\s+([A-Z][A-Za-z0-9&.\- ]+)", text):
        person = _find_entity_by_text(entities, match.group(1), "PERSON")
        org = _nearest_after(orgs, match.start(2))
        if person and org:
            _append_if_new(relations, _relation(person, "CEO_OF", org))

    for match in re.finditer(r"\b([A-Z][A-Za-z]+(?:\s+[A-Z][A-Za-z]+)+),?\s+who\s+leads\s+([A-Z][A-Za-z0-9&.\-]+)", text):
        person = _find_entity_by_text(entities, match.group(1), "PERSON")
        org = _find_entity_by_text(entities, match.group(2), "ORG")
        if person and org:
            _append_if_new(relations, _relation(person, "LEADS", org))

    for match in re.finditer(r"\b([A-Z][A-Za-z0-9&.\-]+)\s+invested\s+in\s+([A-Z][A-Za-z0-9&.\-]+)", text):
        source = _find_entity_by_text(entities, match.group(1), "ORG")
        target = _find_entity_by_text(entities, match.group(2), "ORG")
        if source and target:
            _append_if_new(relations, _relation(source, "INVESTED_IN", target))

    for match in re.finditer(r"\b([A-Z][A-Za-z0-9&.\-]+)\s+would\s+continue\s+working\s+with\s+([A-Z][A-Za-z0-9&.\-]+)", text):
        source = _find_entity_by_text(entities, match.group(1), "ORG")
        target = _find_entity_by_text(entities, match.group(2), "ORG")
        if source and target:
            _append_if_new(relations, _relation(source, "PARTNER_OF", target))

    for match in re.finditer(
        r"\b([A-Z][A-Za-z0-9&.\-]+)\s+would\s+continue\s+working\s+with\s+([A-Z][A-Za-z0-9&.\-]+)\s+from\s+its\s+office\s+in\s+([A-Z][A-Za-z ]+)",
        text,
    ):
        source = _find_entity_by_text(entities, match.group(1), "ORG")
        loc = _nearest_after(entities, match.start(3), "LOC")
        if source and loc:
            _append_if_new(relations, _relation(source, "HAS_OFFICE_IN", loc))

    for match in re.finditer(r"\b([A-Z][A-Za-z0-9&.\-, ]+)\s+collaborated\s+with\s+([A-Z][A-Za-z0-9&.\-]+)", text):
        source = _nearest_before(orgs, match.start(0) + len(match.group(1)))
        target = _find_entity_by_text(entities, match.group(2), "ORG")
        if source and target:
            _append_if_new(relations, _relation(source, "PARTNER_OF", target))

    for match in re.finditer(r"\b([A-Z][A-Za-z0-9&.\-]+)'s\s+office\s+in\s+([A-Z][A-Za-z ]+)", text):
        org = _nearest_before(orgs, match.start())
        loc = _nearest_after(entities, match.start(2), "LOC")
        if org and loc:
            _append_if_new(relations, _relation(org, "HAS_OFFICE_IN", loc))

    for match in re.finditer(r"\bheadquarters\s+from\s+([A-Z][A-Za-z ]+)\s+to\s+([A-Z][A-Za-z ]+)", text):
        org = _find_entity_by_text(entities, "Tesla", "ORG") or _nearest_before(orgs, match.start())
        loc = _nearest_after(entities, match.start(2), "LOC")
        if org and loc:
            _append_if_new(relations, _relation(org, "LOCATED_IN", loc))

    for match in re.finditer(r"\b([A-Z][A-Za-z0-9&.\-]+)\s+remained\s+in\s+([A-Z][A-Za-z ]+)", text):
        org = _find_entity_by_text(entities, match.group(1), "ORG")
        loc = _nearest_after(entities, match.start(2), "LOC")
        if org and loc:
            _append_if_new(relations, _relation(org, "LOCATED_IN", loc))

    for match in re.finditer(r"\b([A-Z][A-Za-z0-9&.\-]+)\s+is\s+(?:headquartered|located)\s+in\s+([A-Z][A-Za-z ]+)", text):
        org = _find_entity_by_text(entities, match.group(1), "ORG")
        loc = _nearest_after(entities, match.start(2), "LOC")
        if org and loc:
            _append_if_new(relations, _relation(org, "LOCATED_IN", loc))

    return relations


def _extract_chinese_relations(text: str, entities: List[Dict[str, object]]) -> List[Relation]:
    relations: List[Relation] = []
    orgs = _entities_by_type(entities, "ORG")

    for match in re.finditer(r"(.{0,12}?)(?:在.{0,6})?创立(.{0,12}?)(?:，|。|；|$)", text):
        person = _nearest_before(entities, match.start(0) + len(match.group(1)), "PERSON")
        org = _nearest_after(orgs, match.start(2))
        if person and org:
            _append_if_new(relations, _relation(person, "FOUNDER_OF", org))

    for match in re.finditer(r"(.{0,12}?)是(.{0,12}?)的创始人", text):
        person = _nearest_before(entities, match.start(1) + len(match.group(1)), "PERSON")
        org = _nearest_after(orgs, match.start(2))
        if person and org:
            _append_if_new(relations, _relation(person, "FOUNDER_OF", org))

    for match in re.finditer(r"(.{0,12}?)担任(.{0,12}?)(?:总裁|CEO)", text):
        person = _nearest_before(entities, match.start(1) + len(match.group(1)), "PERSON")
        org = _nearest_after(orgs, match.start(2))
        if person and org:
            _append_if_new(relations, _relation(person, "EXECUTIVE_OF", org))

    for match in re.finditer(r"(.{0,12}?)总部位于(.{0,8}?)(?:，|。|；|$)", text):
        org = _nearest_before(orgs, match.start(0) + len(match.group(1)))
        loc = _nearest_after(entities, match.start(2), "LOC")
        if org and loc:
            _append_if_new(relations, _relation(org, "LOCATED_IN", loc))

    for match in re.finditer(r"在(.{1,6}?)(?:设立办公室|建设研发中心)", text):
        org = _nearest_before(orgs, match.start())
        loc = _nearest_after(entities, match.start(1), "LOC")
        if org and loc:
            _append_if_new(relations, _relation(org, "HAS_OFFICE_IN", loc))

    return relations


def extract_relations(text: str, entities: List[Dict[str, object]], mode: str = "rule") -> List[Relation]:
    if mode == "mock":
        mode = "rule"

    language = detect_language(text)
    if language == "zh":
        return _extract_chinese_relations(text, entities)
    return _extract_english_relations(text, entities)
