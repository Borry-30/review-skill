# openbook-review-notes Skill

一个面向 **Antigravity**（兼容标准 `SKILL.md` 规范）的通用开源技能包：**将课程 PDF 课件 + 历年真题（本地文件或网页链接）整理为中文 `ElegantBook` LaTeX 开卷考试复习讲义**，包含第 0 章真题分类精解、正文对比表总结、紧扣课件的仿真模拟题与自动化质量校验流水线。

## 核心工作流

```text
课程课件 PDF + 往年真题 + ElegantBook 模板
        │
        ▼
[1] 盘点资料与编译环境（xelatex / PyMuPDF / 真题采集）
        │
        ▼
[2] scripts/extract_slides.py 批量提取、清洗 PPT 符号、合并版去重、筛低文本页
        │
        ▼
[3] 搭建独立 ElegantBook 工程（resources/main_template.tex，不改原模板）
        │
        ▼
[4] 模块化撰写：第 0 章真题分类润色 + 第 1–N 章对比表总结 + 终章仿真模拟题
        │
        ▼
[5] 双遍 xelatex 编译 + scripts/verify_build.py 五项零容忍门禁校验
        │
        ▼
[6] 渲染 PNG 视觉抽查封面 / 目录 / 对比表 / 答案框 / 末页孤尾 → 交付成品 PDF
```

## 目录结构

```text
review-skill/
├── README.md
├── LICENSE
├── .gitignore
└── skills/
    └── openbook-review-notes/
        ├── SKILL.md                          # 核心技能定义与 6 阶段执行指令
        ├── scripts/
        │   ├── extract_slides.py             # 通用课件文本提取、清洗与去重脚本
        │   └── verify_build.py               # 通用编译日志校验、题号检查与 PNG 预览渲染
        ├── references/
        │   ├── latex-pitfalls.md             # ElegantBook + XeLaTeX 实战避坑手册
        │   └── exam-authoring-guide.md       # 真题分类润色、对比化总结与模拟题出题规范
        └── resources/
            └── main_template.tex             # 参数化 ElegantBook 中文开卷讲义主骨架模板
```

## 安装方式

### 全局安装（Antigravity 推荐）

将 `skills/openbook-review-notes` 复制到本机全局技能目录：

- **Windows (PowerShell)**：
  ```powershell
  Copy-Item -Recurse -Force ".\skills\openbook-review-notes" "$env:USERPROFILE\.gemini\config\skills\openbook-review-notes"
  ```
- **macOS / Linux**：
  ```bash
  mkdir -p ~/.gemini/config/skills
  cp -r skills/openbook-review-notes ~/.gemini/config/skills/
  ```

### 工作区级安装

也可直接将 `skills/openbook-review-notes` 放入项目根目录的 `.agents/skills/` 下，随课程项目共享。

## 环境依赖

- **Python 3.10+** 与 `PyMuPDF`（`pip install pymupdf`）
- **TeX Live**（含 `xelatex`、`ctex`、`tcolorbox`、`tabularx`、`longtable` 等）
- `ElegantBook` 模板（`elegantbook.cls` 与 `figure/` 资源，建议用户自备官方模板目录）

## 独立运行辅助脚本示例

```bash
# 1. 提取课件文本并比对合并版去重
python skills/openbook-review-notes/scripts/extract_slides.py \
  --slides-dir ./slides \
  --out-dir ./tmp/slides_text \
  --merged-pdf ./slides/all.pdf

# 2. 校验 XeLaTeX 编译日志、检查模拟题完整性并渲染预览页
python skills/openbook-review-notes/scripts/verify_build.py \
  --tex-dir ./review_notes \
  --jobname review \
  --expect-questions 30 \
  --preview-dir ./tmp/preview \
  --pages "1,2,3,4,-1"
```

## 使用触发示例

安装后直接对 Agent 说：

> “帮我把 `slides/` 里的课件和这些往年真题用 `ElegantBook_Template` 整理成一份开卷复习讲义（中文 LaTeX 编译），并在第 0 章分类列出真题与润色答案、最后附上 30 道紧扣课件的仿真模拟题与详实精解。”

## License

[MIT](./LICENSE)
