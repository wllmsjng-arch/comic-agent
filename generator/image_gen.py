import base64
from pathlib import Path

from config import openai_client, IMAGE_MODEL, IMAGE_SIZE, IMAGE_QUALITY, STYLE_DIR
from utils.logger import get_logger

log = get_logger(__name__)


def build_full_prompt(
    image_prompt: str,
    ref_images: list[Path],
    base_image: Path = None
) -> tuple[str, list[Path]]:
    # image 1：角色参考，image 2：画风参考（固定）
    guide = "Use image 1 as character reference, image 2 as drawing style reference."

    # 生成阶段：有同场景参考图时追加场景一致性指引
    if len(ref_images) > 2:
        nums = ", ".join(f"image {i + 1}" for i in range(2, len(ref_images)))
        guide += f" Use {nums} as scene consistency reference — keep all fixed scene elements identical."

    # 修改阶段：有基底图时追加编辑基底指引
    if base_image:
        base_pos = len(ref_images) + 1
        guide += f" Use image {base_pos} as the base image to edit from."

    char_style  = (STYLE_DIR / "character_style_V1.md").read_text(encoding="utf-8")
    scene_style = (STYLE_DIR / "scene_style_V1.md").read_text(encoding="utf-8")

    full_prompt = f"{guide}\nGenerate a new illustration.\n\n{image_prompt}\n\n{char_style}\n\n{scene_style}"
    all_images  = ref_images + ([base_image] if base_image else [])

    log.debug(f"[image_gen] full_prompt 前200字: {full_prompt[:200]}...")
    return full_prompt, all_images


def generate_image(full_prompt: str, all_images: list[Path]) -> bytes:
    log.info(f"[image_gen] 调用 images.edit(), 图片={len(all_images)}张")

    file_handles = [open(p, "rb") for p in all_images]
    try:
        response = openai_client.images.edit(
            model=IMAGE_MODEL,
            image=file_handles,
            prompt=full_prompt,
            size=IMAGE_SIZE,
            quality=IMAGE_QUALITY,
            n=1
        )
    except Exception as e:
        log.error(f"[image_gen] API 调用失败: {e}")
        raise
    finally:
        for f in file_handles:
            f.close()

    return base64.b64decode(response.data[0].b64_json)
