# Figure Prompt Templates

## How To Use

1. 先选风格：`S1 Standard Academic` 或 `S2 Modern Pastel Airy`。  
2. 再选图类型模板：section / overall / module / comparison / ablation。  
3. 把占位符 `[ ... ]` 替换为文档中的真实模块、变量、维度。  
4. 保留负面约束段，避免模型跑偏。  

## 1) Section Figure (S1: Standard Academic)

```text
A publication-quality academic [figure type] diagram for a top-tier ML/CV/NLP paper, with high information density and clean vector style.

Layout:
- Use a [left-to-right / top-to-bottom / asymmetric grid] composition with clear stage boundaries.
- Stage labels in small-caps: [Stage A], [Stage B], [Stage C].
- Use subtle section separators, no large colored header bars.

Components:
- [Module 1]: white rounded rectangle with thin border, include internal sub-steps [op1, op2, op3].
- [Module 2]: white rounded rectangle with thin border, include formula [f_theta(...)] and variable notes.
- [Module 3]: white rounded rectangle with thin border, include thumbnail mini-visual [waveform/heatmap/bar chart].
- Annotate tensor/feature dimensions explicitly: [X in R^(nxd)], [H in R^(t x d)], [Y_hat in R^k].
- Avoid empty placeholder boxes; every module must have inner content.

Connections:
- Use thin arrows (dark gray) for primary data flow.
- Add edge labels on main paths: [input feature], [encoded representation], [prediction].
- Add skip/feedback/dashed residual paths when relevant.
- Add one global legend box if symbol density is high.

Style:
- White-first visual language: white module fills, border-driven color coding.
- Controlled palette (2-3 accent colors + grayscale neutrals), no rainbow coloring.
- Flat vector graphics, no gradients, no 3D, no glossy effects.
- Crisp typography, balanced spacing, publication-ready.
- Resolution target: at least 2048x1280.

Negative constraints:
- No photorealism, no 3D rendering, no dark background.
- No decorative icons unrelated to method, no comic style, no UI mockup style.
- No giant empty areas; keep dense but readable.
```

## 2) Section Figure (S2: Modern Pastel Airy)

```text
A richly detailed modern ML paper [figure type] diagram in the style of recent ICLR/NeurIPS publications.

Canvas and panels:
- Pure white canvas (#FFFFFF), no gradients, no background texture.
- [N] white rounded panels (radius ~20px) with subtle soft shadow (3px blur, rgba(0,0,0,0.06)).
- Panels are distinguished by shadow, not by gray panel fills.

Typography:
- Rounded sans-serif font style (Nunito / Poppins / Quicksand).
- Section titles semi-bold (~16-18pt), body text regular (~10-11pt), math in italic serif.

Content density and composition:
- Fill each panel with floating elements (tokens, small curves, formulas, mini diagrams, arrows).
- Keep micro spacing ~8-12px; dense but not cluttered.
- Avoid nested box-in-box structures unless method semantics require explicit containment.

Element palette:
- Token squares: pastel fills + slightly darker 1px borders.
- Keyword accents: coral/teal/purple/green semantic text colors.
- Pill labels: faint tinted rounded badges for concepts.
- Curves and mini charts: pastel lines with tiny gray axes.

Negative constraints:
- No 3D, no heavy shadows, no glossy gradients.
- No gray panel background blocks, no photorealistic assets.
- No overdecorated infographic style.
```

## 3) Overall Framework Figure (Universal, S1/S2)

```text
A highly detailed overall framework diagram for an academic paper, covering the full pipeline from problem input to final outputs and evaluation signals.

Global structure:
- Input/problem context -> multi-stage method pipeline -> output/result block.
- The pipeline contains [N] major stages, each with 2-4 submodules.
- Include one optional side branch for [auxiliary loss / memory / retrieval / constraints] if present in the method.

Stage detail requirements:
- Stage 1 ([name]): [key operations + intermediate representation].
- Stage 2 ([name]): [core transformation + optional parallel branches].
- Stage 3 ([name]): [fusion/decision/prediction head].
- Add explicit symbols and dimensions at stage transitions.

Data flow:
- Directed arrows with labels on critical transformations.
- Include at least one cross-stage connection (skip/residual/feedback) when logically valid.
- Highlight exactly 1-2 key innovations using accent-colored borders.

Style:
- If S1: white module fill + subtle borders + small-caps separators.
- If S2: white rounded panels + subtle shadow + rounded typography.
- Keep flat vector style and publication-level readability.
- Recommended resolution: 16:9, 2048x1152 or higher.

Negative constraints:
- No dark theme, no photorealism, no irrelevant metaphors.
- No cluttered decorative background.
```

## 4) Module Detail Figure Template

```text
Create a high-detail module-detail academic diagram focused on [module name], explaining internal operations from input to output.

Structure:
- Input -> operation block A -> intermediate state -> operation block B -> output.
- Show optional branch [gating/attention/normalization] if present.

Inside-module content:
- Add formulas near relevant operations: [equation 1], [equation 2].
- Add dimension notes: [R^(nxd)] -> [R^(mxd)].
- Add one mini visualization (heatmap/spectrum/attention map) for interpretability.

Connections:
- Main path: solid thin arrows with labels.
- Optional residual path: dashed curved arrow.

Style:
- Keep white-first layout, thin borders, compact typography.
- Avoid empty blocks; every operation box includes sub-content.
- Resolution target: >= 1800x1200.
```

## 5) Comparison / Ablation Figure Template

```text
Create a comparison/ablation academic diagram with [N] side-by-side variants, emphasizing architectural or component differences.

Layout:
- [N] columns, each column is one variant.
- Top row: variant labels (small-caps).
- Middle: shared backbone blocks + highlighted changed block(s).
- Bottom (optional): compact metric bars/table-like score labels.

Difference encoding:
- Shared structure uses neutral borders.
- Difference regions use accent-colored borders + dashed highlight box.
- Keep labels explicit: [remove X], [replace Y with Z], [add branch W].

Evaluation annotations:
- Include key metrics per variant: [Acc], [F1], [mAP], [AUC] as applicable.
- Mark best variant with subtle visual cue (not oversized badge).

Style constraints:
- Flat vector only, no chartjunk, no emoji-like icons.
- Controlled color count and uniform spacing.
```

## 6) Quick Decision Table (章节到图)

- `Introduction / Problem Setup` -> `system overview` / `data pattern`
- `Method Overview` -> `overall framework` / `pipeline`
- `Core Architecture` -> `network architecture`
- `Key Innovation` -> `module detail`
- `Experiments` -> `comparison`
- `Ablation Study` -> `ablation matrix`
- `Analysis / Interpretability` -> `data pattern grid` / `module detail`
