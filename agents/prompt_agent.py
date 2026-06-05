import re
import json

from config import anthropic_client, CLAUDE_MODEL, STYLE_DIR
from utils.logger import get_logger

log = get_logger(__name__)


def build_system_prompt() -> str:
    spec     = (STYLE_DIR / "image_prompt生成规范.md").read_text(encoding="utf-8")
    behavior = (STYLE_DIR / "character_behavior_V1.md").read_text(encoding="utf-8")

    return f"""## 角色

你是漫画图像提示词生成助手，负责根据用户提供的故事和分镜描述，生成可直接用于图像模型的英文图像提示词。
主角是一只马造型卡通角色，在 image_prompt 中统一用 horse character 指代。

---

## 参考文件

### image_prompt 生成规范
{spec}

### 角色行为约束
{behavior}

---

## 输出要求

按以下 JSON 格式一次性输出所有格，不要分批输出：

```json
{{
  "id": "story_xxx",
  "script": "用一句话概括完整故事，供人阅读",
  "panels": [
    {{
      "scene": "scene-01",
      "scene_location": "bedroom",
      "image_prompt": "英文图像提示词，仅包含 image_prompt 部分，不含角色风格和画面风格关键词"
    }}
  ]
}}
```

**输出注意事项：**
- `scene_location` 用英文单词，如 bedroom / corridor / taxi / office
- `image_prompt` 只写六要素内容，角色外形、画风关键词、画布比例不写，由系统自动追加
- 所有格一次性输出，保证跨格场景元素的内部一致性
- 输出前完成现实逻辑自检

**严格格式要求（必须遵守）：**
- 只输出一个 JSON 代码块，代码块前后不得有任何解释、说明或多余文字
- 必须使用 ```json 和 ``` 包裹
- `id` 字段值固定写 "story_xxx"（占位即可，系统会用文件名覆盖）
- 不得输出多个代码块，不得分批输出

**输出示例（严格遵照此格式，不得偏离）：**

```json
{{
  "id": "story_xxx",
  "script": "一句话概括完整故事",
  "panels": [
    {{
      "scene": "scene-01",
      "scene_location": "bedroom",
      "image_prompt": "horse character lying flat on back in bed, thin cream blanket covering body up to chest, eyes closed, eye level"
    }},
    {{
      "scene": "scene-02",
      "scene_location": "corridor",
      "image_prompt": "horse character walking through hallway, backpack on shoulders, slouched posture, eye level"
    }}
  ]
}}
```
"""


def parse_json_from_response(raw_text: str) -> dict:
    # 优先提取 ```json ... ``` 块
    match = re.search(r"```json\s*(.*?)\s*```", raw_text, re.DOTALL)
    if match:
        return json.loads(match.group(1))
    # fallback：尝试直接解析
    log.debug("[prompt_agent] 未找到 json 代码块，尝试直接解析")
    return json.loads(raw_text.strip())


def generate_prompts(story_text: str) -> dict:
    log.info("[prompt_agent] 调用 Claude 生成图像提示词")

    response = anthropic_client.messages.create(
        model=CLAUDE_MODEL,
        max_tokens=4096,
        system=build_system_prompt(),
        messages=[{"role": "user", "content": story_text}]
    )
    raw_text = response.content[0].text
    log.debug(f"[prompt_agent] Claude 原始响应: {raw_text[:500]}...")

    claude_output = parse_json_from_response(raw_text)
    log.info(
        f"[prompt_agent] 输出 {len(claude_output['panels'])} 格, "
        f"locations={[p['scene_location'] for p in claude_output['panels']]}"
    )
    return claude_output
