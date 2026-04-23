from __future__ import annotations

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from modules.graph_builder import build_graph_html
from modules.ner import english_model_available
from modules.pipeline import run_pipeline
from modules.renderers import format_bio_output, render_highlighted_text
from modules.utils import load_json


st.set_page_config(
    page_title="信息抽取交互式演示系统",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Noto+Serif+SC:wght@500;700;900&family=Source+Sans+3:wght@400;600;700&display=swap');

    :root {
        --ink: #172033;
        --muted: #64748b;
        --line: #d7dfeb;
        --paper: #ffffff;
        --wash: #f5f8fc;
        --blue: #315f9e;
        --green: #3f8f68;
        --orange: #c96d1f;
        --rose: #be4b5f;
    }

    .stApp {
        background:
            radial-gradient(circle at 14% 7%, rgba(76,120,168,0.20), transparent 30%),
            radial-gradient(circle at 86% 4%, rgba(245,133,24,0.17), transparent 32%),
            linear-gradient(180deg, #fbfcff 0%, #eef3f8 100%);
        color: var(--ink);
    }

    .block-container {
        max-width: 1320px;
        padding-top: 1.6rem;
        padding-bottom: 3rem;
    }

    h1, h2, h3 {
        font-family: "Noto Serif SC", serif;
        letter-spacing: -0.02em;
    }

    .hero {
        border: 1px solid rgba(23,32,51,0.08);
        border-radius: 28px;
        padding: 2rem 2.2rem;
        background:
            linear-gradient(135deg, rgba(255,255,255,0.95), rgba(242,247,252,0.88)),
            repeating-linear-gradient(135deg, rgba(49,95,158,0.06) 0 1px, transparent 1px 16px);
        box-shadow: 0 22px 60px rgba(38, 58, 92, 0.12);
        margin-bottom: 1.1rem;
    }

    .eyebrow {
        display: inline-flex;
        gap: 0.45rem;
        align-items: center;
        padding: 0.28rem 0.72rem;
        border: 1px solid rgba(49,95,158,0.18);
        border-radius: 999px;
        color: #315f9e;
        background: rgba(49,95,158,0.08);
        font-size: 0.86rem;
        font-weight: 700;
        margin-bottom: 0.8rem;
    }

    .hero-title {
        font-family: "Noto Serif SC", serif;
        font-size: clamp(2rem, 4vw, 4.1rem);
        line-height: 1.05;
        font-weight: 900;
        color: #152033;
        margin: 0 0 0.65rem 0;
    }

    .hero-desc {
        max-width: 820px;
        color: #475569;
        font-size: 1.05rem;
        line-height: 1.75;
        margin-bottom: 1.1rem;
    }

    .flow-row {
        display: flex;
        flex-wrap: wrap;
        gap: 0.5rem;
    }

    .flow-pill {
        border-radius: 999px;
        padding: 0.45rem 0.78rem;
        background: #172033;
        color: white;
        font-size: 0.88rem;
        font-weight: 700;
        box-shadow: 0 8px 22px rgba(23,32,51,0.14);
    }

    .module-card {
        border: 1px solid rgba(23,32,51,0.09);
        border-radius: 22px;
        padding: 1.05rem 1.1rem;
        background: rgba(255,255,255,0.86);
        box-shadow: 0 14px 38px rgba(38,58,92,0.08);
        min-height: 150px;
        position: relative;
        overflow: hidden;
    }

    .module-card:before {
        content: "";
        position: absolute;
        inset: 0 auto 0 0;
        width: 5px;
        background: var(--accent);
    }

    .module-index {
        color: var(--accent);
        font-weight: 800;
        font-size: 0.82rem;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        margin-bottom: 0.55rem;
    }

    .module-title {
        color: #172033;
        font-weight: 800;
        font-size: 1.08rem;
        margin-bottom: 0.35rem;
    }

    .module-desc {
        color: #64748b;
        font-size: 0.93rem;
        line-height: 1.65;
    }

    .section-card {
        border: 1px solid rgba(23,32,51,0.10);
        border-radius: 24px;
        background: rgba(255,255,255,0.92);
        box-shadow: 0 18px 48px rgba(38,58,92,0.08);
        padding: 1.2rem 1.25rem;
        margin: 1rem 0;
    }

    .section-heading {
        display: flex;
        align-items: center;
        gap: 0.65rem;
        font-family: "Noto Serif SC", serif;
        color: #172033;
        font-size: 1.32rem;
        font-weight: 800;
        margin-bottom: 0.65rem;
    }

    .step-badge {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 2.1rem;
        height: 2.1rem;
        border-radius: 0.8rem;
        background: #172033;
        color: white;
        font-family: "Source Sans 3", sans-serif;
        font-weight: 800;
    }

    .panel-note {
        border: 1px solid rgba(49,95,158,0.13);
        border-left: 5px solid var(--blue);
        padding: 0.78rem 0.95rem;
        background: #f7faff;
        color: #475569;
        border-radius: 0.75rem;
        line-height: 1.65;
        margin: 0.5rem 0 1rem 0;
    }

    .input-panel {
        border: 1px solid rgba(23,32,51,0.10);
        border-radius: 24px;
        background: rgba(255,255,255,0.9);
        box-shadow: 0 18px 48px rgba(38,58,92,0.08);
        padding: 1.1rem 1.15rem;
    }

    .status-strip {
        border-radius: 18px;
        padding: 0.82rem 1rem;
        background: #172033;
        color: #e8eef8;
        font-size: 0.95rem;
        line-height: 1.6;
        margin: 0.7rem 0 1rem 0;
    }

    div[data-testid="stMetric"] {
        background: rgba(255,255,255,0.92);
        border: 1px solid rgba(23,32,51,0.08);
        border-radius: 20px;
        padding: 0.85rem 1rem;
        box-shadow: 0 12px 30px rgba(38,58,92,0.08);
    }

    .stButton > button {
        border-radius: 14px;
        font-weight: 800;
        border: 1px solid rgba(23,32,51,0.10);
    }

    textarea {
        border-radius: 18px !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def section_header(index: int, title: str) -> None:
    st.markdown(
        f"""
        <div class="section-heading">
            <span class="step-badge">{index}</span>
            <span>{title}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def note(text: str) -> None:
    st.markdown(f'<div class="panel-note">{text}</div>', unsafe_allow_html=True)


examples = load_json("example_texts.json")

if "selected_text" not in st.session_state:
    st.session_state.selected_text = examples[0]["text"]

st.markdown(
    """
    <div class="hero">
        <div class="eyebrow">NLP Homework A7 · Information Extraction</div>
        <div class="hero-title">信息抽取交互式教学演示系统</div>
        <div class="hero-desc">
            将非结构化文本一步步转化为实体、BIO 序列、关系三元组和知识图谱。
            页面按实验链路组织，适合课堂演示、实验报告截图和后续 Streamlit 部署。
        </div>
        <div class="flow-row">
            <span class="flow-pill">Text Input</span>
            <span class="flow-pill">NER</span>
            <span class="flow-pill">BIO Tags</span>
            <span class="flow-pill">Relation Extraction</span>
            <span class="flow-pill">Knowledge Graph</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

overview_items = [
    ("01", "命名实体识别", "识别人名、机构名、地点名等实体，并在原文中以颜色高亮。", "#315f9e"),
    ("02", "BIO 标注", "切换到底层序列视图，观察 B / I / O 如何表达实体边界。", "#3f8f68"),
    ("03", "关系抽取", "将实体连接为 Subject-Predicate-Object 三元组。", "#c96d1f"),
    ("04", "知识图谱", "把实体映射为节点、关系映射为边，形成可交互网络。", "#be4b5f"),
]

overview_cols = st.columns(4)
for col, (idx, title, desc, color) in zip(overview_cols, overview_items):
    with col:
        st.markdown(
            f"""
            <div class="module-card" style="--accent: {color};">
                <div class="module-index">Module {idx}</div>
                <div class="module-title">{title}</div>
                <div class="module-desc">{desc}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

spacy_ready = english_model_available()
if spacy_ready:
    st.markdown(
        '<div class="status-strip">英文 NER 模型已启用：<b>spaCy en_core_web_sm</b>。选择 <b>model</b> 模式时将优先使用真实英文实体识别，并配合课程词典做展示纠偏。</div>',
        unsafe_allow_html=True,
    )
else:
    st.warning("当前未检测到 spaCy 英文模型，model 模式会自动回退到规则识别。")

st.markdown('<div class="input-panel">', unsafe_allow_html=True)
left_col, right_col = st.columns([1.35, 0.85], gap="large")

with left_col:
    st.subheader("输入与示例")
    example_titles = [item["title"] for item in examples]
    selected_title = st.selectbox("选择一段复杂示例文本", example_titles, index=0)
    selected_example = next(item for item in examples if item["title"] == selected_title)

    load_col, hint_col = st.columns([0.28, 0.72])
    with load_col:
        if st.button("加载示例", use_container_width=True):
            st.session_state.selected_text = selected_example["text"]
    with hint_col:
        st.caption("建议优先使用复杂示例观察多实体、多关系、从句和嵌套实体。")

    text = st.text_area(
        "输入中文或英文文本",
        value=st.session_state.selected_text,
        height=210,
        placeholder="例如：Steve Jobs and Steve Wozniak founded Apple in Cupertino, California.",
    )
    st.session_state.selected_text = text

with right_col:
    st.subheader("实验控制")
    ner_mode = st.selectbox("抽取模式", ["mock", "rule", "model"], index=2)
    show_bio = st.toggle("查看底层 BIO 标注", value=False)
    enable_relations = st.toggle("启用关系抽取", value=True)
    show_graph = st.toggle("显示知识图谱", value=True)
    show_teaching_notes = st.toggle("显示教学说明", value=True)
    run_clicked = st.button("开始抽取", type="primary", use_container_width=True)
    st.caption("model：英文使用 spaCy；中文暂用规则和词典。rule：全部使用规则。mock：保留教学演示入口。")

st.markdown("</div>", unsafe_allow_html=True)

if run_clicked and text.strip():
    result = run_pipeline(text.strip(), ner_mode=ner_mode, enable_relations=enable_relations)
    entities_df = pd.DataFrame(result["entities"])
    relations_df = pd.DataFrame(result["relations"])

    stats_cols = st.columns(4)
    stats_cols[0].metric("语言", "中文" if result["language"] == "zh" else "英文")
    stats_cols[1].metric("实体数量", len(result["entities"]))
    stats_cols[2].metric("关系数量", len(result["relations"]))
    stats_cols[3].metric("BIO 标签数", len(result["bio_tags"]))

    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    section_header(1, "命名实体识别（NER）")
    note("系统从原始文本中识别人名、机构名、地点名、日期等实体。不同颜色对应不同实体类别，便于观察模型如何从线性文本中定位关键信息。")

    view_col, info_col = st.columns([1.25, 0.75], gap="large")
    with view_col:
        st.markdown(render_highlighted_text(result["text"], result["entities"]), unsafe_allow_html=True)
    with info_col:
        if result["entities"]:
            st.write("实体类型统计")
            st.json(entities_df["type"].value_counts().to_dict())
        else:
            st.info("当前文本未识别到实体。")

    st.write("实体结果表")
    if not entities_df.empty:
        st.dataframe(entities_df[["id", "text", "type", "start", "end"]], use_container_width=True)
    else:
        st.info("暂无实体结果。")
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    section_header(2, "BIO 底层标注")
    note("BIO 视图把实体高亮结果转换为 token 级标签。它能帮助观察 B、I、O 如何编码实体边界，也能暴露嵌套实体在单层标注中的表达困难。")

    if show_bio:
        st.code(format_bio_output(result["bio_tags"]), language="text")
    else:
        st.info("当前已关闭 BIO 展示。打开右侧“查看底层 BIO 标注”后重新抽取即可查看。")

    if show_teaching_notes:
        st.markdown(
            """
            **教学观察点**

            - `B-XXX` 表示实体开始。
            - `I-XXX` 表示实体内部延续。
            - `O` 表示当前 token 不属于任何实体。
            - 嵌套实体中，一个 token 可能同时属于外层机构和内层地点，单层 BIO 难以完整表达。
            """
        )
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    section_header(3, "关系抽取")
    note("关系抽取将实体进一步组织为三元组。它本质上是在实体节点之间预测一条带语义类型的边。")

    if not relations_df.empty:
        st.dataframe(relations_df[["subject", "predicate", "object"]], use_container_width=True)
    else:
        st.info("当前未抽取到关系。可以尝试包含 founded、invested in、headquarters、创立、总部位于等模式的句子。")
    st.markdown("</div>", unsafe_allow_html=True)

    if show_graph:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        section_header(4, "知识图谱可视化")
        note("图谱将实体映射为节点、关系映射为有向边。你可以拖拽节点、缩放画布，并观察线性文本如何转化为网状结构。")

        if result["graph_data"]["nodes"]:
            if not result["graph_data"]["links"]:
                st.info("当前识别到了实体，但没有抽取到关系边。图谱将先展示实体节点。")
            components.html(build_graph_html(result["graph_data"]), height=565)
        else:
            st.info("请先输入可识别实体的文本。")
        st.markdown("</div>", unsafe_allow_html=True)
else:
    st.info("输入文本后点击“开始抽取”，系统将展示实体高亮、BIO 标注、关系表格和知识图谱。")
