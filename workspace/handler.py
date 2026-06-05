from pathlib import Path

from config import OUTPUT_DIR
from utils.logger import get_logger

log = get_logger(__name__)


def get_output_path(story_id: str, scene: str, version: str) -> Path:
    # 如 output/story_001/scene-02_v1.png
    return OUTPUT_DIR / story_id / f"{scene}_{version}.png"


def save_image(image_bytes: bytes, output_path: Path):
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(image_bytes)
    log.info(f"[workspace] 图片已保存: {output_path}")


def get_latest_existing_image(panel: dict) -> Path | None:
    # 倒序扫描 versions，返回磁盘上实际存在的最新版本图路径
    for v in reversed(panel["versions"]):
        if v["output_path"] and Path(v["output_path"]).exists():
            return Path(v["output_path"])
    return None
