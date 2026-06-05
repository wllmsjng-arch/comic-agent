# 画面环境风格关键词 V1

> **版本：** V1 — 在V0基础上新增画面丰富度约束（色块阴影、布料图案、背景笔触）
> **基于：** scene_style_V0.md
> **对应参考图：** JOGUMAN画风参考图_V0.png（绿色恐龙+床+狗场景）
> **用途：** Step 4图像生成时由Python追加，保证跨场景画面风格一致。
> **使用方：** Step 4 Python组装（追加），不传入图像提示词生成Agent。

---

```
portrait format 1080x1350,
character occupies at least 60% of frame height, close-medium shot,
soft light blue or blue-white background,
background rendered as simplified flat color planes with zero perspective depth,
walls and floor are single flat color blocks with at most 2 tones,
every object MUST include a visibly darker same-hue flat color shadow shape on one side, solid flat block with hard edge, absolutely no gradient,
background objects are highly simplified flat shapes with 2-3 tone color block shading for depth,
all characters and animals rendered in the same flat cartoon style,
NO photorealistic texture NO realistic wood grain NO woven fabric texture NO realistic fur,
NO Disney style NO Western animation style,
pure flat 2D illustration, single panel, no text
```
