# 信息抽取交互式教学演示系统

一个基于 Streamlit 的课程实验 Web 应用，用于演示从非结构化文本到结构化知识的完整信息抽取流程：

```text
文本输入 -> 命名实体识别 -> BIO 标注 -> 关系抽取 -> 知识图谱可视化
```

## 功能

- 支持复杂中文与英文示例文本。
- 英文 NER 优先使用 `spaCy en_core_web_sm`，并提供规则兜底。
- 中文 NER 使用课程词典和规则方式，便于稳定演示。
- 支持实体高亮、BIO 序列、关系三元组表格。
- 支持 ECharts 知识图谱可视化，包含节点拖拽、缩放、箭头和边标签。
- 页面按实验模块组织，适合课堂展示和实验报告截图。

## 本地运行

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Streamlit Cloud 部署

部署入口：

```text
app.py
```

部署时直接连接 GitHub 仓库即可。`requirements.txt` 已包含 spaCy 英文模型依赖，云端不需要额外执行模型下载命令。建议在 Streamlit Cloud 的 Advanced settings 中选择 Python 3.12。

详细说明见 [DEPLOYMENT.md](DEPLOYMENT.md)。

## 项目结构

```text
.
├─ app.py
├─ requirements.txt
├─ data/
│  └─ example_texts.json
├─ modules/
│  ├─ bio.py
│  ├─ graph_builder.py
│  ├─ ner.py
│  ├─ pipeline.py
│  ├─ relation_extraction.py
│  ├─ renderers.py
│  └─ utils.py
├─ .streamlit/
│  └─ config.toml
└─ DEPLOYMENT.md
```

## 说明

本项目定位为教学演示型信息抽取系统，重点展示 IE 的核心链路和可解释过程。关系抽取目前采用规则方式，适合课程展示，但对于复杂指代、省略和隐含关系仍有局限。
