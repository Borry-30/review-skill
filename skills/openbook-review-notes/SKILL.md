---
name: openbook-review-notes
description: >-
  Transform course slide PDFs and past exam questions (local files or web links)
  into a structured, print-ready Chinese LaTeX (ElegantBook) open-book exam review
  handout with categorized past-exam solutions, comparison tables, and realistic
  mock questions strictly grounded in the slides. Use when the user asks to
  organize course slides/PDFs and past exams into review notes, study guides,
  cheat sheets, or LaTeX/ElegantBook exam handouts for open-book exams.
---

# Open-Book Review Notes (`openbook-review-notes`)

将课程课件 PDF、往年真题（本地文件或网页链接）与中文 `ElegantBook` LaTeX 模板，端到端整理为**双栏目录可速查、第 0 章真题分类精解、正文表格化对比、终章紧扣课件仿真模拟题、零错误编译**的开卷考试复习讲义。

## 执行阶段（6 步标准流水线）

### Stage 1：环境与资料盘点
1. 检查工作区中的分讲课件 PDF、合并版 PDF、LaTeX 模板目录（如 `ElegantBook_Template`）。
2. 检查本地编译与解析工具：`xelatex`、`python`、`pymupdf`（`import pymupdf`）。
3. 获取历年真题：
   - 若用户提供本地文档/图片，直接读取整理；
   - 若用户提供网页链接（如知乎/博客），委托浏览器读取全文及内嵌公式/题目截图；若遇到登录墙或人机验证/CAPTCHA 阻断，**立即停下并告知用户**，不要尝试绕过。
4. 先向用户确认若有歧义的关键偏好（如题型是否纯简答论述、模拟题数量、目标页数或是否包含前沿扩展）。

### Stage 2：批量提取课件文本与低文本页过滤
运行通用提取脚本 [extract_slides.py](./scripts/extract_slides.py)：

```bash
python scripts/extract_slides.py \
  --slides-dir "<分讲课件目录>" \
  --out-dir "<临时输出目录>/slides_text" \
  --merged-pdf "<可选：合并版PDF路径>" \
  --low-text-threshold 25
```

- 脚本会自动清洗常见 PPT 私有区项目符号、输出各讲页数与低文本页列表，并在提供 `--merged-pdf` 时通过归一化指纹比对导出独有页面（`extra_from_merged.txt`）。
- **视觉过滤与知识补全原则**：
  - 主动忽略：每页校徽/机构 logo、纯粹示意的自然照片、过于复杂的装饰性架构配图、封面与致谢过渡页；
  - 对标题明显是核心知识点/公式/对比表但文本极少的页面，优先渲染单页查看或结合课程上下文与标准学科知识主动补全。

### Stage 3：搭建独立的 ElegantBook LaTeX 工程
1. **切勿修改原始模板目录**。新建独立输出目录（如 `review_notes/` 与 `review_notes/chapters/`），复制 `elegantbook.cls` 与 `figure/`（封面图、logo）到该目录。
2. 以 [main_template.tex](./resources/main_template.tex) 为骨架创建主 `.tex` 文件，仅替换标题、副标题、学院/机构、日期与 `\input{chapters/...}` 章节列表。
3. 保留模板中的关键开卷排版设置：
   - `lang=cn,10pt,color=blue,toc=twocol`（双栏目录便于考场翻找）；
   - `\setcounter{chapter}{-1}` 使第 0 章真题精解正式编号并入目录；
   - 重定义的 `introduction` 环境、以及三色语义信息框（蓝灰 `pastexambox` 历年真题、橙色 `exambox` 高频必背/模板、绿色 `answerbox` 仿真模拟题）。

### Stage 4：模块化内容撰写
撰写前务必阅读编写规范：[exam-authoring-guide.md](./references/exam-authoring-guide.md)。

1. **第 0 章（`ch00_guide.tex`）**：开卷速查与历年真题分类精解
   - 开头放“高频考点--年份--章节映射表”与“通用简答/论述答题模板”；
   - 按**知识专题分类**完整罗列全部历年真题（同题合并标注所有年份与分值）；
   - 答案可参考原网站解析，但必须结合最新课件**纠偏笔误、补全残缺答案、润色为清晰得分点**。
2. **第 1–N 章（`ch01_*.tex` ~ `chN_*.tex`）**：按课件讲次分批精读提取的 `.txt` 文件并撰写对应章节。
   - 每章以 `introduction` 导航本章真题高频点；
   - 针对简答/论述类开卷考试，优先提炼**概念定义框、流程要点、标志性核心公式（省略纯算术推演）及优缺点对比表（`tabularx`/`longtable`）**。
3. **终章（`ch_mock_exam.tex`）**：全课程综合仿真模拟题与精解（推荐 20–30 题）
   - **严格紧扣课程课件 PDF**，禁止堆砌课件中未出现的无关概念；
   - **基础全覆盖与前沿并重**：约一半覆盖基础核心并模仿第 0 章真题换角度改编（避免照抄原题），约一半聚焦课件中的最新前沿与热点专题；
   - 答案采用“核心结论 $\rightarrow$ 分维度机制剖析（含课件代表模型/公式/数据） $\rightarrow$ 优劣权衡与改进方向”，详实充实且层次分明。

### Stage 5：双遍编译与自动化质量门禁
1. 在讲义目录执行**两遍** `xelatex -interaction=nonstopmode <jobname>.tex`（生成完整 `.toc` 与交叉引用）。Windows 环境下若沙箱提示 `texmf.cnf: Permission denied`，按运行权限要求在沙箱外仅执行 `xelatex` 命令。
2. 运行质量校验脚本 [verify_build.py](./scripts/verify_build.py)：

```bash
python scripts/verify_build.py \
  --tex-dir "<讲义工程目录>" \
  --jobname "<主文件名不含.tex>" \
  --expect-questions 30 \
  --preview-dir "<临时预览目录>" \
  --pages "1,2,3,4,-1"
```

3. 必须通过**五项零容忍指标**：`Fatal errors=0`、`Missing chars=0`、`Multiply-defined=0`、`Undefined refs=0`、`Overfull > 15pt=0`，且所有预期模拟题号无缺失。若出现任何报错或警告，查阅 [latex-pitfalls.md](./references/latex-pitfalls.md) 修复后重新双遍编译并复验。

### Stage 6：视觉抽查与收尾润色
1. 使用图像查看工具检查脚本渲染出的 PNG：封面、双栏目录（确认第 0 章到终章编号连贯）、第 0 章真题蓝框、正文对比长表、终章模拟题绿框与**最后一页**。
2. 排查细节问题：笔误、残余英文草稿词、表格截断或**末页仅多出几行孤尾**（可通过微调 `answerbox` 的 `top`/`bottom`/`before skip`/`after skip` 收紧至饱满整页）。
3. 完成最终复编译与验证后，向用户提供可点击的 PDF 与源码路径、章节概览及质量指标汇总。
