# Streamlit Cloud 部署说明

## 1. 部署前检查

项目入口文件为：

```text
app.py
```

依赖文件为：

```text
requirements.txt
```

其中已经包含：

- `streamlit`
- `pandas`
- `spacy`
- `en_core_web_sm` 英文模型 wheel

因此部署到 Streamlit Cloud 后，不需要手动运行 `python -m spacy download en_core_web_sm`。

## 2. 推荐上传到 GitHub 的文件

建议至少提交以下内容：

```text
app.py
requirements.txt
.gitignore
.gitattributes
.streamlit/config.toml
data/
modules/
README.md
开发方案设计.md
实验观察任务回答.md
```

课程 PDF 和实验报告 docx 可以按需要决定是否上传。它们不是应用运行必需文件。

## 3. Streamlit Cloud 配置

在 Streamlit Cloud 新建应用时填写：

```text
Main file path: app.py
```

建议在 Advanced settings 中选择 Python 3.12。Streamlit Community Cloud 当前默认也是 Python 3.12，但手动确认一次更稳妥。

## 4. 部署后验证

部署成功后，建议按顺序测试：

1. 打开默认复杂英文示例。
2. 点击“开始抽取”。
3. 检查 NER 高亮是否出现。
4. 打开 BIO 标注并重新抽取。
5. 检查关系三元组表。
6. 检查知识图谱是否显示节点、箭头和边标签。

## 5. 常见问题

### spaCy 模型加载失败

确认 `requirements.txt` 中保留了英文模型 wheel：

```text
en-core-web-sm @ https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl
```

### 知识图谱区域为空

图谱使用浏览器端 ECharts CDN 渲染。若页面网络无法访问 CDN，图谱可能加载失败；此时可刷新页面或换网络访问。

### 中文显示异常

确认所有源码和 JSON 文件均以 UTF-8 保存。当前项目文件已经按 UTF-8 组织。
