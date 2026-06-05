from pathlib import Path

from config import CHARACTER_REF, STYLE_REF
from workspace.handler import get_latest_existing_image
from utils.logger import get_logger

log = get_logger(__name__)


def build_reference_images(state: dict, current_panel: dict) -> list[Path]:
    # 固定2张：角色参考 + 画风参考（顺序固定，对应 image 1 / image 2）
    refs = [CHARACTER_REF, STYLE_REF]

    # 动态追加：同场景已生成的其他格子（用于锁定场景内元素一致性）
    for p in state["panels"]:
        if p["scene"] == current_panel["scene"]:
            continue  # 跳过自身
        if (p["scene_location"] == current_panel["scene_location"]
                and p["status"] == "generated"):
            latest = get_latest_existing_image(p)
            if latest:
                refs.append(latest)
                log.debug(f"[ref] 加入同场景参考图: {latest}")

    log.info(f"[ref] {current_panel['scene']} 参考图 {len(refs)} 张: {refs}")
    return refs
