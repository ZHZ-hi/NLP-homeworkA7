import json
from typing import Dict, List


TYPE_STYLES = {
    "PERSON": {"color": "#4C78A8", "size": 58},
    "ORG": {"color": "#F58518", "size": 64},
    "LOC": {"color": "#54A24B", "size": 52},
    "DATE": {"color": "#9D9DA1", "size": 46},
    "EVENT": {"color": "#E45756", "size": 54},
}


def build_graph_data(entities: List[Dict[str, object]], relations: List[Dict[str, str]]) -> Dict[str, List[Dict[str, object]]]:
    nodes = []
    for entity in entities:
        style = TYPE_STYLES.get(str(entity["type"]), {"color": "#72B7B2", "size": 50})
        nodes.append(
            {
                "id": str(entity["id"]),
                "name": str(entity["text"]),
                "category": str(entity["type"]),
                "symbolSize": style["size"],
                "value": str(entity["type"]),
            }
        )

    links = []
    for relation in relations:
        links.append(
            {
                "source": relation["subject_id"],
                "target": relation["object_id"],
                "value": relation["predicate"],
                "label": {"show": True, "formatter": relation["predicate"]},
            }
        )

    return {"nodes": nodes, "links": links}


def build_graph_option(graph_data: Dict[str, List[Dict[str, object]]]) -> Dict[str, object]:
    categories = sorted({str(node["category"]) for node in graph_data["nodes"]})
    category_options = []
    color_palette = []
    for category in categories:
        style = TYPE_STYLES.get(category, {"color": "#72B7B2", "size": 50})
        category_options.append({"name": category, "itemStyle": {"color": style["color"]}})
        color_palette.append(style["color"])

    return {
        "tooltip": {"trigger": "item"},
        "color": color_palette,
        "legend": [{"data": categories, "top": 8}],
        "series": [
            {
                "type": "graph",
                "layout": "force",
                "roam": True,
                "draggable": True,
                "symbol": "circle",
                "label": {"show": True, "position": "right"},
                "categories": category_options,
                "force": {"repulsion": 460, "edgeLength": 175, "gravity": 0.08},
                "edgeSymbol": ["none", "arrow"],
                "edgeSymbolSize": [4, 10],
                "lineStyle": {"width": 2, "curveness": 0.12, "opacity": 0.85},
                "emphasis": {"focus": "adjacency"},
                "data": graph_data["nodes"],
                "links": graph_data["links"],
            }
        ],
    }


def build_graph_html(graph_data: Dict[str, List[Dict[str, object]]]) -> str:
    option = build_graph_option(graph_data)
    option_json = json.dumps(option, ensure_ascii=False)
    return f"""
    <div id="kg-chart" style="width: 100%; height: 520px; border-radius: 14px; background: #ffffff;"></div>
    <script src="https://cdn.jsdelivr.net/npm/echarts@5/dist/echarts.min.js"></script>
    <script>
      const chartDom = document.getElementById('kg-chart');
      if (typeof echarts === 'undefined') {{
        chartDom.innerHTML = '<div style="padding: 24px; color: #b45309; font-family: sans-serif;">ECharts 加载失败，请检查网络或稍后重试。</div>';
      }} else {{
        const chart = echarts.init(chartDom);
        const option = {option_json};
        chart.setOption(option);
        window.addEventListener('resize', () => chart.resize());
      }}
    </script>
    """
