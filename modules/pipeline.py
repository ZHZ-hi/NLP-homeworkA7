from modules.bio import generate_bio_tags
from modules.graph_builder import build_graph_data
from modules.ner import extract_entities
from modules.relation_extraction import extract_relations
from modules.utils import detect_language


def run_pipeline(text: str, ner_mode: str, enable_relations: bool) -> dict:
    language = detect_language(text)
    entities = extract_entities(text, mode=ner_mode)
    bio_tags = generate_bio_tags(text, entities, lang=language)
    relations = extract_relations(text, entities, mode="rule") if enable_relations else []
    graph_data = build_graph_data(entities, relations)
    return {
        "text": text,
        "language": language,
        "entities": entities,
        "bio_tags": bio_tags,
        "relations": relations,
        "graph_data": graph_data,
    }
