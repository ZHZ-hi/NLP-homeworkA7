from html import escape
from typing import Dict, List


TYPE_COLORS = {
    "PERSON": {"bg": "#E5F0FF", "border": "#4C78A8", "text": "#1E4776"},
    "ORG": {"bg": "#FFE8C8", "border": "#F58518", "text": "#87440E"},
    "LOC": {"bg": "#E2F5E7", "border": "#54A24B", "text": "#28603A"},
    "DATE": {"bg": "#EEF0F5", "border": "#9D9DA1", "text": "#4B5563"},
    "EVENT": {"bg": "#FFE1E1", "border": "#E45756", "text": "#8F2E2E"},
}


def render_highlighted_text(text: str, entities: List[Dict[str, object]]) -> str:
    if not entities:
        return f"<div style='line-height: 1.8;'>{escape(text)}</div>"

    parts = []
    cursor = 0
    for entity in sorted(entities, key=lambda item: int(item["start"])):
        start = int(entity["start"])
        end = int(entity["end"])
        if start < cursor:
            continue

        parts.append(escape(text[cursor:start]))
        style = TYPE_COLORS.get(
            str(entity["type"]),
            {"bg": "#E5F3FF", "border": "#72B7B2", "text": "#275B61"},
        )
        label = escape(str(entity["text"]))
        entity_type = escape(str(entity["type"]))
        parts.append(
            "<span style='background: {bg}; border: 1px solid {border}; color: {text_color}; "
            "padding: 0.14rem 0.42rem; border-radius: 999px; margin: 0 0.12rem; "
            "display: inline-block; font-weight: 700; box-shadow: 0 6px 16px rgba(23,32,51,0.07);'>"
            "{label}<span style='font-size: 0.7rem; color: {text_color}; opacity: 0.75; "
            "margin-left: 0.38rem; letter-spacing: 0.04em;'>{entity_type}</span>"
            "</span>".format(
                bg=style["bg"],
                border=style["border"],
                text_color=style["text"],
                label=label,
                entity_type=entity_type,
            )
        )
        cursor = end

    parts.append(escape(text[cursor:]))
    return (
        "<div style='line-height: 2.2; font-size: 1.04rem; color: #172033; "
        "background: #fbfdff; border: 1px solid #e2e8f0; border-radius: 18px; "
        "padding: 1rem 1.1rem;'>"
        f"{''.join(parts)}</div>"
    )


def format_bio_output(bio_tags: List[Dict[str, str]]) -> str:
    lines = [f"{item['token']:<15} {item['tag']}" for item in bio_tags]
    return "\n".join(lines)
