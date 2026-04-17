---
name: doc-figure-prompts
description: Parse a paper/document and produce image-generation prompts for section-level figures plus an overall framework figure. Use this whenever the user asks for 论文配图提示词、章节图提示词、框架图提示词、读文档后出图、按章节生成图提示词, or provides PDF/LaTeX/Markdown/Word content and wants figure prompts, even if they do not explicitly mention “skill” or “prompt engineering”.
---

# Document to Figure Prompts

## Goal

将输入文档（PDF / LaTeX / Markdown / Word）解析为两类英文生图提示词：
- 章节图提示词（每个关键一级章节至少 1 条）
- 整体框架图提示词（至少 1 条，覆盖全链路）

说明文字使用中文，提示词本体使用英文。默认采用“落盘输出”，不在对话中展示全文提示词。

## Progressive Loading (关键)

本 skill 采用“主控 + 按需加载”以防过长遗忘：

1. **默认先读本文件**（主流程与输出契约）。
2. **优先读索引导航**：`references/index.md`（决定下一份该读什么）。
2. **在选定风格后再读取完整风格规范**：
   - 标准学术风（S1）读取：`references/academic-figure-prompt-full.md`
   - Pastel 现代风（S2）读取：`references/academic-figure-prompt-pastel-full.md`
3. **需要具体模板时**再读取：`templates.md`

不要在一开始把所有 reference 一次性载入。

## Handoff Transition (交接与过渡)

为防止多步长流程丢信息，每一步都使用交接文档：

- 交接目录：`handoff/`
- 先读：`handoff/README.md`
- 每步检查：`handoff/step-checklist.md`
- 交接模板：`handoff/handoff-template.md`

执行约束：
1. 每步开始前，先读取上一步交接摘要（若存在）。
2. 每步结束后，按模板写“本步产出 + 下一步最小上下文”。
3. 用户中途改目标时，先写变更说明再继续下一步。

## When To Trigger

当用户出现以下意图时应触发：
- “论文配图提示词”“章节图提示词”“框架图提示词”“按章节出图”
- “读文档后出图”“给我 prompt 生成论文图”
- 提供 PDF/LaTeX/Word/Markdown 并要求生成图片提示词

## Workflow

### Step 1: 解析文档

- 提取章节层级、方法主链路、关键模块、数据流、变量、公式、维度、实验对比点。
- 输出 2-5 条中文“文档理解摘要”。
- 结束后写 Step 1 交接摘要（使用 `handoff/handoff-template.md`）。

### Step 2: 图需求映射

- 每个一级章节映射一个图类型（framework/pipeline/module-detail/comparison/ablation/data-pattern）。
- 至少保留 1 张“整体框架图”覆盖 `问题 -> 方法阶段 -> 输出/收益`。
- 结束后写 Step 2 交接摘要。

### Step 3: 风格与配色决策（并按需读取）

- 风格选择：
  - `S1` Standard Academic（默认）
  - `S2` Modern Pastel Airy（用户提及 pastel / modern ML 时默认）
- 若用户未明确配色，先让用户选 A-H（或自定义）。
- **此时再读取对应完整规范文件**（S1 或 S2），把其规则用于后续提示词。
- 结束后写 Step 3 交接摘要（记录风格与配色决策）。

### Step 4: 生成提示词

- 章节图：按章节逐条生成英文长提示词。
- 整体框架图：单独生成 1 条英文长提示词。
- 每条提示词至少包含：Global/Layout/Components/Connections/Style/Negative constraints。
- 避免空泛词；模块内部必须有子内容描述。
- **将每张图的提示词分别写入一个 `.txt` 文件**（一图一文件）。
- 建议输出目录：`outputs/doc-figure-prompts/<doc_name>/`
- 文件命名建议：`01-introduction-system-overview.txt`、`02-method-overall-framework.txt`、`...`、`99-overall-framework.txt`
- 结束后写 Step 4 交接摘要。

### Step 5: 质量闸门

- 覆盖所有关键章节（不仅方法章节）。
- 同时包含章节图与整体框架图。
- 至少 50% 核心模块有内部结构或缩略图描述。
- 色彩数量受控（2-3 主色 + 中性色），避免彩虹风。
- 结束后写 Step 5 交接摘要（可直接作为最终交付摘要）。

## Output Format (Strict)

在正式输出前，先输出一行问候语用于确认 skill 已触发：

`[doc-figure-prompts] 已调用：开始执行“文档 -> 章节图/框架图提示词”流程。`

随后只输出路径信息，不展示提示词正文：

```markdown
## 文档理解摘要
- ...
- ...

## 输出文件
- `outputs/doc-figure-prompts/<doc_name>/01-....txt`
- `outputs/doc-figure-prompts/<doc_name>/02-....txt`
- `outputs/doc-figure-prompts/<doc_name>/99-overall-framework.txt`

## 说明
- 每张图 1 个 txt 文件
- 已落盘，可直接用于生图
```

## References

- 导航索引（优先读取）：`references/index.md`
- 通用模板与图类型模板：`templates.md`
- 标准学术风完整规范（完整收录）：`references/academic-figure-prompt-full.md`
- Pastel 现代风完整规范（完整收录）：`references/academic-figure-prompt-pastel-full.md`
- 交接与过渡文档：`handoff/README.md`、`handoff/handoff-template.md`、`handoff/step-checklist.md`
