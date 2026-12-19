# ElegantBook + XeLaTeX 实战避坑手册

本手册沉淀自中文开卷复习讲义的实际编译排错经验，供 Stage 5 编译校验与修复时查阅。

## 1. `introduction` 环境报 `Something's wrong--perhaps a missing \item.`
- **原因**：`elegantbook.cls` 默认的 `introduction` 环境内部自动开启了 `multicols` + `itemize`，直接写自然段落会触发错误。
- **解法**：在主 `.tex` 导言区重定义 `introduction`，保留原生蓝色标题栏风格并支持自然段落与列表混排（已内置于 [main_template.tex](../resources/main_template.tex)）：
  ```latex
  \renewenvironment{introduction}[1][\introductionname]{%
    \begin{tcolorbox}[introductionsty,title={#1}]\small\noindent}{%
    \end{tcolorbox}}
  ```

## 2. `definition` 环境报 `Label 'def:-NoValue-' multiply defined`
- **原因**：`ElegantBook` 的 `\begin{definition}[标题]` 在未提供第二个参数（标签名）时，会生成默认重复标签 `def:-NoValue-`。
- **解法**：统一使用双必选参数写法并赋予全局唯一标签：
  ```latex
  \begin{definition}{概念名称}{unique-label}
  ...
  \end{definition}
  ```

## 3. 日志出现 `Missing character: There is no ① (U+2460) in font [texgyretermes-bold.otf]`
- **原因**：西文粗体字体 `texgyretermes-bold.otf` 不含圈号数字 `①②③④`。
- **解法**：全文禁用 Unicode 圈号数字，统一使用 `(1) (2) (3) (4)` 或标准 `enumerate` 环境。

## 4. `tabularx` 表格触发 `Overfull \hbox (20.0pt too wide)`
- **原因**：中文段落默认带 `20pt` 首行缩进，若 `tabularx{\textwidth}` 前未抑制缩进，表格会恰好向右溢出 `20pt`。
- **解法**：在每个 `\begin{tabularx}` 前显式加 `\noindent`（例如 `{\small\noindent\begin{tabularx}...}`），并定义 `\newcolumntype{Y}{>{\raggedright\arraybackslash}X}` 防止窄列溢出。

## 5. 导言区宏包冲突
- **原则**：`elegantbook.cls` 内部已加载 `ctex`、`tcolorbox`、`hyperref`、`booktabs`、`amsmath`、`xcolor`、`listings`、`biblatex`、`makecell` 等。
- **禁区**：主文件切勿重复加载带选项的 `xcolor` / `geometry`，也不要盲目加载可能与 tikz 定制列表冲突的 `enumitem`。

## 6. 浮动体嵌套限制
- 切勿将 `table`、`longtable` 嵌套在 `tcolorbox`（含 `definition`、`exambox`、`pastexambox`、`answerbox`）内部；
- 跨页长表直接使用 `longtable`，不要再包一层 `\begin{table}`；指定精确 `p{...}` 列宽且总和建议 $\le 0.90\textwidth$。

## 7. `tcolorbox` 分页与末页孤尾优化
- 较长的历年真题与详实模拟题答案框应启用 `breakable` 与 `pad at break=3pt`，防止跨页时产生大面积留白；
- 若最终 PDF 末页仅剩 3–8 行孤尾，可通过微调 `answerbox` 的 `top`/`bottom`（如 `4.5pt` $\rightarrow$ `3.5pt`）和 `before skip`/`after skip`（如 `4pt/7pt` $\rightarrow$ `3pt/5pt`）自然收紧至饱满整页。

## 8. 正式编排“第 0 章”进入双栏目录
- 在 `\mainmatter` 之后、`\input{chapters/ch00_guide}` 之前写入 `\setcounter{chapter}{-1}`，即可让 `ch00_guide` 正式显示为“第 0 章”并产生 `0.1, 0.2, ...` 小节编号，随后正文第一章自动保持为“第 1 章”。

## 9. Windows + TeX Live 与 PowerShell 注意事项
- PowerShell 5.1 不支持 `&&` / `||`，请用 `;` 分隔命令并检查 `$LASTEXITCODE`；
- 若沙箱环境中执行 `xelatex` 报 `e:/texlive/texmf.cnf: Permission denied` 与 `I can't find the format file 'xelatex.fmt'!`，仅将 `xelatex` 编译命令移出沙箱运行，其余 Python 提取/检查/文件编辑仍在沙箱内完成；
- 从 PPT 提取的文本常含未转义的 `_`、`%`、`&`、`#`、`$`、`^` 及私有区项目符号，写入 `.tex` 前务必规范转义或改入数学模式。
