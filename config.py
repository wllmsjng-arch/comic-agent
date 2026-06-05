from pathlib import Path
from dotenv import load_dotenv
import os

load_dotenv()

import anthropic
import openai

# ── API 客户端 ────────────────────────────────────────────
anthropic_client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
openai_client    = openai.OpenAI(api_key=os.environ["OPENAI_API_KEY"])

# ── 模型参数 ──────────────────────────────────────────────
CLAUDE_MODEL   = "claude-sonnet-4-6"
IMAGE_MODEL    = "gpt-image-2"
IMAGE_SIZE     = "1024x1536"
IMAGE_QUALITY  = "medium"

# ── 目录路径（运行时自动创建，无需手动建） ────────────────
OUTPUT_DIR = Path("output")
LOG_DIR    = Path("logs")

# ── 风格约束文件目录 ──────────────────────────────────────
STYLE_DIR = Path("IP运营计划/V1风格约束与image_prompt填写要求")

# ── 固定参考图路径 ────────────────────────────────────────
CHARACTER_REF = Path("IP运营计划/马成功参考图_V0.png")
STYLE_REF     = Path("IP运营计划/JOGUMAN画风参考图_V0.png")
