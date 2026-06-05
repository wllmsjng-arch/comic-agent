import base64
from pathlib import Path

from config import anthropic_client, CLAUDE_MODEL, STYLE_DIR
from utils.logger import get_logger

log = get_logger(__name__)


def revise_prompt(panel: dict, feedback: str, image_path: Path) -> str:
    current_prompt = panel["versions"][-1]["image_prompt"]  # 当前最新版本提示词
    image_b64 = base64.b64encode(image_path.read_bytes()).decode()
    spec = (STYLE_DIR / "image_prompt生成规范.md").read_text(encoding="utf-8")

    system_prompt = f"""你是漫画图像提示词修改助手。
主角是一只马造型卡通角色，在 image_prompt 中统一用 horse character 指代。

## image_prompt 生成规范
{spec}

根据用户反馈和当前图像，输出修改后的完整 image_prompt。
只输出英文提示词，不要任何解释。"""

    log.info(f"[revision_agent] 调用 Claude 多模态, image={image_path.name}")

    response = anthropic_client.messages.create(
        model=CLAUDE_MODEL,
        max_tokens=1024,
        system=system_prompt,
        messages=[{
            "role": "user",
            "content": [
                {
                    "type": "image",
                    "source": {
                        "type": "base64",
                        "media_type": "image/png",
                        "data": image_b64
                    }
                },
                {
                    "type": "text",
                    "text": f"当前图像提示词：\n{current_prompt}\n\n用户修改意见：\n{feedback}"
                }
            ]
        }]
    )

    new_prompt = response.content[0].text.strip()
    log.info(f"[revision_agent] 新 prompt 前100字: {new_prompt[:100]}...")
    return new_prompt
