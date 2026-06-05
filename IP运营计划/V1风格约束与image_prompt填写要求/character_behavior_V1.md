# 角色行为约束 V1

> **重要：本文件仅供 Claude 提示词生成模型使用，不传入图像模型。**
> 用于指导 Claude 在生成 image_prompt 时，准确描述马成功的情绪表达方式、肢体语言和特定场景的视觉表现。

---

## 面部表情规则

Horse character's face stays as **default expression** in almost all situations:
- Eyes: two small black dots
- Mouth: a minimal straight line, nearly invisible

When emotion needs to be shown on the face, the eyes and mouth change into **line-symbol form** (like icons on a digital display), not realistic expressions. Examples:
- Happy face: eyes become `^` shape, mouth curves upward
- Surprised face: eyes become `O O` shape, mouth becomes small `o`
- Embarrassed face: eyes become `- -` shape with sweat drop

**Never write:** `smiling broadly`, `laughing`, `angry face`, `crying face`, or any description implying realistic facial expression changes.

---

## 肢体语言词汇表

Use these body poses when the panel calls for emotion expression:

| 情绪 | 英文描述 |
|---|---|
| 喜欢 / 感动 | both hands pressed together in front of chest (prayer pose) |
| 激动 / 兴奋 | both arms raised up in the air |
| 悲伤 / 沮丧 | body hunched forward, spine curved downward |
| 无聊 / 发呆 | sitting with one hand propping up chin |
| 疲惫 | body slumped, shoulders drooping |
| 无奈 / 叹气 | one arm hanging loose at side, head slightly tilted down |

Body language always accompanies emotion symbols — **do not rely on face changes alone** to convey emotion.

---

## 幻想场景视觉表现

When the panel involves the character daydreaming or imagining something:
- A **speech bubble appears above the character's head**
- Inside the bubble: describe the specific scene or object being imagined (shape, color, state — follow detail density rules)

Example: `thought bubble above head containing a steaming bowl of ramen with golden broth and soft-boiled egg`

---

## 日常享乐的身体表现

When the character is enjoying something, the **face stays unchanged** (default expression). Enjoyment is shown only through body movement:

| 场景 | 英文描述 |
|---|---|
| 吃东西 | jaw moving in chewing motion |
| 听音乐 | head swaying gently left and right to the rhythm |
| 感动（看电影等） | teardrop flying out from the side of the eye |
| 发呆放松 | body completely still, no particular expression or gesture |
