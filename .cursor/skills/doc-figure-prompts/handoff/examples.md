# Handoff Examples

## 示例 1：完整 5 步交接（文档 -> 章节图 + 整体框架图）

> 场景：用户给出一篇轨迹预测论文草稿（含 Introduction / Method / Experiments），要求生成章节图提示词和整体框架图提示词。  
> 风格：`S1 Standard Academic`。配色：`A Okabe-Ito`。

---

## Step 1 Handoff

### 输入摘要
- 文档来源：`draft_trajectory_prediction.md`
- 用户目标：按章节生成英文生图提示词，并给一条整体框架图提示词
- 关键约束：说明中文、提示词英文；图要高信息密度；避免 AI 感

### 本步产出
- 已提取章节：Introduction、Method、Experiments
- 已提取核心链路：`历史轨迹 -> 双分支编码 -> 跨注意力融合 -> 轨迹预测`
- 已提取关键符号：`X in R^(T x 2)`、`H in R^(T x d)`、`Y_hat in R^(K x 2)`

### 给下一步的最小上下文
- Method 是图的主信息来源，需优先给 `pipeline/framework`
- Experiments 涉及基线对比与消融，适合 `comparison/ablation`
- 需要至少 1 张覆盖全链路的 overall framework

### 风险与待确认
- 风险：Introduction 描述偏概念，视觉元素可能不足
- 待确认问题：是否需要单独可解释性图（attention 可视化）

### 下一步动作
- 下一步名称：Step 2 图需求映射
- 立即执行项：为每个一级章节分配图类型并确定最小出图集合

---

## Step 2 Handoff

### 输入摘要
- 上一步交接已确认章节与方法主链路
- 用户仍要求“先可用、再精修”
- 需保证每个关键章节至少 1 条提示词

### 本步产出
- 图类型映射：
  - Introduction -> `system overview`
  - Method -> `overall framework` + `module detail`
  - Experiments -> `comparison` + `ablation`
- 最小出图集合：4 张章节图 + 1 张整体框架图

### 给下一步的最小上下文
- 必须先做风格与配色决策，否则提示词风格会不稳定
- 关键主图是 Method 的 overall framework
- Experiments 图要突出“差异块”与“指标注释”

### 风险与待确认
- 风险：图数量变多时，输出可能冗长
- 待确认问题：是否保留 Introduction 图（可按用户偏好裁剪）

### 下一步动作
- 下一步名称：Step 3 风格与配色
- 立即执行项：锁定 `S1/S2` 与 A-H 配色，并加载对应 full reference

---

## Step 3 Handoff

### 输入摘要
- 当前映射已完成，待统一视觉规范
- 用户未指定 pastel，偏“顶会论文标准图”
- 配色尚未明确

### 本步产出
- 风格决策：`S1 Standard Academic`
- 配色决策：`A Okabe-Ito`
- 已读取规范：`references/academic-figure-prompt-full.md`

### 给下一步的最小上下文
- 所有提示词必须遵守 S1：白填充 + 边框编码 + small-caps 分区
- 强制包含维度标注与模块子内容，禁止空框
- 使用 A 配色（主色/辅色/点缀色）约束 STYLE SPECIFICATIONS

### 风险与待确认
- 风险：若用户后续改成 pastel，需要重写 style 段
- 待确认问题：是否额外保留色盲友好声明（A 本身支持）

### 下一步动作
- 下一步名称：Step 4 生成提示词
- 立即执行项：按章节生成英文长提示词，并单独输出整体框架图提示词

---

## Step 4 Handoff

### 输入摘要
- 风格与配色已锁定：`S1 + A`
- 目标输出：4 张章节图 + 1 张整体框架图
- 输出模板固定：中文说明 + 英文 prompt

### 本步产出
- 已生成：
  - Introduction: 1 条 `system overview` prompt
  - Method: 1 条 `overall framework` + 1 条 `module detail` prompt
  - Experiments: 1 条 `comparison` prompt
  - 整体框架图：1 条全链路 prompt
- 每条均含：Global/Layout/Components/Connections/Style/Negative constraints

### 给下一步的最小上下文
- 已有完整初稿，可直接进入质量闸门
- 重点检查 Method 与 Overall 是否语义重复
- 检查 Experiments 图是否写清“差异项 + 指标”

### 风险与待确认
- 风险：部分提示词可能过长导致可读性下降
- 待确认问题：是否需要“建议生成顺序”帮助用户先跑主图

### 下一步动作
- 下一步名称：Step 5 质量闸门
- 立即执行项：按覆盖/密度/配色/格式四类检查并给最终交付版

---

## Step 5 Handoff

### 输入摘要
- 提示词初稿已完成，准备最终验收
- 验收标准来自主 `SKILL.md` 的 Quality Gates
- 目标是“可直接投喂模型”的最终版本

### 本步产出
- 通过项：
  - 关键章节覆盖完整
  - 含章节图 + 整体框架图
  - 模块子内容与维度标注完整
  - 配色受控，未出现彩虹风
  - 输出格式符合严格模板
- 最终交付包：文档理解摘要 + 章节图提示词 + 整体框架图提示词 + 建议生成顺序

### 给下一步的最小上下文
- 若用户要求改风格到 S2，仅重做 style 段与视觉语义段
- 若用户减少图数量，优先保留：Method overall + Experiments comparison + 全局框架图
- 若用户要批量处理下一篇文档，复用此 5 步交接骨架

### 风险与待确认
- 风险：不同生图模型对长提示词兼容性有差异
- 待确认问题：是否需要输出“短版 prompt”作备用

### 下一步动作
- 下一步名称：交付完成 / 迭代优化
- 立即执行项：根据用户反馈局部重写对应章节 prompt
